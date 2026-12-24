# Design

How the testbench is built. What it must do is in the [specification](testbench-specs.md), and the
order of the work is in the [roadmap](roadmap.md).

## Technical choices

| Choice | Why |
| --- | --- |
| A script in the clone | The user clones and runs it, without installing a package |
| Python 3.11 or later, no library | Well suited to launching programs, and nothing else to install |
| Scenarios in TOML | Easy to read, and Python reads it without a library |
| A temporary folder for each run | No container: the script copies the files and starts |
| The coding tools as they are | The agent runs as it does for the user, with its subagents, skills and hooks |
| Written from scratch | Building on Harbor would have meant containers; extending Caliper would have meant changing a tool made for skills |

## Which file does what

```text
agentic-testbench/
├── HarnessEval                 the script: checks the Python version, then calls testbench/cli.py
├── harness/                    the user's harness (ignored by git)
├── workspace/                  the fictional project, with an example
├── scenarios/                  one TOML file per scenario
├── results/                    the reports (ignored by git)
├── testbench/
│   ├── cli.py                  the commands and the questions to the user
│   ├── scenario.py             reads and validates a scenario
│   ├── agent.py                prepares the folder, runs the agent once, records the run
│   ├── protect.py              keeps the clone out of reach, and checks it
│   ├── adapters/
│   │   ├── base.py             what every adapter must provide, and the common trace format
│   │   ├── claude_code.py      launches Claude Code, answers it and reads its output
│   │   └── opencode.py         the same for OpenCode
│   ├── facts.py                runs the checks and measures the trace
│   ├── judge.py                grades one run with the rubric
│   ├── stats.py                success rate, interval and verdict
│   ├── cost.py                 estimates the cost and follows the budget
│   ├── report.py               writes results.json, then report.md
│   └── diagnose.py             looks for the instruction behind a finding
├── .claude/skills/
│   └── tools-for-harness-evaluation/   the skill, read by both coding tools
├── tests/                      the tests, with fake coding tools that cost nothing
└── docs/development/           these documents
```

Only an adapter knows the options and the output of its coding tool. Supporting another one means
adding one file in `adapters/`.

## What happens during `./HarnessEval run`

```mermaid
flowchart TD
  A["scenario.py<br/>validates the scenarios"] --> C["cost.py<br/>shows the estimate"]
  C --> D{User agrees?}
  D -->|no| X[Stop, nothing spent]
  D -->|yes| E["agent.py<br/>runs the agent"]
  E --> F["facts.py<br/>checks the facts"]
  F --> G["judge.py<br/>grades the run"]
  G -->|next run| E
  G -->|last run| H["stats.py<br/>computes the verdict"]
  H --> I["report.py<br/>writes the report"]
```

For each run, `agent.py`:

1. Creates a temporary folder with a neutral name, such as `project`.
2. Copies `workspace/`, then the harness into it. If both contain the same file, the run is refused.
   Links are replaced by the files they point to, and personal files such as `settings.local.json`
   are left out. A file that contains the path of the clone is refused.
3. Creates a git repository there, with one ordinary commit. It is the reference for `changes.diff`.
4. Launches the coding tool, and records each step in `trace.jsonl` as it arrives.
5. Answers in the place of the user: accepts the listed commands, refuses the others, and ends the
   run at the first question.
6. At the time limit, stops the coding tool and the programs it started.
7. Checks that the harness was loaded, that only the requested model answered, and that no protected
   file changed.

Each step writes its files before the next one starts. If the judge fails, `./HarnessEval judge`
starts again from the recorded run.

## The skill

`tools-for-harness-evaluation` is only text: `SKILL.md` gives the steps and the commands, and
`references/` describes the format of a scenario, with examples. It explains what makes a good test:

- the project is small and believable, and the request sounds like a real one;
- each criterion covers one thing, and can be graded from the trace or the files;
- a grade describes what the agent does, not an opinion such as "good quality";
- what a script can check is a fact, not a criterion.

An automated test checks that its examples are valid scenarios. The estimate and the question of
`./HarnessEval run` remain when an agent starts it: the skill says to pass `--yes` only once the user
has seen the cost and agreed.

## Adapters

| Need | Claude Code | OpenCode |
| --- | --- | --- |
| Files copied from `harness/` | `CLAUDE.md`, `AGENTS.md`, `.claude/` | `AGENTS.md`, `opencode.json`, `.opencode/` |
| Start a session | `claude -p`, with `stream-json` as input and output | `opencode serve`, then its local HTTP interface |
| Leave out the personal settings | `--setting-sources project` | `XDG_CONFIG_HOME` set to an empty folder |
| Receive questions and requests for approval | `--permission-prompt-tool stdio` | `/question` and `/permission` |
| Allow one model only | `--model`, and `availableModels` in `--settings` | The model named in the request, then a check of the trace |
| Leave out the MCP servers | `--strict-mcp-config` | The configuration |

The simpler options, `--permission-prompts none` and `opencode run`, are not used: they take the
question tool away from the agent.

An adapter also has an `ask` function: one question, without tools or instructions, for the judge.

## Protecting the clone

`protect.py` starts the coding tool, and the scripts that check the facts, through a tool of the
system. The limits apply to everything they start: commands, subagents and hooks.

| System | Tool | To install |
| --- | --- | --- |
| macOS | `sandbox-exec`, with a rule that denies reading and writing the clone | Nothing |
| Linux | `bwrap`, which shows an empty, read-only folder in its place | The `bubblewrap` package |

If `harness/` or `workspace/` is a link to another folder, this folder is protected too. The script
itself stays outside, so it can write the results. A SHA-256 fingerprint of each protected file,
before the campaign and after each run, reveals what a blocked path would have missed. A change made
by the user during a campaign stops it too.

## Grading a run

The judge receives the request, the rubric, the facts, the changes and the trace, marked as material
to grade. It answers in an imposed format:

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

## Tests

The automated tests replace each coding tool with a small program that replays recorded output. They
run in CI on every pull request, and cost nothing. Another script launches the real coding tools
against a local server that plays the part of the model, to check their options after an update,
without any token.

Neither proves that the judge grades well: this takes the real runs planned in the
[roadmap](roadmap.md).

## What was checked

On Linux, with Claude Code 2.1.358 and OpenCode 1.19.6, against such a local server:

- Both load a real harness once it is copied, with its subagents and skills, and leave out the
  personal instructions.
- Both let the script answer the questions and the requests for approval of the agent.
- Without protection, an accepted command deleted the original folder. With `bwrap`, the same commands
  failed, and the run went on normally.

Still to be checked, also without any token: the protection on macOS, and for OpenCode, the approval
of every command and the single model of the subagents.

## What the agent can still notice

- The path of the folder is that of a temporary folder.
- Claude Code introduces the agent as "a Claude agent, built on Anthropic's Claude Agent SDK" when a
  program launches it.
- If it looks for the clone, it finds an empty folder on Linux, and a refused access on macOS.
