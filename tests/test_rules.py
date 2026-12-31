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

    def test_reject_link(self):
        (self.project / "agent-rules").symlink_to(self.src, target_is_directory=True)
        self.cli("install", fail=True)
