# Design

How the testbench is built. What it must do is in the [specification](testbench-specs.md), and the
order of the work is in the [roadmap](roadmap.md).

## Technical choices

| Choice | Why |
| --- | --- |
| A script in the clone | The user clones and runs it, without installing a package |
| Python 3.11 or later, no library | Well suited to launching programs, and nothing else to install |
| Scenarios and settings in TOML | Easy to read, and Python reads it without a library |
| A temporary folder for each run | No container: the script copies the files and starts |
| Claude Code as it is | The agent runs as it does for the user, with its subagents, skills and hooks |
| Everything in English | Code, documents, scenarios and messages, because the repository will be public |
| Written from scratch | Building on Harbor would have meant containers; extending Caliper would have meant changing a tool made for skills |

## Which file does what

```text
harness-workbench/
├── hwb                             the script: checks the Python version, then calls cli.py
├── inputs/
│   ├── config.toml                 the settings, ready to use
│   ├── harness/                    the harness to test, with an example: four agents and a skill
│   ├── workspace/                  the fictional project, with an example
│   ├── scenarios/                  one TOML file per scenario
│   ├── judge/judge.md              the default judge
│   └── diagnosis/diagnosis.md      the default agent of the diagnosis
├── outputs/                        the reports (ignored by git)
├── src/harness_workbench/
│   ├── cli.py                      the commands and the questions to the user
│   ├── config.py                   reads config.toml and the options of the command
│   ├── scenario.py                 reads and validates a scenario
│   ├── runner.py                   prepares the folder, runs the agent once, records the run
│   ├── protect.py                  keeps the clone out of reach, and checks it
│   ├── claude_code.py              launches Claude Code, answers it and reads its output
│   ├── facts.py                    runs the checks and measures the trace
│   ├── judge.py                    has one run graded by the judge, and checks its answer
│   ├── cost.py                     says what earlier runs really cost
│   ├── report.py                   computes the verdict, writes results.json, then report.md
│   ├── terminal.py                 shows the progress and the summary in the terminal
│   ├── compare.py                  compares two campaigns, and the copies of their harness
│   └── diagnose.py                 looks for the instruction behind each finding
├── guidelines/                     how to prepare an evaluation, and read its report
├── docs/development/               these documents
├── CLAUDE.md                       the rules for an agent that works in this repository
├── .claude/skills/
│   ├── populate-workspace/         fills in the project
│   ├── populate-scenarios/         fills in the scenarios
│   └── run-harness-workbench/      runs the tool, explains the report, diagnoses and compares
└── .github/
    ├── tests/                      the tests, with a fake Claude Code that costs nothing
    └── workflows/                  runs the tests on Linux and macOS
```

Only `claude_code.py` knows the options and the output of Claude Code. The other files use the
common trace, which leaves the door open to other coding tools later.

## What happens during `./hwb run`

```mermaid
flowchart TD
  A["config.py and scenario.py<br/>validate the settings<br/>and the scenarios"] --> C["cost.py<br/>shows the known costs"]
  C --> D{User agrees?}
  D -->|no| X[Stop]
  D -->|yes| E["runner.py<br/>runs the agent"]
  E --> F["facts.py<br/>checks the facts"]
  F --> G["judge.py<br/>grades the run"]
  G -->|next run| E
  G -->|cost just measured| C
  G -->|last run| I["report.py<br/>computes the verdict<br/>and writes the report"]
```

For each run, `runner.py`:

1. Creates a temporary folder with a neutral name, such as `project`.
2. Copies `inputs/workspace/`, then the harness into it. If both contain the same file, the run is
   refused. Links are replaced by the files they point to, and personal files such as
   `settings.local.json` are left out. A file that contains the path of the clone is refused.
3. Creates a git repository there, with one ordinary commit. It is the reference for `changes.diff`.
4. Launches Claude Code, and records each step in `trace.jsonl` as it arrives.
5. Answers in the place of the user: accepts the listed commands, refuses the others, and gives the
   next of the `answers` of the scenario to each question. The run ends at the first question without
   an answer, and at a request to approve a plan in plan mode.
