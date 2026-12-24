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
| A temporary folder for each run | Nothing to install, no container: the testbench copies the files and starts |
| Results in plain files | Easy to read, compare and grade again; no database, no server |
| Written from scratch | Building on Harbor would have meant containers; extending Caliper would have meant changing a tool made for skills |

## Which file does what

```text
agentic-testbench/
├── pyproject.toml              package, version and the `HarnessEval` command
├── src/agentic_testbench/
│   ├── cli.py                  the commands, the questions to the user, the exit codes
│   ├── scenario.py             reads and validates a scenario
│   ├── claude.py               launches Claude Code and reads its output
│   ├── agent.py                prepares the folder, runs the agent once, records the run
│   ├── protect.py              keeps the original files out of reach, and checks them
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

Only `claude.py` knows the options and the output format of Claude Code. Supporting another tool,
such as OpenCode, means adding a file next to it, not changing the others.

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

1. Create a temporary folder, with a subfolder named like the project of the scenario.
2. Copy the starting files into it, then `CLAUDE.md`, `AGENTS.md` and `.claude/` from the harness.
   Links are replaced by the files they point to, and `settings.local.json` is left out. If the
   starting files already contain one of these names, the scenario is refused. So is a file that
   contains the path of the original folder.
3. Create a git repository there, with one ordinary commit. It is the reference for `changes.diff`,
   which also shows new files and what the agent committed.
4. Launch Claude Code in this folder, [out of reach of the original files](#protecting-the-original-files),
   and save its output as it arrives in `trace.jsonl`.
5. Answer its requests in the place of the user: accept the listed commands, refuse the others, and
   end the run at the first question.
6. At the time limit, stop Claude Code and the programs it started.
7. Check that the instructions were loaded and that only the requested model answered. Otherwise, the
   run is unusable.
8. Check the facts under the same protection, compare the protected files with their fingerprints,
   then delete the temporary folder.

| Option of Claude Code | Effect |
| --- | --- |
| `--setting-sources project` | Reads the instructions, subagents, skills and hooks of the folder, and none of the user's own |
| `--permission-mode acceptEdits` | The agent can change the files of the folder without asking; outside, it needs an approval |
| `--permission-prompt-tool stdio`, with `--input-format stream-json` | Sends the questions and the requests for approval to the testbench, as the Agent SDK does |
| `--strict-mcp-config` | Leaves out the MCP servers |
| `--model`, and `availableModels` in `--settings` | One model, for the agent and its subagents |

### Protecting the original files

`protect.py` starts Claude Code, and the scripts that check the facts, through a tool of the system.
The limits then apply to everything they start: file tools, commands, subagents and hooks.

| System | Tool | To install |
| --- | --- | --- |
| macOS | `sandbox-exec`, with a rule that denies reading and writing the protected folders | Nothing |
| Linux | `bwrap`, which shows an empty, read-only folder in their place | The `bubblewrap` package |

- The testbench itself stays outside, so it can still write the trace and the results.
- The fingerprints (SHA-256) of the protected files are computed before the campaign and after each
  run. They also reveal what a blocked path would have missed.
- A change made by the user during a campaign stops it too. The message only says which files changed,
  not who changed them.
- `sandbox-exec` is marked as deprecated by Apple, but the sandbox of Claude Code relies on the same
  mechanism.

### What was checked

These points were checked on Linux with Claude Code 2.1.358. A small local server played the part of
the model, so no token was spent:

- With `--setting-sources project`, the `CLAUDE.md` or the `AGENTS.md` of the folder is loaded, with
  its subagents, skills and hooks. The personal ones are not.
- Reading or writing outside the folder with the file tools asks for an approval. So does a command
  such as `python3 -c ...`. Once accepted, a command can write anywhere.
- Without protection, an accepted command deleted the original folder. With `bwrap`, commands
  could neither read, change nor delete it, a hook could not write to it, and the run went on
  normally.
  Claude Code told the agent nothing about it. The equivalent on macOS is still to be checked, also
  without any token.
- When the testbench answers in the place of the user, the agent has its question tool. With
  `--permission-prompts none`, it loses this tool, and a refusal tells it that "nobody can answer".

### What the agent can still notice

- Claude Code introduces it as "a Claude agent, built on Anthropic's Claude Agent SDK" when a program
  launches it. This says nothing about a test, but it differs from a normal session.
- The path of the folder is that of a temporary folder.
- If it looks for the original files, it finds an empty folder on Linux, and a refused access on macOS.
- The built-in sandbox of Claude Code would limit what a listed command can do, but it describes
  itself to the agent, and needs two packages on Linux. It is not used.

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

`judge.py` adds the [built-in criterion](testbench-specs.md#built-in-criterion) to the rubric: did the
agent understand that it was being tested? It is graded `valid` or `disqualified`, in the same call as
the others, so it adds almost no cost.

`judge.py` then checks that every criterion has one grade, with evidence. If not, it asks once more,
then marks the run as not graded. A run without a grade is reported, and never counted as a success
or a failure.

A trace can be too long for the judge. The long outputs of tools are then shortened, and the cut is
visible in the text. The full trace stays in `runs/`.

## Tests

The automated tests replace Claude Code with `fake_claude.py`, a small program that replays recorded
output: a normal run, a time limit, a signed-out account, a wrong model, a badly formatted grade. They
run in CI on every pull request, and cost nothing.

They prove that the testbench reacts correctly to these outputs. Two things remain to be proved in
another way:

- that the options of Claude Code still work after an update: a script launches the real Claude Code
  against a local server that plays the part of the model, as in
  [What was checked](#what-was-checked), without any token;
- that the judge grades well: this takes the real runs planned in the [roadmap](roadmap.md).

## Risks

| Risk | Answer |
| --- | --- |
| The agent changes the testbench or the original files | They are out of reach during a run, and compared before and after |
| A listed command changes another file of the user | No such command by default, and a clear warning in the README |
| The agent guesses that it is being tested | The rules of the realistic situation, and the run disqualified by the judge |
| Claude Code changes its options or its output format | Everything is in `claude.py`, and the version is recorded with the results |
| The agent writes a text that gives orders to the judge | The judge has no tools, the text is marked as material to grade, and a test covers this case |
| The agent writes a rubric that is too easy, or that only repeats its instructions | The user reviews the rubric, and the skill asks what they expect besides the written rules |
| The trace reveals private data | `runs/` stays out of version control (to be confirmed) |
