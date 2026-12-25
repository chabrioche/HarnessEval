---
name: write-agents-and-skills
description: Says what makes a good agent or a good skill, for Claude Code and OpenCode - which of the two to choose, the description, the instructions, what to leave out. Use it when the user wants to review, improve or shorten the text of an agent or a skill, hesitates between an agent, a skill, an instruction or a hook, asks for current best practices, or when you are about to write such a file. To create or change one in inputs/harness/ and check that it helps, start with agentic-test-driven-development, which calls this skill.
---

# Write agents and skills

This skill is about the text, not about how to test it. It works in any project.

Apply these rules as they are, without weighing them again or discussing them with the user. When two of them seem to
conflict, the first one wins. When the user or the project has its own rule, theirs wins.

## 1. Choose the form

Take the first line that is true:

1. The agent already does it well without help: **write nothing**, and say so.
2. It must happen, or never happen, every single time, and a machine can check it: **a hook, a permission or a test**.
3. Almost every request needs it: **an instruction** in `CLAUDE.md` or `AGENTS.md`.
4. The work has a long output that the caller does not need, runs in parallel with other work, or must have fewer
   rights: **an agent**.
5. Everything else: **a skill**.

Do not create one agent per job title. A planner, a developer and a tester who work on the same change must keep
telling each other the same things: write a skill instead. If the user asked for another form than the one you find,
say why in one sentence, then let them choose.

## 2. Write it

These rules apply to both:

1. **Get the content from the user and the project:** their corrections, conventions, past mistakes, an example of
   good work. Without this, you would write what the model already knows. Ask for what is missing.
2. **For each sentence, ask whether the agent would get it wrong without it.** If not, delete it.
3. **Give the goal, the limits and the reason of each rule.** Give the exact command or a script when the order matters,
   when the action cannot be undone, or when the result must be identical each time.
4. **Say what to do** rather than list what to avoid. Give one way to do it, and the condition for another one.
5. **Say how to check the work,** with a command if there is one, and say what to do when the check fails.
6. **Look for contradictions** with `CLAUDE.md`, `AGENTS.md` and the other agents and skills. Each rule has one home.
7. **Skip the flattery and the capitals.** "You are a world-class expert" gives no information. Write `NEVER` or
   `MUST` only for a rule that an agent has already broken, or for damage that cannot be undone.

Then read the part that you need:

- for an agent, [references/agents.md](references/agents.md);
- for a skill, [references/skills.md](references/skills.md).

## 3. Review it

Read the text again as an agent that has only this file. Tell the user what you removed and what you had to guess.
Without a test, say that its effect is not known.

This advice ages fast. When the user asks where a rule comes from, doubts it, or wants the latest practices, read
[the guidelines](https://github.com/chabrioche/harness-workbench/blob/main/guidelines/agents-and-skills.md): they give
the references, how solid each one is, where they disagree, and the date of the research.
