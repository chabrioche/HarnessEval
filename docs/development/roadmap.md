# Roadmap

What the testbench must do is in the [specification](testbench-specs.md), and the technical choices
are in the [design](design.md).

The first version is ready when the testbench notices a rule removed on purpose from a harness, and
when its report lets the default agent find which one.

## Steps

Each step is one pull request or one trial, and starts when the previous one is accepted.

| Step | What we get | Agent tokens | Status |
| --- | --- | --- | --- |
| 1. Scenarios and runs | `HarnessEval check` and `HarnessEval run` with Claude Code, and recorded traces | 0 | In progress |
| 2. OpenCode | The same scenarios and the same trace format with a second coding tool | 0 | To do |
| 3. Judge, verdict and report | Grades with evidence, `results.json` and `report.md` | 0 | To do |
| 4. Budget, new grading and diagnosis | Cost estimate and budget, `HarnessEval judge` and `HarnessEval diagnose` | 0 | To do |
| 5. Scenario skill | An agent writes the scenarios, and the user reviews them | 0 to develop; trying it uses one session, not measured yet | To do |
| 6. First real run | Proof that the whole chain works with each coding tool | about 44,000 with Claude Code, not measured with OpenCode, plus the judge | To do |
| 7. The removed rule | Proof that the testbench finds a defect | about 350,000, plus the judge | To do |

Steps 1 to 5 are developed with fake coding tools that replay recorded answers. No real run starts
without an estimate and an explicit agreement.

The estimates assume about 44,000 tokens per agent run, the average of 12 runs of one harness on
Opus. Another harness or another model can use a different number.

### 1. Scenarios and runs

Covers [Scenario and rubric](testbench-specs.md#4-scenario-and-rubric) and
[Runs](testbench-specs.md#5-runs).

- Read and validate a scenario.
- Copy the starting files and the harness into a new temporary folder.
- Write the common trace format and the adapter for Claude Code.
- Run Claude Code there, answer in the place of the user, and record the trace and the changes.
- Keep the original files out of reach on macOS and Linux, and check them after each run.
- Keep every sign of the testbench out of what the agent can see.
- Mark a run as unusable when the setup is at fault.
- Add the MIT licence, a short README and the CI.

Done when: the time limit, a missing or signed-out Claude Code, instructions that are not loaded and
a wrong model are each covered by a test, and another test checks that nothing in the folder, the
request or the environment mentions the testbench. An agent that tries to read, change or delete the
original files, with a tool, a command or a hook, must fail on macOS and on Linux.

### 2. OpenCode

Covers [Coding tools](testbench-specs.md#coding-tools).

- Write the adapter for OpenCode.
- Correct the common part wherever it was made for Claude Code only.

It comes before the judge, because the judge, the facts and the report all read the common trace.

Done when: the same scenario runs with both coding tools without a change, both pass the same tests,
and no file outside `adapters/` names a coding tool.

### 3. Judge, verdict and report

Covers [Grading](testbench-specs.md#6-grading) and [Outputs](testbench-specs.md#7-outputs), except
the budget and the diagnosis.

- Check the facts, then grade each run with the rubric.
- Disqualify the runs where the agent understood that it was being tested.
- Compute the success rate, its interval and the verdict.
- Write `results.json`, then `report.md` from it.

Done when: a badly formatted answer from the judge, a very long trace, and an agent that tries to
give orders to the judge are each covered by a test, and so is a disqualified run that changes
neither the successes nor the failures.

### 4. Budget, new grading and diagnosis

Covers [Cost](testbench-specs.md#cost), and the diagnosis in
[Outputs](testbench-specs.md#7-outputs).

- Show the estimated cost, wait for an agreement, and respect the budget.
- Grade a recorded campaign again.
- Compare the findings with the instructions of the harness, and suggest a lead.

Done when: no model is called without an agreement, and a new grading never runs the agent.

### 5. Scenario skill

Covers [Writing scenarios with an agent](testbench-specs.md#writing-scenarios-with-an-agent).

- Write the skill `tools-for-scenarios` and its reference of the format.
- Make it installable in Claude Code and in OpenCode.
- Try it on a real harness, with the user's agreement.

Done when: the examples of the skill pass `HarnessEval check` in the automated tests, and the skill
has written a scenario that the user accepts.

### 6. First real run

One scenario written with the skill, and one run with each coding tool, on a real harness. The
recorded traces also replace the made-up data of the fake coding tools.

OpenCode has its own accounts and models. Which one to use, and at what price, is decided before
this step.

### 7. The removed rule

The same scenario with Claude Code, 4 runs with the complete harness and 4 runs without one of its
rules.

The recorded runs are then used to evaluate the judge: grade them twice, and compare with the
grades of a human.

Done when: the version without the rule gets worse grades on the criterion that covers it, and the
diagnosis names that rule.

## What a verdict costs

The higher the target, the more runs it takes. This is the minimum to get `PASS` on one scenario
when every run succeeds:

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
- a third coding tool;
- harnesses that only exist as a plugin;
- scenarios where the user answers the questions of the agent.
