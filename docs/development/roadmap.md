# Roadmap

What the testbench must do is in the [specification](testbench-specs.md), and the technical choices
are in the [design](design.md).

The first version is ready when the testbench notices a rule removed on purpose from a harness, and
when its report lets the default agent find which one.

## Steps

Each step is one pull request or one trial, and starts when the previous one is accepted.

| Step | What we get | Agent tokens |
| --- | --- | --- |
| 1. The whole chain | `./HarnessEval check`, `run` and `judge`: recorded runs, grades with evidence, verdict, report, estimate and budget | 0 |
| 2. The two skills | An agent fills in the project and the scenarios for a new harness | One session to try them, not measured yet |
| 3. First real run | Proof that the whole chain works, with one run | About 44,000, plus the judge |
| 4. The comparison | A copy of the harness in each campaign, and `./HarnessEval compare` | 0 |
| 5. The diagnosis | `./HarnessEval diagnose` | 0 |
| 6. The removed rule | Proof that the testbench finds a defect: 4 runs with the rule, 4 without | About 350,000, plus the judge |

No real run starts without an estimate and an explicit agreement. The estimates assume about 44,000
tokens per agent run, the average of 12 runs of one harness on Opus. Another harness or another
model can use a different number.

## Done when

1. **The whole chain:** right after a clone, one command runs the example scenarios on the example
   agents, without changing `inputs/config.toml`. It also works once `inputs/harness/` is replaced.
   - Each cause of an unusable run is covered by a test.
   - An agent that tries to read, change or delete the clone fails, on macOS and on Linux.
   - Nothing that the agent can see mentions the testbench.
   - The default judge can be replaced, and several judges can grade the same run.
   - A badly formatted answer, a very long trace, an agent that gives orders to the judge, and a
     disqualified run are each covered by a test.
   - No model is called without an agreement, and a new grading never runs the agent.
   - The README, the MIT licence and the CI are there.
2. **The two skills:** from a new harness, an agent has filled in the project and a scenario in a
   way that the user accepts.
3. **First real run:** the recorded traces replace the made-up data of the tests.
4. **The comparison:** it shows the change in the harness next to the change in the grades, and
   never calls a gap clear when chance can explain it.
5. **The diagnosis:** each finding comes with the instruction that may cause it, given as a lead.
6. **The removed rule:** without the rule, the criterion that covers it gets worse grades, and the
   diagnosis names the rule. The same runs are then graded twice, and compared with the grades of a
   human, to evaluate the judge.

## What a verdict costs

The user chooses the number of runs, 4 in the `inputs/config.toml` that comes with the testbench.
The higher the target, the more runs it takes: this is the minimum to get `PASS` on one scenario
when every run succeeds:

| Target | Runs | Agent tokens, about |
| --- | --- | --- |
| 50% | 4 | 180,000 |
| 70% | 9 | 400,000 |
| 80% | 16 | 710,000 |
| 90% | 35 | 1,550,000 |

## Later

- running the comparison in CI, to catch a regression;
- scenarios hidden from the agent that improves itself;
- scenarios where the user answers the questions of the agent;
- other coding tools, starting with OpenCode;
- harnesses that only exist as a plugin.
