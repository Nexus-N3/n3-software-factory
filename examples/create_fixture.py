"""Create a NEW disposable example repo. Never point at an existing directory."""
from pathlib import Path
import subprocess
import os
import sys


def create(root):
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=False)
    env = {"PATH": os.defpath, "HOME": "/nonexistent", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C"}
    def git(*args):
        subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-C", str(root), *args], env=env, check=True, capture_output=True, timeout=15)
    git("init", "-b", "main")
    (root / "demo.py").write_text('def greeting():\n    return "Hello"\n')
    (root / "README.md").write_text("# Disposable example\n")
    (root / ".harness-disposable-fixture").write_text("N3 HARNESS DISPOSABLE FIXTURE v1\n")
    git("add", "--", "demo.py", "README.md", ".harness-disposable-fixture")
    git("-c", "user.name=Harness Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", "Disposable baseline")
    return root


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python examples/create_fixture.py NEW_DIRECTORY")
    print(create(sys.argv[1]))
