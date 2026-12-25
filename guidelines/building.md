# How to build a harness from a spec

Write what you expect first, then the scenarios, then the harness. Each instruction is there because
a scenario failed without it, so the harness stays short.

1. **Write the spec.** Say what the agents must do, what they must never do, and when they must ask.
   Keep it out of `inputs/workspace/`, where the agent would read it.
2. **Write the scenarios from the spec**, with the [scenario](scenarios.md) and
   [rubric](rubrics.md) guidelines. Start with three to five. Keep one or two more aside, and do not
   look at them while you write the harness.
3. **Run them without a harness.** Empty `inputs/harness/`, but keep the folder. What already passes
   needs no instruction. Here, use `./hwb run`, not `--baseline`, which leaves out some scenarios.
4. **Pick one failure, and add the smallest instruction** that could fix it. Take it from the spec,
   never from the text of the scenario: the agent would learn the test, not the rule.
5. **Run this scenario again, then `./hwb compare`.** If the instruction did not help,
   remove it before you try another one.
6. **Repeat**, one failure at a time. To finish, run all the scenarios, with those that you kept
   aside.

## Add or change one agent or one skill

The same method works for a single piece, in a harness that already exists. The skill
`agentic-test-driven-development` of this repository guides your agent through it.

1. **Agree on the need**, and on the right form:

   | You need | Create |
   | --- | --- |
   | A rule that is true all the time | An instruction in `CLAUDE.md` or `AGENTS.md` |
   | Know-how that is only useful for some requests | A skill |
   | Work to do apart, with its own context, tools or model | An agent |

2. **Write the scenarios**, and the rubrics.
3. **First pass:** run them on the harness as it is, before you add or change anything. This
   is what the new version must improve.
4. **Read what failed, then create or change the piece.** Only write what answers a failure.
5. **Second pass:** run the same scenarios, unchanged, then `./hwb compare`.

What the first pass tells you:

| First pass | What it means |
| --- | --- |
| The work fails, for the reason that you expected | Create or change the piece |
| It fails for another reason, such as a refused command | Fix the scenario or the project, and run it again |
| The work is already good | This scenario does not justify the piece. If none does, leave the harness as it is |

One run per scenario shows what to work on, and proves nothing. To show that it helped,
plan at least four runs in each pass: from 0 of 4 to 4 of 4 is then a clear change.

## Good to know

- Each turn costs tokens. Work on one scenario at a time, and run them all only at the end.
- When you do not know which instruction to add, `./hwb diagnose` proposes one, even
  for an empty harness.
- `expected_skills` can name a skill before you write it. Until then, `run` shows a warning and the
  scenario always fails, so read its other criteria to know whether the work was already good.
