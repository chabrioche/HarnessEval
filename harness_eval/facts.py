"""Runs the checks of a scenario, and measures the trace."""

import os
import shutil
import signal
import subprocess
import tempfile
from pathlib import Path

SECONDS = 60


def check(project, facts, wrap):
    """Runs each check in its own copy of the project, so one check cannot change the next one."""
    results = []
    for fact in facts:
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder).resolve() / "project"
            shutil.copytree(project, copy, symlinks=True)
            code, output = run(["bash", "-c", fact["check"]], copy, wrap)
        results.append({"name": fact["name"], "holds": code == 0, "code": code,
                        "output": output[-2000:]})
    return results


def run(command, folder, wrap):
    """Runs a command, and returns its exit code, or None at the time limit, and its output."""
    process = subprocess.Popen(
        wrap(command), cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, start_new_session=True,
        env={**os.environ, "PWD": str(folder), "GIT_CONFIG_GLOBAL": "/dev/null",
             "GIT_CONFIG_NOSYSTEM": "1"})
    try:
        output, _ = process.communicate(timeout=SECONDS)
        return process.returncode, output.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return None, "Time limit reached."
    finally:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        process.wait()
        process.stdout.close()


def measure(trace, outcome):
    tools = [step for step in trace if step["kind"] == "tool"]
    return {
        "steps": len(trace),
        "tool_calls": len(tools),
        "subagents_called": [step["input"].get("subagent_type", "general-purpose")
                             for step in tools if step["tool"] in ("Agent", "Task")],
        "ended_with_a_question": outcome["asked"],
        "seconds": outcome["seconds"],
        "tokens": outcome["tokens"],
    }
