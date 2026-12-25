# Use OpenCode

- It takes OpenCode 2 or later. `opencode models` lists the models that the user can use.
- Every model is written with its provider, such as `anthropic/claude-sonnet-5-6`. Set the ones of
  `[models]`, `[judge]` and `[diagnosis]`: `claude-sonnet-5-6` alone is refused.
- OpenCode reads `AGENTS.md`, and the skills of `.claude/skills/`, but not `.claude/agents/`. `check` shows
  the agents that it would not use. If the user wants the same agents and skills in both tools, propose the
  layout of the example: the files are in `agents/` and `skills/`, and `.claude/` and `.opencode/` only
  contain links to these two folders. The links must be relative, such as `../agents`.
- OpenCode calls an agent as a subagent only if its mode says so. Write it in `opencode.json`, or as
  `mode: subagent` in the header of the agent, which Claude Code ignores:

  ```json
  {"agents": {"builder": {"mode": "subagent"}}}
  ```
- To compare the two tools, run the same scenarios with each one. `./hwb compare` says that the tool and
  the models changed: the difference does not come from the harness.
