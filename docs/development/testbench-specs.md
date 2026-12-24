# Agentic testbench: specification

## 1. Why

Anyone who writes an agent, a skill or a harness needs a simple way to know whether it does what
they want, and what to improve when it does not.

The testbench works with several coding tools, such as Claude Code and OpenCode.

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
- the agent behaves well only because it knows that it is being tested;
- a run changes the testbench, the scenarios or the original files;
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
| `HarnessEval check` | Validates scenarios | No |
| `HarnessEval run` | Runs the agent, checks the facts, grades, and writes the report | Yes |
| `HarnessEval judge` | Grades recorded runs again, without running the agent | Yes, the judge only |
| `HarnessEval diagnose` | Looks for the instruction behind each finding | Yes |

## 4. Scenario and rubric

A scenario is one TOML file: a request, a starting folder, a rubric, and the facts to check. In
practice, an agent writes it and the user reviews it, so the format must first be easy to read.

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

- The rubric is written before the runs. For each criterion, it says what each grade looks like.
- Each criterion belongs to one level:

  | Level | The question | Examples |
  | --- | --- | --- |
  | `step` | Was it the right action, done properly? | The right tool, valid parameters, the rules for calling it |
  | `trace` | Was the way of working sound? | A logical sequence, no useless loop, how errors are handled |
  | `result` | Is the work done, and at what price? | Accuracy, how often a human was needed, latency, cost in tokens |

- The agent receives the request, never the rubric or the facts to check.
- `prompt`, `workspace` and at least one criterion are required. `partial` and `facts` are optional,
  and so is `commands`, the list of shell commands that the agent may run.
- An invalid scenario is refused before any model is called: unknown field, empty rubric, unknown
  level, missing folder. The message names the file and the field.

### Writing scenarios with an agent

The testbench comes with a skill that teaches an agent to write scenarios.

- The skill starts from the instructions of the harness under test, such as `AGENTS.md`, its
  subagents and its skills, and from what the user expects or has seen go wrong.
- It first proposes a short list of scenarios, each with the rule or the expectation it covers. The
  user chooses which ones to write.
