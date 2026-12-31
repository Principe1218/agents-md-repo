"""Validate and copy a reviewed local checkout without network access."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "SHA256SUMS"
STATE = ".agent-rules.sha256"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest(files):
    return "".join(f"{digest(data)}  {name}\n" for name, data in sorted(files.items())).encode()


def package():
    folder = ROOT / "agent-rules"
    if folder.is_symlink():
        raise ValueError("Unexpected rules directory symlink")
    rules = sorted(folder.iterdir())
    if not rules or any(not re.fullmatch(r"[a-z][a-z0-9-]*\.md", p.name) for p in rules):
        raise ValueError("Expected lowercase Markdown rule files only")
    names = ["AGENTS.md", "LICENSE", "templates/REPOSITORY.md",
             "templates/AGENTS.submodule.md", "scripts/rules.py"]
    names.extend("agent-rules/" + p.name for p in rules)
    files = {}
    for name in names:
        path = ROOT / name
        if path.is_symlink() or path.resolve() != path or not path.is_file():
            raise ValueError(f"Unsafe package path: {name}")
        files[name] = path.read_bytes()
        if not files[name].decode().strip():
            raise ValueError(f"Empty file: {name}")
    index = files["AGENTS.md"].decode()
    refs = set(re.findall(r"`([a-z][a-z0-9-]*\.md)`", index))
    if refs != {p.name for p in rules} or "[REPOSITORY.md](REPOSITORY.md)" not in index:
        raise ValueError("Check AGENTS.md routing and repository link")
    return files


def transfer(files, target, update, preview):
    root = target.resolve(strict=True)
    folder = root / "agent-rules"
    if not root.is_dir() or root == ROOT or folder.is_symlink():
        raise ValueError("Use a separate project directory without symlinked rules")
    managed = {k: v for k, v in files.items() if k.startswith("agent-rules/") or k == "AGENTS.md"}
    managed["agent-rules/LICENSE"] = files["LICENSE"]
    state = root / STATE
    guide = root / "REPOSITORY.md"
    for path in [guide, state, *(root / k for k in managed)]:
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"Unsafe target: {path}")
    if update:
        if not state.is_file() or not folder.is_dir():
            raise ValueError("Missing installation state")
        current = {"AGENTS.md": (root / "AGENTS.md").read_bytes()}
        for path in folder.iterdir():
            if path.is_symlink() or not path.is_file():
                raise ValueError(f"Unexpected entry: {path}")
            current["agent-rules/" + path.name] = path.read_bytes()
        if manifest(current) != state.read_bytes() or current.keys() - managed.keys():
            raise ValueError("Local changes or retired files detected. Review and reconcile manually.")
    elif state.exists() or folder.exists() or (root / "AGENTS.md").exists():
        raise ValueError("Existing guidance found. Review it before installing.")
    writes = {**managed, STATE: manifest(managed)}
    if not guide.exists():
        writes["REPOSITORY.md"] = files["templates/REPOSITORY.md"]
    if not preview:
        folder.mkdir(exist_ok=True)
    for name, data in writes.items():
        path = root / name
        if path.exists() and path.read_bytes() == data:
            continue
        print("Would write" if preview else "Writing", name)
        if preview:
            continue
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(data)
        try:
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("verify", "manifest", "install", "update"):
        cmd = commands.add_parser(name)
        if name in ("install", "update"):
            cmd.add_argument("target", type=Path)
            cmd.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    files = package()
    expected = manifest(files)
    if MANIFEST.is_symlink():
        raise ValueError("Unexpected manifest symlink")
    if args.command == "manifest":
        MANIFEST.write_bytes(expected)
        return
    if expected != MANIFEST.read_bytes():
        raise ValueError("SHA-256 verification failed")
    print("Verified", len(files), "package files")
    if args.command in ("install", "update"):
        transfer(files, args.target, args.command == "update", args.dry_run)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
