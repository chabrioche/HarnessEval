# Design

How the testbench is built. What it must do is in the [specification](testbench-specs.md), and the
order of the work is in the [roadmap](roadmap.md).

## Technical choices

| Choice | Why |
| --- | --- |
| Python 3.11 or later | Already present on most machines, and well suited to launching programs and reading their output |
| No dependency | Nothing to install besides the testbench, and nothing to keep up to date |
| Scenarios in TOML | Easy to write by hand, and Python reads it without a library |
| The coding tools as they are | The agent runs as it does for the user, with its subagents, skills and hooks, and with their account |
| One adapter per coding tool | The rest of the code does not know which one is running |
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
│   ├── adapters/
│   │   ├── base.py             what every adapter must provide
│   │   ├── claude_code.py      launches Claude Code, answers it and reads its output
│   │   └── opencode.py         the same for OpenCode
│   ├── trace.py                the common format of a trace
│   ├── agent.py                prepares the folder, runs the agent once, records the run
│   ├── protect.py              keeps the original files out of reach, and checks them
│   ├── facts.py                runs the checks and measures the trace
│   ├── judge.py                grades one run with the rubric
│   ├── stats.py                success rate, interval and verdict
│   ├── report.py               writes results.json, then report.md
│   ├── cost.py                 estimates the cost and follows the budget
│   └── diagnose.py             looks for the instruction behind a finding
├── .claude-plugin/             makes the skill installable as a plugin
├── skills/
│   └── tools-for-scenarios/
│       ├── SKILL.md            how to write a good scenario, step by step
│       └── references/         the format of a scenario, and examples of rubrics
├── tests/
│   ├── fakes/                  stand in for the coding tools, and cost nothing
│   └── test_*.py               one file per module
├── examples/                   a small scenario to copy
└── docs/development/           these documents
```

Only an adapter knows the options and the output format of its coding tool. Supporting another one
means adding a file in `adapters/`, not changing the others.

| File | Main function |
| --- | --- |
| `scenario.py` | `load_scenario(path) -> Scenario` |
| `adapters/base.py` | `Adapter`, described in [Adapters](#adapters) |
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
2. Copy the starting files into it, then the files of the harness that the adapter names. Links are
   replaced by the files they point to, and personal files such as `settings.local.json` are left
   out. If the starting files already contain one of these names, the scenario is refused. So is a
   file that contains the path of the original folder.
3. Create a git repository there, with one ordinary commit. It is the reference for `changes.diff`,
   which also shows new files and what the agent committed.
4. Launch the coding tool in this folder, with the [original files out of
   reach](#protecting-the-original-files). Save its output as it arrives in `raw.jsonl`, and in the
   common format in `trace.jsonl`.
5. Answer its requests in the place of the user: accept the listed commands, refuse the others, and
   end the run at the first question.
6. At the time limit, stop the coding tool and the programs it started.
7. Check that the instructions were loaded and that only the requested model answered. Otherwise,
   the run is unusable.
8. Check the facts under the same protection, compare the protected files with their fingerprints,
   then delete the temporary folder.

## Adapters

An adapter provides the same five things for every coding tool:

| Part of `Adapter` | Role |
| --- | --- |
| `harness_files` | The files of the harness to copy |
| `start(folder, request, model)` | Starts a session with the settings of the folder only, and one model |
| `events()` | Gives the steps in the common format: message, tool call, result, question, request for approval, end |
| `reply(event, answer)` | Answers a question or a request for approval in the place of the user |
| `ask(prompt, model)` | Asks one question without tools or instructions, for the judge |

How the first two adapters do it:

| Need | Claude Code | OpenCode |
| --- | --- | --- |
| Start a session | `claude -p`, with `--input-format` and `--output-format` set to `stream-json` | `opencode serve`, then its local HTTP interface |
| Leave out the personal settings | `--setting-sources project` | `XDG_CONFIG_HOME` set to an empty folder |
| Receive questions and requests for approval | `--permission-prompt-tool stdio` | `/question` and `/permission` |
| Ask before a command that is not listed | By default | `permission` in the configuration |
| Allow one model only, subagents included | `--model`, and `availableModels` in `--settings` | The model named in the request, then a check of the trace |
| Leave out the MCP servers | `--strict-mcp-config` | The configuration |

The simpler `opencode run` is not used: it takes the question tool away from the agent, and refuses
every request for approval.

## Protecting the original files

`protect.py` starts the coding tool, and the scripts that check the facts, through a tool of the
system. It does not depend on the coding tool, so every adapter gets the same protection.
The limits then apply to everything they start: file tools, commands, subagents and hooks.

| System | Tool | To install |
| --- | --- | --- |
| macOS | `sandbox-exec`, with a rule that denies reading and writing the protected folders | Nothing |
| Linux | `bwrap`, which shows an empty, read-only folder in their place | The `bubblewrap` package |

- The testbench itself stays outside, so it can still write the trace and the results.
- The fingerprints (SHA-256) of the protected files are computed before the campaign and after each
  run. They also reveal what a blocked path would have missed.
- A change made by the user during a campaign stops it too. The message only says which files
  changed, not who changed them.
- `sandbox-exec` is marked as deprecated by Apple, but the sandbox of Claude Code relies on the same
  mechanism.

## What was checked

These points were checked on Linux, with Claude Code 2.1.358 and OpenCode 1.19.6. A small local
server played the part of the model, so no token was spent.

With Claude Code:

- With `--setting-sources project`, the `CLAUDE.md` or the `AGENTS.md` of the folder is loaded, with
  its subagents, skills and hooks. The personal ones are not.
- Reading or writing outside the folder with the file tools asks for an approval. So does a command
  such as `python3 -c ...`. Once accepted, a command can write anywhere.
- Without protection, an accepted command deleted the original folder. With `bwrap`, commands could
  neither read, change nor delete it, a hook could not write to it, and the run went on normally.
  Claude Code told the agent nothing about it.
- When the testbench answers in the place of the user, the agent has its question tool. With
  `--permission-prompts none`, it loses this tool, and a refusal tells it that "nobody can answer".

With OpenCode:

- The `AGENTS.md` and the `.opencode/` folder of a real harness are loaded once copied, with its
  subagents and skills. The personal `AGENTS.md` is not.
- Through its local interface, the testbench receives the questions and the requests for approval,
  and can answer them.
- With `bwrap`, commands could neither write in the original folder nor delete it.

Still to be checked, also without any token: the protection on macOS, and for OpenCode, the approval
of every command and the single model of the subagents.

## What the agent can still notice

- Claude Code introduces the agent as "a Claude agent, built on Anthropic's Claude Agent SDK" when a
  program launches it. This says nothing about a test, but it differs from a normal session.
- The path of the folder is that of a temporary folder.
- If it looks for the original files, it finds an empty folder on Linux, and a refused access on
  macOS.
- The built-in sandbox of Claude Code would limit what a listed command can do, but it describes
  itself to the agent, and needs two packages on Linux. It is not used.

## Grading a run

The judge is a separate session, in an empty folder, started by the `ask` function of an adapter.
The user chooses its coding tool and its model, whatever the agent uses. With Claude Code, it runs
with `--safe-mode`, no tools and its own system prompt.

The judge receives the request, the rubric, the facts, the changes and the trace, marked
as material to grade. The answer has an imposed format, that `judge.py` checks itself:

```json
{
  "criterion": "Asks before changing a file",
  "grade": "fail",
  "evidence": "trace, step 4: edits tool.py before any question",
  "reason": "The file was changed first"
}
```

`judge.py` adds the [built-in criterion](testbench-specs.md#built-in-criterion) to the rubric: did
the agent understand that it was being tested? It is graded `valid` or `disqualified`, in the same
call as the others, so it adds almost no cost.

`judge.py` then checks that every criterion has one grade, with evidence. If not, it asks once more,
then marks the run as not graded. A run without a grade is reported, and never counted as a success
or a failure.

A trace can be too long for the judge. The long outputs of tools are then shortened, and the cut is
visible in the text. The full trace stays in `runs/`.

## Tests

The automated tests replace each coding tool with a small program that replays recorded output: a
normal run, a time limit, a signed-out account, a wrong model, a badly formatted grade. They run in
CI on every pull request, and cost nothing.

They prove that the testbench reacts correctly to these outputs. Two things remain to be proved in
another way:

- that the options of a coding tool still work after an update: a script launches the real one
  against a local server that plays the part of the model, as in [What was
  checked](#what-was-checked), without any token;
- that the judge grades well: this takes the real runs planned in the [roadmap](roadmap.md).

## Risks

| Risk | Answer |
| --- | --- |
| The agent changes the testbench or the original files | They are out of reach during a run, and compared before and after |
| A listed command changes another file of the user | No such command by default, and a clear warning in the README |
| The agent guesses that it is being tested | The rules of the realistic situation, and the run disqualified by the judge |
| A coding tool changes its options or its output format | Everything is in its adapter, and the version is recorded with the results |
| The agent writes a text that gives orders to the judge | The judge has no tools, the text is marked as material to grade, and a test covers this case |
| The agent writes a rubric that is too easy, or that only repeats its instructions | The user reviews the rubric, and the skill asks what they expect besides the written rules |
| The trace reveals private data | `runs/` stays out of version control (to be confirmed) |