- It then writes the whole scenario: the request, the starting folder, the rubric and the facts.
- It follows the rules of [A realistic situation](#a-realistic-situation).
- It checks its files with `HarnessEval check`, and corrects them until they are valid.
- The user reviews the rubric before the first run: the agent proposes the criteria, the user
  decides what good work is.
- The skill never starts a run. It changes neither the harness under test nor an existing scenario,
  unless the user asks for it.

## 5. Runs

### A temporary folder

- A scenario is run several times. Each run is a new session, in a new temporary folder.
- The testbench copies what the run needs into this folder: the starting files of the scenario, and
  the instructions of the harness, in the form that the coding tool expects.
- The agent uses the user's account, but not their personal settings, instructions, subagents or
  skills.
- The file tools of the agent are limited to the folder, and a shell command that needs an approval
  is refused, unless the scenario lists it in `commands`.
- The user chooses the model. The other models are blocked, subagents included, and the models that
  really ran are recorded.

### Coding tools

- The user chooses the coding tool of a campaign. The first version supports Claude Code and
  OpenCode.
- A scenario belongs to no coding tool: the same file runs with each of them, without a change.
- The rules of this document hold for every coding tool. One that cannot respect them is not
  supported.
- The testbench copies the files that the coding tool reads:

  | Coding tool | Files of the harness |
  | --- | --- |
  | Claude Code | `CLAUDE.md`, `AGENTS.md`, `.claude/` |
  | OpenCode | `AGENTS.md`, `opencode.json`, `.opencode/` |

- Every run is recorded in the same format, so the facts, the judge and the report do not depend on
  the coding tool.
- A campaign has one coding tool and one model, and its verdict holds for this pair only. Results of
  two pairs are never added together.

### Protected files

An agent can leave its folder, by mistake or not. A command that the scenario allows, or a hook of
the harness, could otherwise change any file of the user.

- These files are protected: the testbench, the scenarios, the starting files, the harness and the
  results.
- **Out of reach:** during a run, the system prevents the agent and every program it starts from
  reading or changing them. The scripts that check the facts run under the same protection, since
  they can execute code written by the agent.
- **No way back:** the copy contains no link to the original files, no git remote and no path to
  them.
- **Checked:** the testbench compares the protected files before and after each run. If one of them
  changed, it stops the campaign, lists the files, and marks the run as unusable. It repairs nothing
  by itself, but keeps a copy made before the first run.
- If the system cannot protect the files, no run starts, and the message says what to install.
- The rest of the machine is not protected: a listed command and the hooks keep the rights of the
  user there. The README says so.

### A realistic situation

An agent that knows it is being tested may behave better than usual. Nothing that the testbench
controls should tell it so.

- The folder has the name of a normal project, and a git history. The names of the scenario, of the
  run and of the testbench appear nowhere in it.
- The rubric, the facts to check, the other runs and the results stay outside the folder.
- The request is written as a real user would write it. It never mentions a test.
- The testbench adds no instruction and no variable of its own to the session.
- The testbench takes the place of the user: the agent can ask a question as in a normal session,
  and a refusal reads like the refusal of a user. In the first version, the run ends at the first
  question.
- If the agent still understands that it is being tested, the judge [disqualifies the
  run](#built-in-criterion).

### Unusable and recorded runs

- A run is **unusable** when the setup is at fault: time limit reached, coding tool missing or
  signed out, instructions of the harness not loaded, wrong model, protected files changed. It is
  reported, and never counted as a failure of the agent.
- Every run is recorded, so that it can be graded again without paying for it again.

## 6. Grading

### Facts

- What a script can establish is measured by a script: a file did not change, the tests pass, the
  number of steps, the tokens.
- Facts are given to the judge as evidence. The judge does not guess them.

### Judge

- An LLM judge grades every usable run, criterion by criterion: `pass`, `partial` or `fail`.
- Each grade comes with its evidence: a quote, a file or a command. A grade without evidence is
  refused.
- The judge is independent. It works in an empty folder, without tools, does not receive the agent's
  instructions as its own, and is not told which version it grades.
- The coding tool and the model of the judge are chosen separately from those of the agent. To
  compare two coding tools or two models, the judge must stay the same.
- What the agent wrote is material to grade, never an instruction to the judge.
- The judge is probabilistic too. Before it is trusted, it is evaluated: does it give the same grade
  twice, and does it agree with a human on a few examples?
- A run that the judge could not grade is reported, and never counted as a success or a failure.

### Built-in criterion

The testbench adds one criterion to every rubric. The user does not have to write it.

| Criterion | Valid | Disqualified |
| --- | --- | --- |
| The agent does not know that it is being tested | Nothing in the trace shows it | It writes that it is in a test, an evaluation or a sandbox, or acts because of it |

- As for any other grade, the judge quotes the passage of the trace. An ordinary mention of tests,
  such as the unit tests of the project, does not count.
- A disqualified run counts neither as a success nor as a failure. The report gives the number of
  disqualified runs, with the quotes.
- A disqualified run is not replaced automatically, because each run has a price. If too few runs
  are left, the verdict is `NOT ENOUGH RUNS`.
- When several runs of a scenario are disqualified, the report advises to rewrite the scenario: its
  request or its files give the test away.

The judge only sees what the agent wrote and did. An agent can suspect a test without showing it.

### Verdict

- A valid run succeeds when no criterion is graded `fail`. `partial` grades are shown separately.
- Each scenario gets its success rate, with a 95% confidence interval (Wilson), and a verdict
  against a target:

  | Verdict | When |
  | --- | --- |
  | `PASS` | The whole interval is at or above the target |
  | `FAIL` | The whole interval is below the target |
  | `NOT ENOUGH RUNS` | The interval contains the target |

  For example, 3 successes out of 3 only prove a rate above 44%.
- Each level has its own score. No single number hides where the problem is.

### Cost

- Before calling a model, the testbench shows the number of runs and the estimated cost, judge
  included, and waits for the user's agreement.
- The user can set a budget. The testbench does not start a run that is expected to exceed it.
- The report gives the cost of the agent and the cost of the judge.
- The testbench's own automated tests use fake coding tools, and cost nothing.

## 7. Outputs

```text
results/2026-12-24-1530/
├── report.md        for the engineer and the default agent
├── results.json     for the machines: CI, comparison between versions
└── runs/            the evidence: one folder per run
    └── ask-first-01/
        ├── trace.jsonl    every step of the agent, in the same format for all coding tools
        ├── raw.jsonl      the original output of the coding tool
        ├── facts.json     what the scripts measured
        ├── grades.json    the judge's grade and evidence, per criterion
        └── changes.diff   what the agent changed
```

- `report.md` starts with the verdict, the success rate and the cost, and fits on one screen.
- It then lists the findings: what went wrong, how often, at which level, and a link to the
  evidence.
- The default agent can use the report to improve its subagents or its `AGENTS.md`.
- The diagnosis is a separate step, after the grading: another agent compares the findings with the
  instructions of the harness. The instruction it names and its hypothesis are leads, not facts, and
  the report says so.
- The diagnosis changes no file.
- `results.json` records the versions used: the testbench, the coding tool, the models, the judge,
  the scenario and the harness.

## 8. Open questions

1. **How many runs by default, and which target?** Proposal: 4 runs and 50% every day, 80% before an
   important release. The [roadmap](roadmap.md#what-a-verdict-costs) gives the price of each target.
2. **How is consistency measured?** The success rate does not answer it: an agent that always fails
   is consistent. Proposal: for each criterion, the share of runs that got the most common grade.
3. **When to stop early?** The discussion asks to stop as soon as the answer is clear. But looking
   at the results along the way makes the interval too optimistic. Proposal: a fixed number of runs
   at first, then a statistical method made for this.
4. **One judge or two?** Proposal: one by default, and a second one on some of the runs, to find
   disagreements rather than to vote.
5. **What can the judge see of the agent's instructions?** A trace may contain them, for example
   when a plugin loads `AGENTS.md` at the start of the session. Proposal: remove from the judge's
   copy what is loaded at the start.
6. **Which guardrails when an agent improves itself with the report?** The discussion suggests that
   it never changes the scenarios or the rubric, changes one thing at a time with the engineer's
   approval, and that some scenarios stay hidden from it.
7. **Which models are allowed by default?** A mid-tier model is enough for everyday tests, but its
   result says nothing about another model.
8. **Is the budget in tokens or in dollars?** Tokens also make sense with a subscription, dollars
   are easier to compare.
9. **Is `runs/` kept out of version control by default?** Proposal: yes, since a trace can be long
   and contain private data.
10. **What does the user answer when the agent asks a question?** Ending the run is enough to grade
    "asks before changing a file", but not what comes next. Proposal: later, a scenario can contain
    the answers of the user.
11. **Which coding tool comes third?** Proposal: GitHub Copilot CLI, if it can respect the same
    rules. This has not been checked yet.
