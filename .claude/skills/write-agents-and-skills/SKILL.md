---
name: write-agents-and-skills
description: Says what makes a good agent or a good skill, for Claude Code and OpenCode - which of the two to choose, the description, the instructions, what to leave out. Use it when the user wants to review, improve or shorten the text of an agent or a skill, hesitates between an agent, a skill, an instruction or a hook, asks for current best practices, or when you are about to write such a file. To create or change one in inputs/harness/ and check that it helps, start with agentic-test-driven-development, which calls this skill.
---

# Write agents and skills

This skill is about the text, not about how to test it. It works in any project.

## 1. Choose the form

| You need | Write |
| --- | --- |
| A fact or a rule that is useful for almost every request | An instruction in `CLAUDE.md` or `AGENTS.md` |
| Know-how or a procedure that only some requests need | A skill |
| Work whose long output the caller does not need, that can run in parallel, or that needs fewer rights | An agent |
| Something that must happen, or never happen, every time | A hook, a permission or a test, not text |

- **Between a skill and an agent, start with the skill.** An agent starts without the conversation, and each
  handover can lose something. Split by what each one needs to know, not by job title: a planner, a developer
  and a tester working on the same change must keep telling each other the same things.
- **If the agent must know it before it can decide anything, do not put it in a skill.** The agent may not open
  the skill.
- **Nothing is also an answer.** If the agent already does the work well, a new file only adds cost.

## 2. Write it

These rules apply to both:

1. **Get the content from the user and the project:** their corrections, conventions, past mistakes, an example of
   good work. Without this, you would write what the model already knows. Ask for what is missing.
2. **For each sentence, ask whether the agent would get it wrong without it.** If not, delete it.
3. **Give the goal, the limits and the reason.** Give exact steps or a script only where a small difference breaks
   something.
4. **Say what to do** rather than list what to avoid. Give one default, not a menu.
5. **Say how to check the work,** with a command if there is one, and what to do when the check fails.
6. **Look for contradictions** with `CLAUDE.md`, `AGENTS.md` and the other agents and skills. Each rule has one home.
7. **Skip the flattery and the capitals.** "You are a world-class expert" gives no information. Keep `NEVER` and
   `MUST` for the rare rule that needs them.

Then read the part that you need:

- for an agent, [references/agents.md](references/agents.md);
- for a skill, [references/skills.md](references/skills.md).

## 3. Review it

Read the text again as an agent that has only this file. Tell the user what you removed and what you had to guess.
Without a test, say that its effect is not known.

This advice ages fast. When the user asks where a rule comes from, doubts it, or wants the latest practices, read
[the guidelines](https://github.com/chabrioche/harness-workbench/blob/main/guidelines/agents-and-skills.md): they give
the references, how solid each one is, where they disagree, and the date of the research.