6. At the time limit, stops Claude Code and the programs it started.
7. Checks that the harness was loaded, that each agent used the model assigned to it, and that no
   protected file changed.

Each step writes its files before the next one starts. If the judge fails, `./hwb
judge` starts again from the recorded run.

## The skills

`populate-workspace`, `populate-scenarios` and `run-harness-workbench` are only text. Each
`SKILL.md` gives the steps, and refers to `guidelines/` for what makes a good workspace, a good
scenario, a good rubric, and for reading a report. Their descriptions say when to use them, and in
which order. An automated test checks that the scenarios of the repository are valid.

The `CLAUDE.md` of the repository only gives the rules, and names the skill to use. A run cannot
load it or the skills: the temporary folder is outside the clone, which is out of reach. The tests
check it.

The cost and the questions of `./hwb run` remain when an agent starts it: the skill
says to pass `--yes` only once the user has seen the cost and agreed.

## Launching Claude Code

`claude_code.py` copies `CLAUDE.md`, `AGENTS.md` and `.claude/` from `inputs/harness/`, then starts
`claude -p` with these options:

| Option | Effect |
| --- | --- |
| `--setting-sources project` | Reads the settings and instructions of the folder, and none of the user's own |
| `--input-format` and `--output-format stream-json` | Exchanges messages with the script during the run |
| `--permission-prompt-tool stdio` | Sends the questions and the requests for approval to the script |
| `--permission-mode acceptEdits` | The agent can change the files of the folder without asking |
| `--model`, and `availableModels` in `--settings` | Sets the model of the main agent, and blocks every model that is not assigned |
| `--strict-mcp-config` | Leaves out the MCP servers |

A session of Claude Code that starts Harness Workbench can hold back the permission mode, for
example a session that is controlled remotely. The first message of Claude Code gives the real mode,
before any call to the model. If it is not `acceptEdits`, the run stops there and does not count.
Harness Workbench does not remove this limit.

The model of each subagent is written in the `model` line of its file, in the copy only:
`inputs/harness/` does not change. Claude Code then has two behaviors to watch:

- A blocked model is not an error: the subagent runs with the model of the main agent.
- When the main agent names a model while calling a subagent, this model wins over the file. If it
  is blocked, nothing changes. If it is assigned to another agent, the subagent uses it.

The script therefore reads in the trace which model each agent really used. If it is not the
assigned one, the run is unusable.

For the skills:

- Claude Code asks before it uses a skill that has `allowed-tools`. The script accepts, because the
  skill belongs to the harness. The commands that this skill allows are then accepted too.
- The `model` line is removed from the copy of each skill.
- A call of the `Skill` tool that did not fail counts as a use. The message that follows contains
  the text of the skill: the trace only keeps its length.
- The list of skills given at the start of a session is not complete, so a missing skill does not
  make a run unusable. `check` reports a skill without a description.

`--permission-prompts none` would be simpler, but it takes the question tool away from the agent.

## Measuring the cost

`cost.py` looks for the scenario in the recorded campaigns, with the same request, the same model
for the main agent, for each subagent and for the judge. It leaves out the runs that were stopped or
not graded, because they did not show their whole cost. The tokens of the judges follow their
number.

If it finds nothing, the first run of each unknown scenario comes before all the others. This run is
one of those that the user asked for, so the measure costs nothing more. If it does not give a cost,
because it was stopped for example, the campaign ends there.

A campaign records its options, so `--continue` needs none of them. It compares the fingerprints and
the models with those of today, removes what is left of an interrupted run, and writes in the same
folder. Its first runs give the cost of the others.

Claude Code gives the exact number of tokens at the end of a session. During the run,
`claude_code.py` adds up what each message shows: its input is exact, its output is counted as one
token for four characters. This is enough to stop a run near the limit, and the cost of a stopped
run is approximate. The messages of a subagent called by another subagent do not appear, so they are
only counted at the end. A judge that would exceed the limit does not start.

## Protecting the clone

`protect.py` starts Claude Code, and the scripts that check the facts, through a tool of the system.
The limits apply to everything they start: commands, subagents and hooks.

