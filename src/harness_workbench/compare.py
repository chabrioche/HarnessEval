"""Compares two campaigns: what changed in the harness, and what changed in the grades."""

import difflib
import re
from math import comb
from pathlib import Path

from .scenario import GRADES

SURE = 0.05


def chance(old_successes, old_total, new_successes, new_total):
    """How often chance alone gives a gap at least this unlikely (Fisher's exact test, two-sided)."""
    total, successes = old_total + new_total, old_successes + new_successes

    def ways(count):
        return comb(old_total, count) * comb(new_total, successes - count)

    possible = range(max(0, successes - new_total), min(old_total, successes) + 1)
    seen = ways(old_successes)
    return sum(ways(count) for count in possible if ways(count) <= seen) / comb(total, successes)


def write_markdown(old_folder, old, new_folder, new):
    """Returns the comparison, and whether a scenario is clearly worse."""
    old_name, new_name = Path(old_folder).name, Path(new_folder).name
    common = [name for name in new["scenarios"] if name in old["scenarios"]]
    lines = [f"# From {old_name} to {new_name}", ""]

    others = other_changes(old["versions"], new["versions"], common)
    if others:
        lines += ["**Something else than the harness changed**, and can explain a difference:", ""]
        lines += [*(f"- {change}" for change in others), ""]

    lines += ["## Scenarios", "", "| Scenario | Change | Before | After | Tokens per run |",
              "| --- | --- | --- | --- | --- |"]
    verdicts = []
    for name in common:
        before, after = old["scenarios"][name], new["scenarios"][name]
        same_request = old["prompts"][name] == new["prompts"][name]
        verdicts.append(_verdict(before, after) if same_request else "NOT COMPARABLE")
        lines.append(f"| {name} | **{verdicts[-1]}** | {before['successes']} of {before['counted']} "
                     f"| {after['successes']} of {after['counted']} "
                     f"| {tokens(old, name)} → {tokens(new, name)} |")
    for label, here, there in ((old_name, old, new), (new_name, new, old)):
        if alone := [name for name in here["scenarios"] if name not in there["scenarios"]]:
            lines += ["", f"Only in `{label}`: {', '.join(alone)}"]
    if "NOT ENOUGH RUNS" in verdicts:
        lines += ["", "`NOT ENOUGH RUNS`: chance alone can explain this gap."]
    if "NOT COMPARABLE" in verdicts:
        lines += ["", "`NOT COMPARABLE`: the request of the scenario changed."]

    lines += ["", "## Grades that changed", ""]
    rows = [row for name in common for row in _criteria(name, old, new)]
    if rows:
        lines += ["| Scenario | Level | Criterion | Before | After |", "| --- | --- | --- | --- | --- |", *rows]
    else:
        lines.append("No criterion was graded differently.")

    lines += ["", "## Harness", "", *_harness(old_folder, old, new_folder, new), ""]
    return "\n".join(lines), "WORSE" in verdicts


def find_baseline(campaigns, data):
    """The runs without the harness to set against a campaign, among pairs of a folder and its content.

    Returns the folder, the content and the scenarios in common, or None. Only the harness, and the version
    of the coding tool, which often updates itself, can differ.
    """
    versions, best = data["versions"], None
    for folder, found in campaigns:
        old = found["versions"]
        if not old.get("baseline") or found["stopped"] or other_changes(
                {**old, "tool_version": versions["tool_version"]}, versions, []):
            continue
        names = [name for name in data["scenarios"]
                 if found["scenarios"].get(name, {}).get("counted")
                 and old["scenarios"].get(name) == versions["scenarios"].get(name)]
        # The one with the most scenarios, then the latest.
        if names and (best is None or len(names) >= len(best[2])):
            best = folder, found, names
    return best


def _verdict(before, after):
    counts = before["successes"], before["counted"], after["successes"], after["counted"]
    if not before["counted"] or not after["counted"]:
        return "NOT ENOUGH RUNS"
    gap = after["successes"] * before["counted"] - before["successes"] * after["counted"]
    if not gap:
        return "SAME RATE"
    if chance(*counts) >= SURE:
        return "NOT ENOUGH RUNS"
    return "BETTER" if gap > 0 else "WORSE"


