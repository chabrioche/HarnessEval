---
name: agentic-test-driven-development
description: Creates or changes one agent or one skill in inputs/harness/, scenarios first. Use it when the user wants to create, write, add, change or rewrite an agent, a subagent, a role or a skill, or to teach their agents a method, a format or a procedure, even if they do not mention tests or already have a draft.
---

# Agentic test-driven development

Write the agent or the skill last, from what failed without it. Read
[Add or change one agent or one skill](../../../guidelines/building.md#add-or-change-one-agent-or-one-skill)
first: it gives the method. This skill adds how to follow it with the user, and what the tool needs for
[an agent](#for-an-agent) or [a skill](#for-a-skill). Read the part that you need before you start. What makes
a good text is in another skill, [write-agents-and-skills](../write-agents-and-skills/SKILL.md).

## 1. Agree on the need

Ask, in one message, what is not already clear:

- what goes wrong today, or what is missing;
- which requests must lead to the agent or the skill, in the words of a user, and which close ones must not;
- what it must produce, and what it must never do;
- what only the user knows: their conventions, their tools, an example of good work.

If [another form](../write-agents-and-skills/SKILL.md#1-choose-the-form) suits the need better, say so.
Sum up the need in a few lines, and wait for the user to agree. These lines are the specification: write them in a file outside `inputs/`.

## 2. Write the scenarios

Use `populate-scenarios`, from this specification.

- **Test two things:** the piece is used at the right moment, and the work is better with it.
- **Never name a new piece in a request**, not even as `/<name>`: it does not exist in the first pass.
- **Judge the work in its own criteria**, whoever did it. Before a new piece exists, checking that it is used
  always fails, so only these criteria say whether it is needed.

## 3. First pass

1. Keep any draft or change out of `inputs/harness/` until this pass is done, even if the user has one ready.
2. Agree on the cost and run the scenarios, with steps 1 and 2 of
   [run-harness-workbench](../run-harness-workbench/SKILL.md). Note the name of the campaign.
3. Read the traces, and tell the user which failures justify the work. Without any, propose to stop. Never make
   a scenario harder only to get a failure.

## 4. Create or change it

Use `write-agents-and-skills` for the text. Take each instruction from the specification and from a failure, never
from the text of a scenario. Show the text to the user before you write it in `inputs/harness/`,
next to the other agents or skills.

## 5. Second pass

1. Run `./hwb check`, and fix the piece if it is not loaded.
2. Run the same scenarios with the same models and number of runs. This is a new expense, so ask again.
3. Run `./hwb compare` with the names of the two campaigns. For a new piece, `BETTER` can only mean that it was
   used: look at the grades of the work before you say that it improved.
4. If something still fails, find the cause in the trace, propose one change, and go back to 1. If a scenario
   was unclear and had to change, both passes must be run again.
5. When the user is satisfied, tell them what to copy to their own project: the file of the agent, or the
   whole folder of the skill.

## For an agent

- **Scenarios:** no setting checks that an agent is called. Write a `step` criterion for it: the judge sees
  the calls in the trace.
- **File:** `inputs/harness/.claude/agents/<name>.md`, or `.opencode/agents/` for OpenCode, unless the harness
  has its own layout.
- **Model:** to give a new agent another model than the default, add its line to `[models.agents]` in
  `inputs/config.toml` once its file exists. `check` refuses it before.
- **Cost:** after a new agent, the cost is unknown again, because the list of agents changed.

## For a skill

- **Scenarios:** choose the name now, and follow the [skill guidelines](../../../guidelines/skills.md) for
  `expected_skills` and `unexpected_skills`. `check` only warns that the skill does not exist yet.
- **File:** `inputs/harness/.claude/skills/<name>/SKILL.md`, which OpenCode reads too, unless the harness has
  its own layout.
