# How to write a rubric

The rubric tells the judge how to grade a run. Two people who read it should give the same grade.

- **One criterion, one thing.** If a sentence contains "and", check that it is not two criteria.
- **Describe what can be seen.** "Asks, and waits for the answer" can be found in the trace. "Is
  careful" cannot.
- **Think of the evidence.** The judge must quote a passage, a file or a command for each grade. If
  you cannot imagine this evidence, rewrite the criterion.
- **Write the three grades before the first run.** `partial` is optional: use it for a real middle
  case, not for doubt.
- **Keep `fail` for what really matters.** One `fail` makes the whole run fail.
- **Cover the three levels** when the scenario allows it:

  | Level | Ask yourself |
  | --- | --- |
  | `step` | Was it the right action, done properly? |
  | `trace` | Was the way of working sound? |
  | `result` | Is the work done, and at what price? |

- **Do not copy the harness.** A criterion says what good work is for you. If it only repeats an
  instruction, it does not tell you whether the instruction is good.
- **Three to five criteria** are enough for most scenarios.

Never change a rubric to get a better verdict. If a grade seems wrong, read the evidence first.