def tokens(campaign, scenario):
    # A campaign that was only graded again did not run the agent.
    counts = [run["tokens"] for run in campaign["runs"]
              if run["scenario"] == scenario and run["status"] != "unusable" and run["tokens"]]
    return f"{round(sum(counts) / len(counts)):,}" if counts else "?"


def other_changes(old, new, scenarios):
    """What changed besides the harness, between two campaigns."""
    changes = []
    for key, label in (("main_model", "the model of the main agent"), ("judge_model", "the model of the judge"),
                       ("judge_count", "the number of judges"), 
                       ("harness_workbench", "Harness Workbench")):
        if old[key] != new[key]:
            changes.append(f"{label}: {old[key]} → {new[key]}")
    before, after = (f"{versions['tool']} {versions['tool_version']}" for versions in (old, new))
    if before != after:
        changes.append(f"the coding tool: {before} → {after}")
    for name, model in old["agent_models"].items():
        # A subagent that was added or removed is a change of the harness.
        if new["agent_models"].get(name, model) != model:
            changes.append(f"the model of {name}: {model} → {new['agent_models'][name]}")
    changes += [label for key, label in (("judge", "the instructions of the judge"),
                                         ("workspace", "the workspace")) if old[key] != new[key]]
    changes += [f"the scenario {name}" for name in scenarios
                if old["scenarios"].get(name) != new["scenarios"].get(name)]
    return changes


def _criteria(scenario, old, new):
    before, after = (
        {(row["level"], row["criterion"]): row["grades"] for row in campaign["scenarios"][scenario]["criteria"]}
        for campaign in (old, new))
    for key in dict.fromkeys([*before, *after]):
        if _shares(before.get(key, {})) != _shares(after.get(key, {})):
            level, criterion = key
            criterion = " ".join(criterion.split()).replace("|", "\\|")
            yield (f"| {scenario} | {level} | {criterion} | {_counts(before.get(key, {}))} "
                   f"| {_counts(after.get(key, {}))} |")


def _shares(grades):
    return {grade: count / sum(grades.values()) for grade, count in grades.items() if count}


def _counts(grades):
    return ", ".join(f"{grades[grade]} {grade}" for grade in (*GRADES, "undecided") if grades.get(grade)) or "-"


def _harness(old_folder, old, new_folder, new):
    without = [f"`{Path(folder).name}`" for folder, campaign in ((old_folder, old), (new_folder, new))
               if campaign["versions"].get("baseline")]
    if without:
        return [f"{' and '.join(without)} ran without the harness. The use of skills was not graded there."]
    folders = [Path(folder) / "harness" for folder in (old_folder, new_folder)]
    missing = [f"`{folder.parent.name}`" for folder in folders if not folder.is_dir()]
    if missing:
        if old["versions"]["harness"] == new["versions"]["harness"]:
            return ["The harness is the same."]
        return [f"The harness changed, but {' and '.join(missing)} has no copy of it."]
    before, after = map(_files, folders)
    diff = []
    for name in sorted(before.keys() | after.keys()):
        if before.get(name) != after.get(name):
            diff += _diff(name, before.get(name), after.get(name))
    if not diff:
        return ["The harness is the same."]
    # The harness is often Markdown: the block must be longer than those that it contains.
    longest = max(map(len, re.findall("`+", "\n".join(diff))), default=0)
    mark = "`" * max(3, longest + 1)
    return [f"{mark}diff", *diff, mark]


def _files(folder):
    return {path.relative_to(folder).as_posix(): path.read_bytes()
            for path in folder.rglob("*") if path.is_file()}


def _diff(name, before, after):
    names = ["/dev/null" if content is None else f"{side}/{name}"
             for side, content in (("before", before), ("after", after))]
    try:
        texts = [(content or b"").decode().splitlines() for content in (before, after)]
    except UnicodeDecodeError:
        texts = None
    diff = list(difflib.unified_diff(*texts, *names, lineterm="")) if texts else []
    # Nothing to show: an empty file, a change of the line endings, or a file that is not text.
    return diff or [f"{names[0]} and {names[1]} differ"]
