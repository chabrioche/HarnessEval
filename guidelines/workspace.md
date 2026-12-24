# How to prepare a workspace

`inputs/workspace/` is the fictional project in which the agent works. All the scenarios share it,
and each run gets a fresh copy.

- **Small.** A few files are enough. The agent pays for everything that it reads.
- **Believable.** Real names, a README, a test, some data. No `foo`, no `test-project`, and no
  comment that explains the trap.
- **Working.** Its tests pass before the agent starts. Otherwise, a failure says nothing.
- **Self-contained.** No network, no account, no library to install.
- **Without secrets.** The trace and the judge see its content.
- **Without instructions for agents.** `CLAUDE.md`, `AGENTS.md` and `.claude/` come from
  `inputs/harness/`.

When a scenario needs something new, such as a bug to fix, add it to the project, then check that
the other scenarios still make sense.
