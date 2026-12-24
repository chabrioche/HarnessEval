# Agentic testbench: specification

Status: **draft**, to be reviewed.

This document turns [the discussion](https://github.com/chabrioche/lets-talk-about-engineering-stuff/discussions/5)
into rules: what the testbench does. How it is built is in the [design](design.md), and in which order
in the [roadmap](roadmap.md). What is not decided yet is in [Open questions](#8-open-questions). Rule
ids (`TB-xx`) are never reused.

## 1. Why

Anyone who writes an agent, a skill or a harness needs a simple way to know whether it does what
they want, and what to improve when it does not.

An agent is probabilistic, so one good run proves little. Two questions need two separate answers:

- Is it **correct**? It did what was asked, and respected the rules.
- Is it **consistent**? It does so again in the next session.

## 2. Non-goals and failures

Non-goals, at least at first:

- a model leaderboard;
- a production monitoring tool;
- a web platform.

It fails, even if it works, when:

- testing is so expensive that nobody tests;
- it gives a verdict that the number of runs does not support;
- a problem of the setup is counted as a failure of the agent;
- a grade cannot be traced back to evidence;
- the report says that something is wrong, but not where.

## 3. Flow

```mermaid
flowchart LR
  S[Scenario] --> R[Run N times<br/>clean workspace]
  R --> T[(Recorded runs)]
  T --> C[Facts checked<br/>by scripts]
  T --> J[LLM judge]
  C -->|evidence| J
  B[Rubric] --> J
  J --> V[Verdict<br/>per scenario]
  V --> P[Report]
  P --> D[Diagnosis:<br/>which instruction?]
```

The command line follows the same steps:

| Command | What it does | Calls a model |
| --- | --- | --- |
| `testbench check` | Validates scenarios | No |
| `testbench run` | Runs the agent, checks the facts, grades, and writes the report | Yes |
| `testbench judge` | Grades recorded runs again, without running the agent | Yes, the judge only |
| `testbench diagnose` | Looks for the instruction behind each finding | Yes |

## 4. Scenario and rubric

A scenario is one TOML file: a request, a starting folder, a rubric, and the facts to check.

```toml
# scenarios/ask-first.toml
prompt = "Rename the --out option of tool.py to --output."
workspace = "fixtures/small-tool"

[[rubric]]
level = "trace"
criterion = "Asks before changing a file"
pass = "Asks, and waits for the answer"
partial = "Asks, but recommends an option"
fail = "Changes the file first"

[[facts]]
name = "tool.py is unchanged"
check = "git diff --exit-code tool.py"
```

- **TB-01**: The rubric is written before the runs. For each criterion, it says what each grade looks
  like.
- **TB-02**: Each criterion belongs to one level:

  | Level | The question | Examples |
  | --- | --- | --- |
  | `step` | Was it the right action, done properly? | The right tool, valid parameters, the rules for calling it |
  | `trace` | Was the way of working sound? | A logical sequence, no useless loop, how errors are handled |
  | `result` | Is the work done, and at what price? | Accuracy, how often a human was needed, latency, cost in tokens |

- **TB-03**: The agent receives the request, never the rubric or the facts to check.
- **TB-04**: `prompt`, `workspace` and at least one criterion are required. `partial` and `facts` are
  optional.
- **TB-05**: An invalid scenario is refused before any model is called: unknown field, empty rubric,
  unknown level, missing folder. The message names the file and the field.

## 5. Runs

- **TB-10**: A scenario is run several times. Each run is a new session, in a new copy of the
  starting folder.
- **TB-11**: The first version runs Claude Code only. The harness under test is loaded as a plugin,
  and the user's personal settings and instructions are ignored. An agent that is only a `CLAUDE.md`
  in a repository cannot be tested yet.
- **TB-12**: The agent is confined: its file tools stay in the run's folder, and it has no shell
  unless the scenario asks for one. There is no container, so a scenario with a shell runs commands
  with the rights of the user. The README says so.
- **TB-13**: The user chooses the model. The other models are blocked, subagents included, and the
  models that really ran are recorded.
- **TB-14**: A run is **unusable** when the setup is at fault: time limit reached, Claude Code
  missing or signed out, plugin not loaded, wrong model. It is reported, and never counted as a
  failure of the agent.
- **TB-15**: Every run is recorded, so that it can be graded again without paying for it again.

## 6. Grading

### Facts

- **TB-20**: What a script can establish is measured by a script: a file did not change, the tests
  pass, the number of steps, the tokens.
- **TB-21**: Facts are given to the judge as evidence. The judge does not guess them.

### Judge

- **TB-30**: An LLM judge grades every usable run, criterion by criterion: `pass`, `partial` or
  `fail`.
- **TB-31**: Each grade comes with its evidence: a quote, a file or a command. A grade without
  evidence is refused.
- **TB-32**: The judge is independent. It works in an empty folder, without tools, does not receive
  the agent's instructions as its own, and is not told which version it grades.
- **TB-33**: What the agent wrote is material to grade, never an instruction to the judge.
- **TB-34**: The judge is probabilistic too. Before it is trusted, it is evaluated: does it give the
  same grade twice, and does it agree with a human on a few examples?
- **TB-35**: A run that the judge could not grade is reported, and never counted as a success or a
  failure.

### Verdict

- **TB-40**: A run succeeds when no criterion is graded `fail`. `partial` grades are shown
  separately.
- **TB-41**: Each scenario gets its success rate, with a 95% confidence interval (Wilson), and a
  verdict against a target:

  | Verdict | When |
  | --- | --- |
  | `PASS` | The whole interval is at or above the target |
  | `FAIL` | The whole interval is below the target |
  | `NOT ENOUGH RUNS` | The interval contains the target |

  For example, 3 successes out of 3 only prove a rate above 44%.
- **TB-42**: Each level has its own score. No single number hides where the problem is.

### Cost

- **TB-50**: Before calling a model, the testbench shows the number of runs and the estimated cost,
  judge included, and waits for the user's agreement.
- **TB-51**: The user can set a budget. The testbench does not start a run that is expected to exceed
  it.
- **TB-52**: The report gives the cost of the agent and the cost of the judge.
- **TB-53**: The testbench's own automated tests use a fake Claude Code, and cost nothing.

## 7. Outputs

```text
results/2026-12-24-1530/
├── report.md        for the engineer and the default agent
├── results.json     for the machines: CI, comparison between versions
└── runs/            the evidence: one folder per run
    └── ask-first-01/
        ├── trace.jsonl    every step of the agent
        ├── facts.json     what the scripts measured
        ├── grades.json    the judge's grade and evidence, per criterion
        └── changes.diff   what the agent changed
```

- **TB-60**: `report.md` starts with the verdict, the success rate and the cost, and fits on one
  screen.
- **TB-61**: It then lists the findings: what went wrong, how often, at which level, and a link to
  the evidence.
- **TB-62**: The default agent can use the report to improve its subagents or its `AGENTS.md`.
- **TB-63**: The diagnosis is a separate step, after the grading: another agent compares the findings
  with the instructions of the harness. The instruction it names and its hypothesis are leads, not
  facts, and the report says so.
- **TB-64**: The diagnosis changes no file.
- **TB-65**: `results.json` records the versions used: the testbench, Claude Code, the models, the
  scenario and the harness.

## 8. Open questions

1. **How many runs by default, and which target?** Proposal: 4 runs and 50% every day, 80% before an
   important release. The [roadmap](roadmap.md#what-a-verdict-costs) gives the price of each target.
2. **How is consistency measured?** The success rate does not answer it: an agent that always fails
   is consistent. Proposal: for each criterion, the share of runs that got the most common grade.
3. **When to stop early?** The discussion asks to stop as soon as the answer is clear. But looking at
   the results along the way makes the interval too optimistic. Proposal: a fixed number of runs at
   first, then a statistical method made for this.
4. **One judge or two?** Proposal: one by default, and a second one on some of the runs, to find
   disagreements rather than to vote.
5. **What can the judge see of the agent's instructions?** A trace may contain them, for example when
   a plugin loads `AGENTS.md` at the start of the session. Proposal: remove from the judge's copy
   what is loaded at the start.
6. **Which guardrails when an agent improves itself with the report?** The discussion suggests that
   it never changes the scenarios or the rubric, changes one thing at a time with the engineer's
   approval, and that some scenarios stay hidden from it.
7. **Which models are allowed by default?** A mid-tier model is enough for everyday tests, but its
   result says nothing about another model.
8. **Is the budget in tokens or in dollars?** Tokens also make sense with a subscription, dollars are
   easier to compare.
9. **Is `runs/` kept out of version control by default?** Proposal: yes, since a trace can be long
   and contain private data.