| System | Tool | To install |
| --- | --- | --- |
| macOS | `sandbox-exec`, with a rule that denies reading and writing the clone | Nothing |
| Linux | `bwrap`, which shows an empty, read-only folder in its place | The `bubblewrap` package |

The files and folders that `inputs/` uses through links are protected too, wherever they are. The
script itself stays outside, so it can write the results. A SHA-256 fingerprint of each protected
file, before the campaign and after each run, reveals what a blocked path would have missed. A
change made by the user during a campaign stops it too.

## Grading a run

`inputs/judge/judge.md` contains the instructions of the judge, and nothing else. Its model and the
number of judges are in `inputs/config.toml`.

`judge.py` starts it in an empty folder, without tools and without `inputs/harness/`. With several
judges, each one is a separate session. The judge receives the request, the rubric, the facts, the
changes and the trace, marked as material to grade. What is loaded at the start of the session is
removed from its copy of the trace. The format of the answer comes from the script, so a new judge
stays compatible:

```json
{
  "criterion": "Asks before changing a file",
  "grade": "fail",
  "evidence": "trace, step 4: edits tool.py before any question",
  "reason": "The file was changed first"
}
```

`judge.py` checks that every criterion has one grade, with evidence. If not, it asks once more, then
marks the run as not graded. When a trace is too long for the judge, the long outputs are shortened,
and the cut is visible in the text.

`results.json` contains the SHA-256 fingerprint of the file of the judge, its model and the number
of judges. `compare` warns when they are not the same.

## Looking for the cause

`diagnose.py` sends the findings, with the evidence of the judge, and the Markdown files of the copy
of the harness. The settings stay out, because they can contain secrets. The call is isolated like
the one of the judge. Its instructions are in `inputs/diagnosis/diagnosis.md`, which the user can
change. The format of the answer comes from the script, as for the judge.

The answer must give one lead for each finding, and each quote must be in the file that it names,
line breaks aside. If not, the script asks once more, then writes nothing. The leads are kept in
`results.json`, and `report.md` is written again with them. Continuing a campaign removes them,
because they did not see the new runs.

The model can also answer that the cause is not in the harness. Otherwise, it would always find an
instruction to blame, even when a tool was refused by the setup.

## Comparing two campaigns

`run` copies the harness into the folder of the campaign before the first run, with the same filter
as for the agent: links become files, and personal files are left out. The models are not written in
this copy, so it only shows what the user changed. `judge` keeps the copy of the campaign that it
grades again.

`compare.py` reads the two `results.json` and the two copies, and writes nothing. It uses Fisher's
exact test, because it stays valid with very few runs. Comparing the two intervals would be easier
to explain, but would miss real changes. Each scenario has its own test: with twenty scenarios,
expect up to one false alarm. A campaign older than this command has no copy: only its fingerprint
says whether the harness changed.

## Tests

The tests are in `.github/tests/`. To run them from the root of the clone:

```sh
PYTHONPATH=src python3 -m unittest discover .github/tests
```

The automated tests replace Claude Code with a small program that replays recorded output. They run
in CI on every pull request, and cost nothing. `.github/tests/check_claude_code.py` launches the
real Claude Code against a local server that plays the part of the model, to check its options after
an update, without any token.

Neither proves that the judge grades well: this takes the real runs planned in the
[roadmap](roadmap.md).

## What was checked

On Linux, with Claude Code 2.1.358, against such a local server:

- It loads a real harness once it is copied, with its subagents and skills, and leaves out the
  personal instructions.
- It loads the skills of the project, accepts one with `allowed-tools` when the script agrees, and
  ignores a call to an unknown skill.
- It lets the script answer the questions and the requests for approval of the agent.
- Without protection, an accepted command deleted the original folder. With `bwrap`, the same
  commands failed, and the run went on normally.

On macOS, the CI checks that a fake agent cannot read, change or delete the clone. The real Claude
Code has not been tried there yet.

## What the agent can still notice

- The path of the folder is that of a temporary folder.
- Claude Code introduces the agent as "a Claude agent, built on Anthropic's Claude Agent SDK" when a
  program launches it.
- If it looks for the clone, it finds an empty folder on Linux, and a refused access on macOS.
