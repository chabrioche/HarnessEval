---
name: create-a-skill
description: Creates one new skill in inputs/harness/, scenarios first, as in test-driven development. Use it when the user wants to create, write or add a skill, or to teach their agents a method, a format or a procedure, even if they already have a draft. For a role that works apart, use create-an-agent.
---

# Create a skill, test first

The skill is written last, from what failed without it. Read the
[building guidelines](../../../guidelines/building.md) and the
[skill guidelines](../../../guidelines/skills.md) first: they give the method, and this skill adds the
steps.

## 1. Agree on the need

Ask, in one message, what is not already clear:

- what the agents must be able to do, and what they do wrong today;
- which requests must use the skill, in the words of a user, and which close ones must not;
- what only the user knows: their conventions, their tools, an example of good work.

Check that a skill is the right form, and say so if one instruction or an agent is enough. A skill must bring
what a model does not already know. Sum up the need in a few lines, and wait for the user to agree. These
lines are the specification: write them in a file outside `inputs/`.

## 2. Write the scenarios

Use `populate-scenarios`, from this specification, with these points:

- **Choose the name of the skill now**, and write it in `expected_skills` or `unexpected_skills`. `check`
  only warns that it does not exist yet.
- **Do not name the skill in a request**, not even as `/<name>`: it does not exist in the first pass.
- **Judge the work in the rubric.** Without the skill, a scenario with `expected_skills` always fails, so
  only the rubric can say whether the skill is needed.

## 3. First pass, without the skill

1. Keep any draft of the skill out of `inputs/harness/`, even if the user already has one: this pass shows
   what happens without it.
2. Agree on the cost and run the scenarios, with steps 1 and 2 of
   [run-harness-workbench](../run-harness-workbench/SKILL.md). Note the name of the campaign.
3. Read the traces, and tell the user which failures justify the skill, with the
   [table of the first pass](../../../guidelines/building.md#add-one-agent-or-one-skill). Leave out the
   grade of `expected_skills`.
4. If the work is already good everywhere, say it and propose to stop. Never make a scenario harder
   only to get a failure. If the user knows a real case that goes wrong, write this one.

## 4. Create the skill

Show the text to the user before you add it. Put it with the other skills of the harness, or in
`inputs/harness/.claude/skills/<name>/SKILL.md`, which OpenCode reads too.

- **The description decides when it is used.** Say what the skill does and when to use it, in the general
  words of a user, not in those of a scenario.
- **Write only what was missing in the first pass.** What the agent already did well needs no instruction.
- **Give the reason of a rule**, so that the agent can apply it to a case that you did not foresee.
- **Keep `SKILL.md` short.** Move what is only useful sometimes to another file of the folder, and say when to
  read it.

## 5. Second pass, with the skill

1. Run `./hwb check`, and fix the skill if it is not loaded.
2. Run the same scenarios, unchanged, with the same models and number of runs. This is a new expense, so
   ask again.
3. Run `./hwb compare` with the names of the two campaigns. Say what is better, what is worse and what is
   not proved. `BETTER` can only mean that the skill was used: look at the grades of the work, criterion by
   criterion, before you say that it improved.
4. If something still fails, find the cause in the trace, propose one change, and go back to 1. Change a
   scenario only when it is unclear, never to make it pass: then both passes must be run again.
5. When the user is satisfied, tell them to copy the whole folder of the skill to their own project.
