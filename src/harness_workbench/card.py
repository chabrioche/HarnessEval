"""Writes the card of a harness: what its author says, and what the recorded runs show."""

import tomllib
from pathlib import Path

from . import UserError, compare, report
from .tools import TOOLS

TEXTS = ("name", "description", "owner", "license", "use_case")
MISSING = "*Not filled in.*"


def author(path):
    """What only the author can say. The script never fills in a missing answer."""
    path = Path(path)
    if not path.exists():
        return {}
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise UserError(f"{path.name}: cannot be read: {error}")
    for key, value in data.items():
        if key == "risks":
            if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
                raise UserError(f"{path.name}: `risks` must be a list of texts.")
        elif key not in TEXTS:
            raise UserError(f"{path.name}: unknown field `{key}`.")
        elif not isinstance(value, str):
            raise UserError(f"{path.name}: `{key}` must be a text.")
    return data


def missing(told):
    return [key for key in (*TEXTS, "risks") if not _filled(told, key)]


def write_markdown(told, folder, data):
    """The card of one finished campaign. All its figures come from the runs of this campaign."""
    versions = data["versions"]
    tool = next(tool for tool in TOOLS.values() if tool.NAME == versions["tool"])
    skills = tool.skills(Path(folder) / "harness")
    risks = [f"- {item}" for item in _filled(told, "risks") or ()]
    lines = [f"# {_filled(told, 'name') or 'Harness card'}", "", _filled(told, "description") or MISSING, "",
             f"- **Owner:** {_filled(told, 'owner') or MISSING}",
             f"- **License:** {_filled(told, 'license') or MISSING}",
             f"- **Harness version:** `{versions['harness'][:12]}`, tested on {data['date'][:10]}",
             "", "## Use case", "", _filled(told, "use_case") or MISSING,
             "", "## Known risks", "", *(risks or [MISSING]),
             "", "## Contents", "",
             f"- **Subagents:** {_names(versions['agent_models'])}",
             f"- **Skills:** {_names(skills)}",
             "", "## Evaluation", "", *_evaluation(data), ""]
    return "\n".join(lines)


def _evaluation(data):
    versions, runs = data["versions"], data["runs"]
    models = [f"main agent {versions['main_model']}"]
    models += [f"{name} {model}" for name, model in versions["agent_models"].items()]
    judges = f"{versions['judge_count']} × " if versions["judge_count"] > 1 else ""
    lines = [f"- **Tested with:** {versions['tool']} {versions['tool_version']}",
             f"- **Models:** {', '.join(models)}",
             f"- **Graded by:** a model, {judges}{versions['judge_model']}, which can be wrong",
             "", "| Scenario | Successes | Real rate, 95% sure | Not counted | Tokens per run |",
             "| --- | --- | --- | --- | --- |"]
    for name, item in data["scenarios"].items():
        low, high = item["interval"]
        excluded = ", ".join(f"{n} {status}" for status, n in item["excluded"].items()) or "0"
        lines.append(f"| {name} | {item['successes']} of {item['counted']} | {low:.0%} to {high:.0%} "
                     f"| {excluded} | {compare.tokens(data, name)} |")
    failed = [item for item in report.findings(runs) if item["grade"] == "fail"]
    if failed:
        lines += ["", "What failed:", ""]
        lines += [f"- {report.clean(item['criterion'])} ({item['scenario']}): {item['runs']} runs"
                  for item in failed]
    return [*lines, "", "Tokens are those of the agent, without the judge and the cache reads. "
            "Measured with [Harness Workbench](https://github.com/chabrioche/harness-workbench)."]


def _names(items):
    return ", ".join(f"`{name}`" for name in items) or "none"


def _filled(told, key):
    value = told.get(key, "")
    return [item.strip() for item in value if item.strip()] if isinstance(value, list) else value.strip()
