"""What the files of the coding tools have in common."""

import os
import re
import shutil
import signal
from pathlib import Path

PERSONAL_FILES = ("settings.local.json", ".git", ".DS_Store", "__pycache__")

# Variables that would change the session, for example when a coding tool itself starts the script.
REMOVED_VARIABLES = {
    "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SSE_PORT", "CLAUDE_CODE_SESSION_ID",
    "CLAUDE_CODE_SUBAGENT_MODEL", "OLDPWD", "AGENT", "AI_AGENT",
}
JUDGE_SECONDS = 600


def copy_files(names, harness, folder):
    """Copies the files of the harness, without the personal ones. Links become files."""
    folder = Path(folder)
    # An empty harness has a copy too: it is where a harness built from a spec starts.
    folder.mkdir(parents=True, exist_ok=True)
    ignored = shutil.ignore_patterns(*PERSONAL_FILES)
    for name in names:
        source, target = Path(harness) / name, folder / name
        if source.is_dir():
            shutil.copytree(source, target, ignore=ignored, dirs_exist_ok=True)
        elif source.is_file():
            shutil.copy(source, target)


def header(text):
    match = re.match(r"---\r?\n(.*?\n)---\s*?(\n|$)", text, re.S)
    return match[1] if match else ""


def field(head, name):
    match = re.search(rf"^{name}:[ \t]*(.+?)[ \t\r]*$", head, re.M)
    return match[1].strip("\"'") if match else None


def described(head):
    """Whether the header has a description, on the same line or on the next one."""
    return bool(re.search(r"^description:[ \t]*(?:\r?\n[ \t]+)?(?!(?:\"\"|'')[ \t\r]*$)\S", head, re.M))


def set_model(text, model):
    head = header(text)
    lines = [line for line in head.splitlines() if not line.startswith("model:")]
    if model:
        lines.append(f"model: {model}")
    return text.replace(head, "\n".join(lines) + "\n", 1)


def read_skills(folders):
    """The skills of these folders, by the name of their own folder."""
    found = {}
    for folder in folders:
        for path in sorted(folder.glob("*/SKILL.md")):
            head = header(path.read_text(encoding="utf-8"))
            found[path.parent.name] = {
                "name": field(head, "name") or path.parent.name,
                "model": field(head, "model"),
                "described": described(head),
            }
    return found


def environment(variables, folder, hidden):
    """The variables of the user, without those that change the session or name the clone."""
    hidden = [str(path) for path in hidden]
    kept = {}
    for name, value in variables.items():
        if name == "PATH":
            value = os.pathsep.join(
                part for part in value.split(os.pathsep) if not any(h in part for h in hidden))
        if name not in REMOVED_VARIABLES and not any(h in value for h in hidden):
            kept[name] = value
    return {**kept, "PWD": str(folder)}


def stop(process):
    """Stops a coding tool and the programs it started."""
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    process.wait()
    for stream in (process.stdin, process.stdout):
        try:
            if stream:
                stream.close()
        except (BrokenPipeError, OSError):
            pass
