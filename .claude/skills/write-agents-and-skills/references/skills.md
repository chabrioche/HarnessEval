# What makes a good skill

A skill is a folder. The agent always sees the name and the description. It reads `SKILL.md` when it chooses the
skill, and the other files only when it needs them.

## The description

It is the only thing that the agent reads before it chooses.

- Say what the skill does in a few words, then when to use it. Put the main case first: a long description can be cut.
- Use the words of a user, with the kinds of files, the errors and the synonyms that they would write.
- Name the close case that it is not for, if there is one.
- Do not sum up the steps: the agent may follow the summary and never open the skill.
- Write in the third person, and stay under 1,024 characters.

| Weak | Better |
| --- | --- |
| "A complete tool for database changes" | "Writes and checks a database migration. Use it when the user adds, renames or removes a table or a column, or when a migration fails. Not for queries." |

## The content

- **Start with the traps:** the facts of this project that surprise, such as "the table keeps deleted rows: filter on
  `deleted_at`". They are often the most useful part. Add one each time the agent makes a new mistake.
- **One coherent job.** Too narrow, and a request needs several skills. Too broad, and nobody knows when to use it.
- **Teach the method, not the answer** to one request.
- **Show the format** with a short template or one good example, rather than a description.
- **Give a script** for what must be exact, or for code that the agent writes again each time. Say whether to run it or
  to read it.

## The length

- Keep `SKILL.md` under 150 lines. Beyond, cut first, then move a part to another file. Long skills help less.
- Put the most important rules at the top. After a long session, Claude Code may keep only the start.
- Move what is only useful sometimes to another file. Link it from `SKILL.md`, and say when to read it: "if the
  migration fails, read `references/errors.md`".

## Over time

- **Few skills, clearly different.** Two that look alike compete. Merge them if the same request can need both. Otherwise,
  say in each one when to use the other.
- **Remove or repair what is out of date.** An old skill can be worse than none. Review it when the tool, the
  project or the model changes.
- **When only the user should start it,** such as a deployment, set `disable-model-invocation: true`.
- **Read a skill from someone else before you install it,** with its scripts. It acts with the rights of your agent.
