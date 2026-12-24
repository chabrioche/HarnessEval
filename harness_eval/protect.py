"""Keeps the clone out of the reach of the agent, and checks that nothing changed in it."""

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

from . import UserError

# What a run must never change. The results are written by the script itself.
PROTECTED = ("HarnessEval", "config.toml", "harness", "harness_eval", "judge", "scenarios", "workspace")


def hidden_folders(root):
    """The clone, and the folders that harness/ and workspace/ point to when they are links."""
    folders = [Path(root).resolve()]
    for name in ("harness", "workspace"):
        target = (Path(root) / name).resolve()
        if target.is_dir() and not target.is_relative_to(folders[0]):
            folders.append(target)
    return folders


def wrapper(folders):
    """Returns a function that adds the protection to a command."""
    if sys.platform == "darwin":
        rules = "".join(
            '(deny file-read* file-write* (subpath "{}"))'.format(
                str(folder).replace("\\", "\\\\").replace('"', '\\"'))
            for folder in folders)
        before = ["sandbox-exec", "-p", f"(version 1)(allow default){rules}"]
    else:
        before = ["bwrap", "--dev-bind", "/", "/"]
        for folder in folders:
            before += ["--tmpfs", str(folder), "--remount-ro", str(folder)]
        before += ["--die-with-parent"]
    return lambda command: before + list(command)


def check(root, folders):
    """Checks that the protection works on this machine."""
    if sys.platform not in ("darwin", "linux"):
        raise UserError("HarnessEval works on macOS and Linux. On Windows, use WSL.")
    tool = "sandbox-exec" if sys.platform == "darwin" else "bwrap"
    if not shutil.which(tool):
        raise UserError(f"`{tool}` is missing. On Linux, install the `bubblewrap` package.")
    test = ["sh", "-c", 'cat "$1" >/dev/null 2>&1 || echo hidden', "sh", str(Path(root) / "config.toml")]
    done = subprocess.run(wrapper(folders)(test), cwd="/", capture_output=True, text=True)
    if done.stdout.strip() != "hidden":
        raise UserError(
            f"`{tool}` cannot hide this folder from the agent: {done.stderr.strip() or 'no message'}\n"
            "On Ubuntu 24.04 and later, AppArmor may forbid it: allow `bwrap` to create user namespaces.")


def fingerprints(paths):
    """The SHA-256 of each file, by path."""
    found = {}
    for path in map(Path, paths):
        files = [path] if path.is_file() else _walk(path) if path.is_dir() else []
        for file in files:
            found[str(file)] = hashlib.sha256(file.read_bytes()).hexdigest()
    return found


def _walk(folder):
    # Follows the links, because the script copies what they point to.
    for path in sorted(folder.iterdir()):
        if path.name in ("__pycache__", ".git"):
            continue
        if path.is_dir():
            yield from _walk(path)
        elif path.is_file():
            yield path


def protected(root):
    return fingerprints(Path(root) / name for name in PROTECTED)


def changed(before, after):
    return sorted(path for path in before.keys() | after.keys() if before.get(path) != after.get(path))
