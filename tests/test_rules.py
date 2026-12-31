import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class RulesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name) / "source"
        self.project = Path(tmp.name) / "my project"
        self.project.mkdir()
        root = Path(__file__).resolve().parents[1]
        for name in ["scripts", "templates", "agent-rules"]:
            shutil.copytree(root / name, self.src / name)
        for name in ["LICENSE", "AGENTS.md", "SHA256SUMS"]:
            shutil.copy(root / name, self.src / name)

    def cli(self, command, *flags, fail=False):
        args = [sys.executable, str(self.src / "scripts/rules.py"), command]
        if command in ("install", "update"):
            args.extend([str(self.project), *flags])
        result = subprocess.run(args, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode != 0, fail, result.stderr + result.stdout)

    def test_preview_and_install(self):
        self.cli("install", "--dry-run")
        self.assertEqual(list(self.project.iterdir()), [])
        self.cli("install")
        self.assertEqual((self.project / "REPOSITORY.md").read_bytes(),
                         (self.src / "templates/REPOSITORY.md").read_bytes())
        self.assertEqual((self.project / "agent-rules/LICENSE").read_bytes(),
                         (self.src / "LICENSE").read_bytes())
        self.cli("install", fail=True)
        self.cli("update")

    def test_existing_instructions(self):
        root = self.project / "AGENTS.md"
        root.write_text("existing")
        self.cli("install", fail=True)
        self.assertEqual(root.read_text(), "existing")
        self.cli("update", fail=True)

    def test_update_preserves_guide_and_refuses_drift(self):
        guide = self.project / "REPOSITORY.md"
        guide.write_text("custom")
        self.cli("install")
        rule = "agent-rules/testing.md"
        (self.src / rule).write_text("updated")
        self.cli("manifest")
        self.cli("update", "--dry-run")
        self.assertNotEqual((self.project / rule).read_text(), "updated")
        self.cli("update")
        self.assertEqual((self.project / rule).read_text(), "updated")
        self.assertEqual(guide.read_text(), "custom")
        (self.project / rule).write_text("local")
        self.cli("update", fail=True)
        self.assertEqual((self.project / rule).read_text(), "local")

    def test_integrity_and_routing(self):
        (self.src / "agent-rules/privacy.md").write_text("tampered")
        self.cli("install", fail=True)
        self.assertEqual(list(self.project.iterdir()), [])
        (self.src / "agent-rules/privacy.md").unlink()
        self.cli("manifest", fail=True)

    def test_loader_integrity(self):
        (self.src / "templates/AGENTS.submodule.md").write_text("changed")
        self.cli("verify", fail=True)

    def test_pinned_submodule(self):
        # Isolate synthetic repositories from personal Git settings and network transports.
        env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="file")

        def git(root, *args):
            result = subprocess.run(
                ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
                cwd=root, env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.strip()

        git(self.src, "init")
        (self.src / "REPOSITORY.md").write_text("maintenance only")
        git(self.src, "add", "AGENTS.md", "REPOSITORY.md", "agent-rules", "templates", "LICENSE")
        git(self.src, "commit", "-m", "Initial standards")
        pin = git(self.src, "rev-parse", "HEAD")
        git(self.project, "init")
        git(self.project, "submodule", "add", str(self.src), ".agent-standards")
        templates = self.project / ".agent-standards/templates"
        shutil.copy(templates / "AGENTS.submodule.md", self.project / "AGENTS.md")
        shutil.copy(templates / "REPOSITORY.md", self.project / "REPOSITORY.md")
        git(self.project, "add", "AGENTS.md", "REPOSITORY.md")
        git(self.project, "commit", "-m", "Pin standards")

        (self.src / "AGENTS.md").write_text("newer instructions")
        git(self.src, "commit", "-am", "Change upstream instructions")
        clone = self.project.parent / "consumer"
        git(self.project, "clone", str(self.project), str(clone))
        shared = clone / ".agent-standards"
        loader = (clone / "AGENTS.md").read_text()
        self.assertIn("[REPOSITORY.md](REPOSITORY.md)", loader)
        self.assertIn("](.agent-standards/AGENTS.md)", loader)
        self.assertFalse((shared / "AGENTS.md").exists())
        git(clone, "submodule", "update", "--init", "--checkout", "--", ".agent-standards")
        self.assertEqual(git(shared, "rev-parse", "HEAD"), pin)
        self.assertEqual((clone / "REPOSITORY.md").read_bytes(),
                         (shared / "templates/REPOSITORY.md").read_bytes())
        refs = set(re.findall(r"`([a-z][a-z0-9-]*\.md)`", (shared / "AGENTS.md").read_text()))
        self.assertIn("typescript.md", refs)
        self.assertEqual(refs, {p.name for p in (shared / "agent-rules").glob("*.md")})
        self.assertFalse((clone / "agent-rules").exists())
        self.assertFalse((clone / ".agent-rules.sha256").exists())

    def test_reject_link(self):
        (self.project / "agent-rules").symlink_to(self.src, target_is_directory=True)
        self.cli("install", fail=True)
