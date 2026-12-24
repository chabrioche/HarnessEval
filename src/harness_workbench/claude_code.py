"""Launches Claude Code, answers it and reads its output.

This is the only file that knows the options and the messages of Claude Code.
"""

import json
import os
import queue
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from . import UserError
from .judge import SCHEMA

HARNESS_FILES = ("CLAUDE.md", "AGENTS.md", ".claude")
PERSONAL_FILES = ("settings.local.json", ".git", ".DS_Store", "__pycache__")

# Variables that would change the session, for example when Claude Code itself starts the script.
REMOVED_VARIABLES = {
    "CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT", "CLAUDE_CODE_SSE_PORT", "CLAUDE_CODE_SESSION_ID",
    "CLAUDE_CODE_SUBAGENT_MODEL", "OLDPWD",
}
QUESTIONS = ("AskUserQuestion", "ExitPlanMode")
JUDGE_SECONDS = 600


def version():
    if not shutil.which("claude"):
        raise UserError("Claude Code is not installed: the `claude` command was not found.")
    done = subprocess.run(["claude", "--version"], capture_output=True, text=True)
    return done.stdout.split(" ")[0].strip()


# The harness


def agents(harness):
    """The subagents of the harness, with the model that each file asks for."""
    found = {}
    for path in sorted((Path(harness) / ".claude/agents").rglob("*.md")):
        header = _header(path.read_text(encoding="utf-8"))
        name = _field(header, "name")
        if not name:
            raise UserError(f"{path}: the subagent has no `name`.")
        found[name] = _field(header, "model")
    return found


def skills(harness):
    """The skills of the harness, by the name of their folder."""
    found = {}
    for path in sorted((Path(harness) / ".claude/skills").glob("*/SKILL.md")):
        header = _header(path.read_text(encoding="utf-8"))
        found[path.parent.name] = {
            "name": _field(header, "name") or path.parent.name,
            "model": _field(header, "model"),
            "described": bool(_field(header, "description")),
        }
    return found


def copy_harness(harness, folder):
    """Copies the files of the harness, without the personal ones. Links become files."""
    folder = Path(folder)
    # An empty harness has a copy too: it is where a harness built from a spec starts.
    folder.mkdir(parents=True, exist_ok=True)
    ignored = shutil.ignore_patterns(*PERSONAL_FILES)
    for name in HARNESS_FILES:
        source, target = Path(harness) / name, folder / name
        if source.is_dir():
            shutil.copytree(source, target, ignore=ignored, dirs_exist_ok=True)
        elif source.is_file():
            shutil.copy(source, target)


def install_harness(harness, project, models):
    """Copies the harness into the project, and applies the chosen models in the copy.

    A skill has no model of its own: it uses the one of the agent that calls it.
    """
    project = Path(project)
    copy_harness(harness, project)
    for path in (project / ".claude/agents").rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        name = _field(_header(text), "name")
        if name in models:
            path.write_text(set_model(text, models[name]), encoding="utf-8")
    for path in (project / ".claude/skills").glob("*/SKILL.md"):
        text = path.read_text(encoding="utf-8")
        if _field(_header(text), "model"):
            path.write_text(set_model(text, None), encoding="utf-8")


def _header(text):
    match = re.match(r"---\r?\n(.*?\n)---\s*?(\n|$)", text, re.S)
    return match[1] if match else ""


def _field(header, name):
    match = re.search(rf"^{name}:[ \t]*(.+?)[ \t\r]*$", header, re.M)
    return match[1].strip("\"'") if match else None


def set_model(text, model):
    header = _header(text)
    lines = [line for line in header.splitlines() if not line.startswith("model:")]
    if model:
        lines.append(f"model: {model}")
    return text.replace(header, "\n".join(lines) + "\n", 1)


def same_model(assigned, used):
    """Compares a short name, such as `sonnet`, with the full name of a model."""
    return assigned.split("[")[0] in used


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


