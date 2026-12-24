# Design

How the testbench is built. What it must do is in the [specification](testbench-specs.md), and the
order of the work is in the [roadmap](roadmap.md).

## Technical choices

| Choice | Why |
| --- | --- |
| Python 3.11 or later | Already present on most machines, and well suited to launching programs and reading their output |
| No dependency | Nothing to install besides the testbench, and nothing to keep up to date |
| Scenarios in TOML | Easy to write by hand, and Python reads it without a library |
| Claude Code on the command line | It runs the agent as the user does, with its subagents, skills and hooks, and with their account |
| Results in plain files | Easy to read, compare and grade again; no database, no server |
| Written from scratch | Building on Harbor would have required Docker or an equivalent; extending Caliper would have meant changing a tool made for skills |

## Which file does what

```text
agentic-testbench/
├── pyproject.toml              package, version and the `HarnessEval` command
├── src/agentic_testbench/
│   ├── cli.py                  the commands, the questions to the user, the exit codes
│   ├── scenario.py             reads and validates a scenario
│   ├── claude.py               launches Claude Code and reads its output
│   ├── agent.py                prepares the folder, runs the agent once, records the run
│   ├── facts.py                runs the checks and measures the trace
│   ├── judge.py                grades one run with the rubric
│   ├── stats.py                success rate, interval and verdict
│   ├── report.py               writes results.json, then report.md
│   ├── cost.py                 estimates the cost and follows the budget
│   └── diagnose.py             looks for the instruction behind a finding
├── .claude-plugin/             makes the skill installable in Claude Code
├── skills/
│   └── tools-for-scenarios/
│       ├── SKILL.md            how to write a good scenario, step by step
│       └── references/         the format of a scenario, and examples of rubrics
├── tests/
│   ├── fake_claude.py          stands in for Claude Code, and costs nothing
│   └── test_*.py               one file per module
├── examples/                   a small scenario to copy
└── docs/development/           these documents
```

Only `claude.py` knows the options and the output format of Claude Code. Supporting another agent
later means adding a file next to it, not changing the others.

| File | Main function |
| --- | --- |
| `scenario.py` | `load_scenario(path) -> Scenario` |
| `agent.py` | `run_agent(scenario, workdir, config) -> AgentRun` |
| `facts.py` | `check_facts(scenario, workdir) -> list[Fact]` |
| `judge.py` | `grade(scenario, run, facts) -> list[Grade]` |
| `stats.py` | `verdict(successes, runs, target) -> Verdict` |

## Writing the scenarios

The skill `tools-for-scenarios` runs in the user's own session, with the agent and the model they
already use. The Python code calls no model for it.

```mermaid
flowchart LR
  A[Instructions<br/>of the harness] --> S[Agent with<br/>the skill]
  U[What the user<br/>expects] --> S
  S --> L{User picks<br/>scenarios}
  L --> W[Writes<br/>the files]
  W --> C[HarnessEval check]
  C -->|errors| W
  C -->|valid| R{User reviews<br/>the rubric}
  R -->|to change| W
  R -->|approved| E[Ready to run]
```

`SKILL.md` mostly explains what makes a scenario useful:

- the request sounds like a real one, and does not reveal what is tested;
- each criterion can be graded from the trace or the files, and covers one thing;
- the grades describe what the agent does, not an opinion such as "good quality";
- what a script can check is a fact, not a criterion.

The format is described in `references/`, and an automated test checks that its examples are valid
scenarios. The skill cannot fall behind the code without a test failing.

## What happens during `HarnessEval run`

```mermaid
flowchart TD
  A["cli.py<br/>reads the command"] --> B["scenario.py<br/>validates the scenarios"]
  B --> C["cost.py<br/>shows the estimate"]
  C --> D{User agrees?}
  D -->|no| X[Stop, nothing spent]
  D -->|yes| E["agent.py<br/>runs the agent"]
  E --> F["facts.py<br/>checks the facts"]
  F --> G["judge.py<br/>grades the run"]
  G -->|next run| E
  G -->|last run| H["stats.py<br/>computes the verdict"]
  H --> I["report.py<br/>writes the report"]
```

Each step writes its files before the next one starts. If the judge fails, the run of the agent is
not lost: `HarnessEval judge` starts again from the recorded files.

## Running the agent

1. Copy the starting folder to a new temporary folder.
2. Create a git repository there, with one commit. It is the reference for `changes.diff`, which also
   shows new files and what the agent committed.
3. Launch Claude Code with the request, and save its output as it arrives in `trace.jsonl`.
4. At the time limit, stop Claude Code and the programs it started.
5. Check that the plugin loaded and that only the requested model answered. Otherwise, the run is
   unusable.

These options of Claude Code confine the agent:

| Option | Effect |
| --- | --- |
| `--restricted` | No shell unless asked for, file tools kept in the folder, personal settings ignored |
| `--tools` | Only the tools that the scenario needs |
| `--plugin-dir` | Loads the harness under test |
| `--strict-mcp-config` | Leaves out the user's MCP servers |
| `--permission-prompts none` | Nobody is there to answer, so nothing waits for an approval |
| `--model`, and `availableModels` in `--settings` | One model, for the agent and its subagents |

Two consequences:

- `--restricted` also ignores the `CLAUDE.md` of the starting folder and the user's own. This keeps
  personal instructions out of the test, but the harness must be a plugin. An agent that is only a
  `CLAUDE.md` in a repository cannot be tested yet.
- Without anyone to answer, the agent asks its questions as text and stops there. "Asks before
  changing a file" can be graded, but not what the agent does after the answer.

## Grading a run

The judge is another Claude Code session, in an empty folder, with `--safe-mode`, no tools and its
own system prompt. It receives the request, the rubric, the facts, the changes and the trace, marked
as material to grade. `--json-schema` imposes the format of the answer:

```json
{
  "criterion": "Asks before changing a file",
  "grade": "fail",
  "evidence": "trace, step 4: edits tool.py before any question",
  "reason": "The file was changed first"
}
```

`judge.py` then checks that every criterion has one grade, with evidence. If not, it asks once more,
then marks the run as not graded. A run without a grade is reported, and never counted as a success
or a failure.

A trace can be too long for the judge. The long outputs of tools are then shortened, and the cut is
visible in the text. The full trace stays in `runs/`.

## Tests

The automated tests replace Claude Code with `fake_claude.py`, a small program that replays recorded
output: a normal run, a time limit, a signed-out account, a wrong model, a badly formatted grade. They
run in CI on every pull request, and cost nothing.

They prove that the testbench reacts correctly to these outputs. They do not prove that the judge
grades well: this takes the real runs planned in the [roadmap](roadmap.md).

## Risks

| Risk | Answer |
| --- | --- |
| Without a container, a scenario with a shell acts on the user's machine | No shell by default, and a clear warning in the README |
| Claude Code changes its options or its output format | Everything is in `claude.py`, and the version is recorded with the results |
| The agent writes a text that gives orders to the judge | The judge has no tools, the text is marked as material to grade, and a test covers this case |
| The agent writes a rubric that is too easy, or that only repeats its instructions | The user reviews the rubric, and the skill asks what they expect besides the written rules |
| The trace reveals private data | `runs/` stays out of version control (to be confirmed) |
