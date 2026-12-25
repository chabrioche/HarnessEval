---
name: create-an-agent
description: Creates one new agent (a subagent) in inputs/harness/, scenarios first, as in test-driven development. Use it when the user wants to create, write or add an agent, a subagent or a role such as a reviewer or a planner, even if they already have a draft. For know-how rather than a role, use create-a-skill.
---

# Create an agent, test first

The agent is written last, from what failed without it. Read the
[building guidelines](../../../guidelines/building.md) first: they give the method, and this skill adds
what is particular to an agent.

## 1. Agree on the need

Ask, in one message, what is not already clear:

- which work the agent takes over, and what goes wrong today without it;
- when it must be called, and when it must not;
- what it returns, and to whom: the main agent or another agent;
- what it must never do.

Check that an agent is the right form, and say so if a skill or one instruction is enough. Sum up the need
in a few lines, and wait for the user to agree. These lines are the specification: write them in a file
outside `inputs/`.

## 2. Write the scenarios

Use `populate-scenarios`, from this specification, with these points:

- **Test two things:** the agent is called at the right moment, and the work is better with it. Include a
  request close to its subject where it must not be called.
- **Do not name the agent in a request.** It does not exist in the first pass, and a name would hide a bad
  description.
- **No setting checks that an agent is called.** Write a `step` criterion for it: the judge sees the calls
  in the trace. Before the agent exists this criterion always fails, so it says nothing about the need.
- **Judge the work in its own criteria**, whoever did it. They are the ones to compare.

## 3. First pass, without the agent

1. Keep any draft of the agent out of `inputs/harness/`, even if the user already has one: this pass shows
   what happens without it.
2. Agree on the cost and run the scenarios, with steps 1 and 2 of
   [run-harness-workbench](../run-harness-workbench/SKILL.md). Note the name of the campaign.
3. Read the traces, and tell the user which failures justify the agent, with the
   [table of the first pass](../../../guidelines/building.md#add-one-agent-or-one-skill). Leave out the
   criterion on the call of the agent.
4. If the work is already good everywhere, say it and propose to stop. Never make a scenario harder
   only to get a failure. If the user knows a real case that goes wrong, write this one.

## 4. Create the agent

Show the text to the user before you add it. Put it with the other agents of the harness, or in
`inputs/harness/.claude/agents/<name>.md` (`.opencode/agents/` for OpenCode).

- **The description decides when it is called.** Say when to call it, when not to, and what to give it.
- **It starts without the conversation.** It only knows what the caller writes, so say what it needs, and what
  to return when something is missing. Do not count on it to ask the user.
- **Say what it returns**, in which form and length: the caller sees nothing else of its work.
- **Give it only the tools that it needs.** An agent that reviews does not need to change files.
- **Take each instruction from the specification and from a failure**, never from the text of a scenario.

If the user wants another model than the default for it, add its line to `[models.agents]` in
`inputs/config.toml` now. Before the agent exists, `check` refuses this line.

## 5. Second pass, with the agent

1. Run `./hwb check`, and fix the agent if it is not loaded.
2. Run the same scenarios, unchanged, with the same models and number of runs. This is a new expense, so
   ask again. The cost is unknown again, because the list of agents changed: the first run of each
   scenario measures it.
3. Run `./hwb compare` with the names of the two campaigns. Say what is better, what is worse and what is
   not proved. `BETTER` can only mean that the agent was called: look at the grades of the work, criterion by
   criterion, before you say that it improved.
4. If something still fails, find the cause in the trace, propose one change, and go back to 1. Change a
   scenario only when it is unclear, never to make it pass: then both passes must be run again.
5. When the user is satisfied, tell them to copy the file of the agent to their own project, and any line
   changed for it in another file.
