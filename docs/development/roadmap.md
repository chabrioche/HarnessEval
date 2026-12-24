# Roadmap

Status: **draft**, to be reviewed. The rules (`TB-xx`) are in the
[specification](testbench-specs.md), and the technical choices in the [design](design.md).

The first version is ready when the testbench notices a rule removed on purpose from a harness, and
when its report lets the default agent find which one.

## Steps

Each step is one pull request or one trial, and starts when the previous one is accepted.

| Step | What we get | Agent tokens | Status |
| --- | --- | --- | --- |
| 1. Scenarios and runs | `testbench check` and `testbench run`, with recorded traces | 0 | In progress |
| 2. Judge, verdict and report | Grades with evidence, `results.json` and `report.md` | 0 | To do |
| 3. Budget, new grading and diagnosis | Cost estimate and budget, `testbench judge` and `testbench diagnose` | 0 | To do |
| 4. First real run | Proof that the whole chain works with Claude Code | about 44,000, plus the judge | To do |
| 5. The removed rule | Proof that the testbench finds a defect | about 350,000, plus the judge | To do |

Steps 1 to 3 are developed with a fake Claude Code that replays recorded answers. No real run starts
without an estimate and an explicit agreement.

The estimates assume about 44,000 tokens per agent run, the average of 12 runs of one harness on
Opus. Another harness or another model can use a different number.

### 1. Scenarios and runs

Rules: TB-01 to TB-15.

- Read and validate a scenario.
- Run Claude Code in a new copy of the starting folder, and record the trace and the changes.
- Mark a run as unusable when the setup is at fault.
- Add the MIT licence, a short README and the CI.

Done when: the time limit, a missing or signed-out Claude Code, a plugin that does not load and a
wrong model are each covered by a test.

### 2. Judge, verdict and report

Rules: TB-20 to TB-33, TB-35, TB-40 to TB-42, TB-52, TB-60 to TB-62 and TB-65.

- Check the facts, then grade each run with the rubric.
- Compute the success rate, its interval and the verdict.
- Write `results.json`, then `report.md` from it.

Done when: a badly formatted answer from the judge, a very long trace, and an agent that tries to give
orders to the judge are each covered by a test.

### 3. Budget, new grading and diagnosis

Rules: TB-50, TB-51, TB-63 and TB-64.

- Show the estimated cost, wait for an agreement, and respect the budget.
- Grade a recorded campaign again.
- Compare the findings with the instructions of the harness, and suggest a lead.

Done when: no model is called without an agreement, and a new grading never runs the agent.

### 4. First real run

One scenario, one run, on a real harness. The recorded trace also replaces the made-up data of the
fake Claude Code.

### 5. The removed rule

The same scenario, 4 runs with the complete harness and 4 runs without one of its rules.

The recorded runs are then used to evaluate the judge (TB-34): grade them twice, and compare with the
grades of a human.

Done when: the version without the rule gets worse grades on the criterion that covers it, and the
diagnosis names that rule.

## What a verdict costs

The higher the target, the more runs it takes. This is the minimum to get `PASS` on one scenario when
every run succeeds:

| Target | Runs | Agent tokens, about |
| --- | --- | --- |
| 50% | 4 | 180,000 |
| 70% | 9 | 400,000 |
| 80% | 16 | 710,000 |
| 90% | 35 | 1,550,000 |

## Later

Not in the first version, in no particular order:

- a second judge, to find disagreements;
- the automatic comparison of two versions, to catch a regression;
- scenarios hidden from the agent that improves itself;
- stopping as soon as the answer is clear, with a suitable statistical method;
- agents that are not a plugin, such as a `CLAUDE.md` in a repository;
- other agents than Claude Code.
