"""Estimates the cost of a campaign, in tokens."""

import json

# The average of 12 earlier runs of one harness, on Opus.
AGENT = 44_000
# Not measured yet.
JUDGE = 20_000


def per_run(results, settings):
    """The expected tokens of one run and of one judge, and where the numbers come from.

    Uses the recorded runs with the same models when there are some.
    """
    agent, judge = [], []
    for path in results.glob("*/results.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            same = data["versions"]["main_model"] == settings.main_model
            judged = data["versions"]["judge_model"] == settings.judge_model
            for run in data["runs"]:
                if same and run["status"] != "unusable" and run["tokens"]:
                    agent.append(run["tokens"])
                if judged and run["judge_tokens"]:
                    judge.append(run["judge_tokens"] / data["versions"]["judge_count"])
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return (
        round(sum(agent) / len(agent)) if agent else AGENT,
        round(sum(judge) / len(judge)) if judge else JUDGE,
        "your earlier runs" if agent and judge else "rough figures, until you have your own runs",
    )
