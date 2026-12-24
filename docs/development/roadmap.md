# Roadmap

What the testbench must do is in the [specification](testbench-specs.md), and the technical choices
are in the [design](design.md).

The first version is ready when the testbench notices a rule removed on purpose from a harness, and
when its report lets the default agent find which one.

## Steps

Each step is one pull request or one trial, and starts when the previous one is accepted.

| Step | What we get | Agent tokens |
| --- | --- | --- |
| 1. Clone, fill, run | `./HarnessEval check` and `./HarnessEval run` with Claude Code, and recorded runs | 0 |
| 2. OpenCode | The same scenarios with a second coding tool | 0 |
| 3. Judge, verdict and report | Grades with evidence, `results.json` and `report.md` | 0 |
| 4. Budget, new grading and diagnosis | Cost estimate, `./HarnessEval judge` and `./HarnessEval diagnose` | 0 |
| 5. The skill | An agent knows how to use the testbench, and completes the scenarios and the project | One session to try it, not measured yet |
| 6. First real run | Proof that the whole chain works, one run per coding tool | About 44,000 with Claude Code, not measured with OpenCode, plus the judge |
| 7. The removed rule | Proof that the testbench finds a defect: 4 runs with the rule, 4 without | About 350,000, plus the judge |

No real run starts without an estimate and an explicit agreement. The estimates assume about 44,000
tokens per agent run, the average of 12 runs of one harness on Opus. Another harness or another model
can use a different number.

## Done when

1. **Clone, fill, run:** after a clone and a copy of a harness into `harness/`, one command runs the
   first scenarios in the example project, without any configuration. Each cause of an unusable run
   is covered by a test. An agent that tries to read, change or delete the clone fails, on macOS and
   on Linux. Nothing that the agent can see mentions the testbench. The README, the MIT licence and
   the CI are there.
2. **OpenCode:** the same scenario runs with both coding tools without a change, and no file outside
   `adapters/` names a coding tool.
3. **Judge, verdict and report:** a badly formatted answer, a very long trace, an agent that gives
   orders to the judge, and a disqualified run are each covered by a test.
4. **Budget, new grading and diagnosis:** no model is called without an agreement, and a new grading
   never runs the agent.
5. **The skill:** its examples pass `./HarnessEval check` in the automated tests, and from a new
   harness, an agent has completed a scenario and the project in a way that the user accepts.
6. **First real run:** the recorded traces replace the made-up data of the tests. The account and the
   model to use with OpenCode are chosen before this step.
7. **The removed rule:** without the rule, the criterion that covers it gets worse grades, and the
   diagnosis names the rule. The same runs are then graded twice, and compared with the grades of a
   human, to evaluate the judge.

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

- a second judge, to find disagreements;
- the automatic comparison of two versions, to catch a regression;
- scenarios hidden from the agent that improves itself;
- stopping as soon as the answer is clear, with a suitable statistical method;
- scenarios where the user answers the questions of the agent;
- a third coding tool, and harnesses that only exist as a plugin.