# The agent


def run_agent(project, prompt, commands, main_model, agent_models, seconds, wrap, hidden, record,
              token_limit=None, answers=()):
    """Runs the agent once in the project, and gives each step to `record`.

    Each question of the agent gets the next one of `answers`. Without an answer left, it ends the run.

    The result contains `problem`, a text that is empty when the run is usable. The tokens of a run
    that was stopped are a minimum: Claude Code only gives the exact number at the end.
    """
    allowed = sorted({main_model, *agent_models.values()})
    command = [
        "claude", "-p",
        "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
        # Without it, the work of a subagent called by another subagent is not in the output.
        "--forward-subagent-text",
        "--setting-sources", "project",
        "--permission-mode", "acceptEdits", "--permission-prompt-tool", "stdio",
        "--strict-mcp-config", "--no-session-persistence",
        "--model", main_model,
        "--settings", json.dumps({"availableModels": allowed}),
    ]
    if commands:
        command += ["--allowedTools"]
        command += [rule for text in commands for rule in (f"Bash({text})", f"Bash({text}:*)")]
    session = _Session(main_model, agent_models, record, token_limit, answers)
    with tempfile.TemporaryFile("w+") as errors:
        started = time.monotonic()
        process = subprocess.Popen(
            wrap(command), cwd=project, env=environment(os.environ, project, hidden),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errors,
            text=True, encoding="utf-8", start_new_session=True)
        try:
            _say(process, prompt)
            session.follow(process, started + seconds)
        finally:
            _stop(process)
        errors.seek(0)
        message = errors.read()[-500:].strip()
    problem = session.problem
    if not problem and not session.finished:
        problem = f"Claude Code stopped before the end. {message}".strip()
    return {
        "problem": problem,
        "asked": session.asked,
        "answers_given": session.answered,
        "seconds": round(time.monotonic() - started),
        "models": {name: sorted(models) for name, models in session.models.items()},
        "claude_code": session.version,
        **session.usage(),
    }


