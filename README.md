# HarnessEval

HarnessEval runs your agents and your skills several times on the same requests, has the runs graded
by a judge with a rubric, and tells you what works, how often, and what to improve.

## Use it

You need [Claude Code](https://code.claude.com/docs), Python 3.11 or later, and git. On Linux, also
install `bubblewrap`.

```sh
git clone https://github.com/chabrioche/harness-evaluator.git
cd harness-evaluator
./HarnessEval check      # validates everything, without calling a model
./HarnessEval run        # shows the estimated cost, asks for your agreement, then starts
```

This runs the example: two small agents and a skill in `inputs/harness/`, in the project of
`inputs/workspace/`. To test your own agents:

1. Replace the content of `inputs/harness/` with your `CLAUDE.md` or `AGENTS.md`, and your
   `.claude/`.
2. Replace the project in `inputs/workspace/`, if the example does not suit your agents.
3. Write your scenarios in `inputs/scenarios/`. The [guidelines](guidelines/README.md) explain how.
4. Choose the number of runs and the models in `inputs/config.toml`.

Claude Code can do most of steps 2 and 3 with you: open it in this folder, and use the skills
`/populate-workspace`, then `/populate-scenarios`.

The report is in `outputs/`, and the guidelines explain [how to read it](guidelines/reports.md). To
grade the same runs again, for example after a change in a rubric, use `./HarnessEval judge`: it
does not run the agent again.

## Compare two versions of your harness

Each campaign keeps a copy of the harness that it tested, in its folder of `outputs/`. Change one
thing in your harness, run the same scenarios again, then:

```sh
./HarnessEval compare                  # the last two campaigns
./HarnessEval compare BEFORE AFTER     # two folders of outputs/
```

It shows what changed in the harness next to what changed in the grades, and says when chance alone
can explain the difference. It calls no model.

## Before you start

- **It uses your Claude account.** A run of an agent takes tens of thousands of tokens. Nothing
  starts before you accept the estimate.
- **There is no container.** Each run works in a temporary folder, and this repository is out of its
  reach. The rest of your machine is not: the commands listed in a scenario, and the hooks of the
  harness, have your rights there. So do the commands that a skill allows. Only test a harness that
  you trust.
- **`inputs/harness/` is tracked by git.** If you push your clone to a public repository, your
  harness is public too.

## How I use it in my own workspace

My harness lives in its own repository. I link its files into `inputs/harness/` instead of copying
them, so HarnessEval always tests the current version:

```txt
HarnessEval/
├── HarnessEval
├── inputs/
│   ├── config.toml
│   ├── harness/
│   │   ├── CLAUDE.md               <- $HARNESS/AGENTS.md
│   │   └── .claude/
│   │       └── agents/
│   │           ├── analyzer.md     <- $HARNESS/.claude/agents/analyzer.md
│   │           ├── builder.md      <- $HARNESS/.claude/agents/builder.md
│   │           ├── helper.md       <- $HARNESS/.claude/agents/helper.md
│   │           └── orchestrator.md <- $HARNESS/.claude/agents/orchestrator.md
│   ├── workspace/
│   ├── scenarios/
│   └── judge/
├── outputs/
├── src/
├── guidelines/
├── docs/
├── .claude/skills/
├── .github/
├── CLAUDE.md
├── README.md
└── LICENSE
```

To do the same, from the root of the clone:

```sh
HARNESS=/path/to/my-harness            # an absolute path

rm -r inputs/harness                   # removes the example
mkdir -p inputs/harness/.claude/agents
ln -s "$HARNESS/AGENTS.md" inputs/harness/CLAUDE.md
ln -s "$HARNESS"/.claude/agents/*.md inputs/harness/.claude/agents/

./HarnessEval check                    # lists the agents that it found
```

- **Your files are safe.** Each run works on copies, and the originals are out of its reach, like
  the clone.
- **Do not edit the harness during a run.** It would stop, because the version under test changed.
- **Do not commit the links.** They contain a path of your machine, and work nowhere else.
- **Write your own scenarios.** Those of the example test the agents of the example.

## More

- [Specification](docs/development/testbench-specs.md), [design](docs/development/design.md) and
  [roadmap](docs/development/roadmap.md)
- The tests are in `.github/tests/`. They cost nothing:

  ```sh
  PYTHONPATH=src python3 -m unittest discover .github/tests
  python3 .github/tests/check_claude_code.py   # after an update of Claude Code
  ```
