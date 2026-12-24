# How to build a harness from a spec

Write what you expect first, then the scenarios, then the harness. Each instruction is there because
a scenario failed without it, so the harness stays short.

1. **Write the spec.** Say what the agents must do, what they must never do, and when they must ask.
   Keep it out of `inputs/workspace/`, where the agent would read it.
2. **Write the scenarios from the spec**, with the [scenario](scenarios.md) and
   [rubric](rubrics.md) guidelines. Start with three to five. Keep one or two more aside, and do not
   look at them while you write the harness.
3. **Run them without a harness.** Empty `inputs/harness/`, but keep the folder. What already passes
   needs no instruction.
4. **Pick one failure, and add the smallest instruction** that could fix it. Take it from the spec,
   never from the text of the scenario: the agent would learn the test, not the rule.
5. **Run this scenario again, then `./HarnessEval compare`.** If the instruction did not help, remove
   it before you try another one.
6. **Repeat**, one failure at a time. To finish, run all the scenarios, with those that you kept
   aside.

## Good to know

- Each turn costs tokens. Work on one scenario at a time, and run them all only at the end.
- `diagnose` reads the instructions of the harness, so it cannot help while the harness is empty.
- `compare` shows the grades from the first turn, but it can show the change in the harness only once
  both campaigns have one.
- `expected_skills` and `unexpected_skills` can only name skills that exist. Add them to a scenario
  when you create the skill.