class _Session:
    """Follows the messages of one session."""

    def __init__(self, main_model, agent_models, record, token_limit=None, answers=()):
        self.answers, self.answered = list(answers), 0
        self.token_limit = token_limit
        self.main_model, self.agent_models, self.record = main_model, agent_models, record
        self.problem, self.version = "", ""
        self.finished = self.asked = False
        self.steps, self.background = 0, []
        self.launching = False
        self.models = {}
        self.total = {"tokens": 0, "cache_reads": 0}
        self.messages = {}

    def follow(self, process, deadline):
        lines = queue.Queue()

        def read():
            for line in process.stdout:
                lines.put(line)
            lines.put(None)

        threading.Thread(target=read, daemon=True).start()
        while True:
            try:
                line = lines.get(timeout=max(0, deadline - time.monotonic()))
            except queue.Empty:
                if not self.finished:
                    self.problem = self.problem or "Time limit reached."
                return
            if line is None:
                return
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            self.read(event, process)
            if self.problem:
                return
            if event.get("type") == "result" and (self.asked or not self.background):
                if not self.asked and "?" in str(event.get("result")) and (reply := self.next_answer()):
                    # The agent asked in plain text, and waits for the next message.
                    _say(process, reply)
                    continue
                self.finished = True
                if self.asked:
                    # The end of a subagent in the background would wake up the agent.
                    return
                # The agent has nothing left to do. Without more input, Claude Code exits.
                try:
                    process.stdin.close()
                except BrokenPipeError:
                    pass
                deadline = min(deadline, time.monotonic() + 30)

    def read(self, event, process):
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init":
            self.version = event.get("claude_code_version", "")
            missing = sorted(set(self.agent_models) - set(event.get("agents", [])))
            if missing:
                self.problem = f"The harness was not loaded: {', '.join(missing)} missing."
            elif event.get("permissionMode", "acceptEdits") != "acceptEdits":
                # Comes before the first call to the model, so nothing is spent.
                self.problem = ("Claude Code would refuse every change of a file, because of the session that "
                                "started Harness Workbench. Start it in a terminal instead.")
        elif kind == "system" and event.get("subtype") == "background_tasks_changed":
            self.background = event.get("tasks", [])
        elif kind == "control_request":
            self.answer(event, process)
        elif kind == "result":
            self.count(event.get("modelUsage") or {})
            if event.get("is_error") and not self.asked:
                detail = event.get("result") or "; ".join(event.get("errors") or []) or event.get("subtype")
                self.problem = f"Claude Code returned an error: {detail}"
        elif kind in ("assistant", "user") and not self.asked:
            self.message(event)

    def message(self, event):
        agent = "main"
        if event.get("parent_tool_use_id"):
            agent = event.get("subagent_type") or "subagent"
        message = event.get("message", {})
        if event["type"] == "assistant":
            self.check_model(agent, message.get("model", ""))
            self.count_message(message)
            self.check_tokens()
        content = message.get("content")
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]
        for block in content or []:
            kind = block.get("type")
            if kind == "tool_use" and block["name"] not in QUESTIONS:
                self.step(agent, "tool", id=block["id"], tool=block["name"], input=block["input"])
            elif kind == "tool_result":
                output = block.get("content")
                if isinstance(output, list):
                    output = "\n".join(str(part.get("text", f"[{part.get('type')}]")) for part in output)
                self.step(agent, "result", id=block["tool_use_id"], output=output,
                          error=bool(block.get("is_error")))
                self.launching = str(output).startswith("Launching skill:")
            elif kind == "text" and event["type"] == "user" and (
                    block["text"].startswith("Base directory for this skill:")
                    or self.launching and event.get("isSynthetic")):
                # The judge grades what the agent did, not what its instructions say.
                self.launching = False
                self.step(f"to {agent}", "instructions",
                          text=f"[Text of the skill, {len(block['text'])} characters, not shown]")
            elif kind in ("text", "thinking") and block.get(kind):
                self.step(agent if event["type"] == "assistant" else f"to {agent}", kind,
                          text=block[kind])

    def step(self, agent, kind, **more):
        self.steps += 1
        self.record({"step": self.steps, "agent": agent, "kind": kind, **more})

    def check_model(self, agent, used):
        if not used or used == "<synthetic>":
            return
        self.models.setdefault(agent, set()).add(used)
        if agent == "main":
            expected = [self.main_model]
        elif agent in self.agent_models:
            expected = [self.agent_models[agent]]
        else:
            # A subagent of Claude Code itself: any model that the user assigned.
            expected = [self.main_model, *self.agent_models.values()]
        if not any(same_model(model, used) for model in expected):
            self.problem = f"Wrong model: {agent} used {used} instead of {expected[0]}."

    def count(self, models):
        # Each result gives the total since the start of the session.
        self.total = _usage(models)

    def count_message(self, message):
        """Counts what one answer of the model cost, before the total is known.

        Its events repeat the same usage, where the output is not counted yet: about four characters
        make one token.
        """
        usage = message.get("usage")
        if not usage:
            return
        known = self.messages.setdefault(message.get("id"), {"input": 0, "characters": 0, "cache_reads": 0})
        known["input"] = int(usage.get("input_tokens") or 0) + int(usage.get("cache_creation_input_tokens") or 0)
        known["cache_reads"] = int(usage.get("cache_read_input_tokens") or 0)
        for block in message.get("content") or []:
            known["characters"] += len(block.get("text") or block.get("thinking") or json.dumps(block.get("input", "")))

    def usage(self):
        """The exact total once the session is finished, otherwise at least what the messages show."""
        if self.finished:
            return self.total
        so_far = {
            "tokens": sum(m["input"] + m["characters"] // 4 for m in self.messages.values()),
            "cache_reads": sum(m["cache_reads"] for m in self.messages.values()),
        }
        return max(self.total, so_far, key=lambda usage: usage["tokens"])

    def check_tokens(self):
        if self.token_limit and self.usage()["tokens"] >= self.token_limit and not self.problem:
            self.problem = f"Token limit reached: {self.token_limit:,}."

    def next_answer(self):
        """The next answer of the scenario, or None."""
        if self.answered == len(self.answers):
            return None
        reply = self.answers[self.answered]
        self.answered += 1
        self.step("user", "answer", text=reply)
        return reply

    def answer(self, event, process):
        """Answers in the place of the user."""
        request = event.get("request", {})
        if request.get("subtype") != "can_use_tool":
            response = {"subtype": "error", "error": "Not supported"}
        elif request.get("tool_name") in QUESTIONS:
            given = request.get("input") or {}
            self.step("main", "question", tool=request["tool_name"], input=given)
            # A plan is approved or not: a text cannot say it, so this always ends the run.
            reply = self.next_answer() if request["tool_name"] == "AskUserQuestion" else None
            if reply is None:
                self.asked = True
                decision = {"behavior": "deny", "message": "Wait.", "interrupt": True}
            else:
                # One call can hold several questions: the same answer goes to each of them.
                replies = {item["question"]: reply for item in given.get("questions", [])}
                decision = {"behavior": "allow", "updatedInput": {**given, "answers": replies}}
            response = {"subtype": "success", "response": decision}
        elif request.get("tool_name") == "Skill":
            # Claude Code asks for a skill that allows commands. It belongs to the harness.
            response = {"subtype": "success", "response": {
                "behavior": "allow", "updatedInput": request.get("input")}}
        else:
            response = {"subtype": "success", "response": {
                "behavior": "deny", "message": "The user refused this. Continue without it."}}
        response["request_id"] = event.get("request_id")
        _send(process, {"type": "control_response", "response": response})


def _say(process, text):
    """Sends a message of the user."""
    _send(process, {"type": "user", "parent_tool_use_id": None, "session_id": "",
                    "message": {"role": "user", "content": text}})


def _send(process, message):
    try:
        process.stdin.write(json.dumps(message) + "\n")
        process.stdin.flush()
    except (BrokenPipeError, ValueError):
        pass  # The process has ended: its output says why.


def _stop(process):
    """Stops Claude Code and the programs it started."""
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    process.wait()
    for stream in (process.stdin, process.stdout):
        try:
            stream.close()
        except (BrokenPipeError, OSError):
            pass


def _usage(models):
    def total(*names):
        return sum(int(usage.get(name) or 0) for usage in models.values() for name in names)

    return {"tokens": total("inputTokens", "outputTokens", "cacheCreationInputTokens"),
            "cache_reads": total("cacheReadInputTokens")}


# The judge


def ask_judge(instructions, model, wrap, hidden, text, schema=SCHEMA):
    """Asks a model without tools once, in an empty folder: the judge, or the diagnosis. Returns its answer, or None, and the tokens used."""
    command = [
        "claude", "-p", "--output-format", "json", "--safe-mode", "--tools", "",
        "--strict-mcp-config", "--no-session-persistence", "--model", model,
        "--system-prompt", instructions, "--json-schema", json.dumps(schema),
    ]
    with tempfile.TemporaryDirectory() as folder:
        process = subprocess.Popen(
            wrap(command), cwd=folder, env=environment(os.environ, folder, hidden),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            text=True, encoding="utf-8", start_new_session=True)
        try:
            output, _ = process.communicate(text, timeout=JUDGE_SECONDS)
            result = json.loads(output)
        except (subprocess.TimeoutExpired, json.JSONDecodeError):
            return None, 0
        finally:
            _stop(process)
    if not isinstance(result, dict):
        return None, 0
    return result.get("structured_output"), _usage(result.get("modelUsage") or {})["tokens"]
