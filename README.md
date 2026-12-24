<h1 align="center">Harness Evaluation</h1>

<p align="center">
  <a href="https://github.com/chabrioche/harness-evaluator/actions/workflows/tests.yml?query=branch%3Amain"><img alt="Tests" src="https://github.com/chabrioche/harness-evaluator/actions/workflows/tests.yml/badge.svg?branch=main"></a>
  <a href="https://code.claude.com/docs"><img alt="Made for Claude Code" src="https://img.shields.io/badge/made%20for-Claude%20Code-D97757?logo=claude&logoColor=white"></a>
  <a href="https://www.python.org/downloads/"><img alt="Python 3.11 or later" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white"></a>
  <img alt="Runs on macOS and Linux" src="https://img.shields.io/badge/platform-macOS%20%7C%20Linux-59636E">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-1A7F37"></a>
</p>

HarnessEval runs your agents and assesses their skills multiple times on the same requests, has the runs 
graded by a judge with a rubric, and tells you what works, how often, and what to improve.

Everything is configurable; you define your scenarios, your evaluation criteria, and the description 
of your judge.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/run-dark.svg">
  <img alt="./HarnessEval run in a terminal: three scenarios run four times each, with their verdicts, what failed and the cost." src="docs/images/run-light.svg">
</picture>

## Use it

You need [Claude Code](https://code.claude.com/docs), Python 3.11 or later, and git. On Linux, also
install `bubblewrap`.

```sh
git clone https://github.com/chabrioche/HarnessEval.git
cd HarnessEval
./HarnessEval check # validates everything, without calling a model
./HarnessEval run   # shows what is known of the cost, asks for your agreement, then starts
```

If you prefer not to clone the repository, download the source code of the
[latest release](https://github.com/chabrioche/harness-evaluator/releases/latest), unzip it, and run
the same `./HarnessEval` commands in its folder.

This runs the example: two small agents and a skill in `inputs/harness/`, in the project of
`inputs/workspace/`. To test your own agents:

1. Replace the content of `inputs/harness/` with your `CLAUDE.md` or `AGENTS.md`, and your
   `.claude/`.
2. Replace the project in `inputs/workspace/`, if the example does not suit your agents.
3. Write your scenarios in `inputs/scenarios/`. The [guidelines](guidelines/README.md) explain how.
4. Choose the number of runs and the models in `inputs/config.toml`.

Claude Code can do most of steps 2 and 3 with you: open it in this folder, and use the skills
`/populate-workspace`, then `/populate-scenarios`. It can also run everything for you and explain the
report, with `/run-harness-eval`. It shows you the cost and waits for your agreement.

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

- **It uses your Claude account.** Nobody can guess the cost of a new scenario, so its first run
  measures it, and you are asked again before the others. A run is stopped at about 200,000 tokens:
  change `token_limit` in `inputs/config.toml` if this is too much.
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

Then I open Claude Code in this folder, and ask my question:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/claude-dark.svg">
  <img alt="A session with Claude Code: the user asks whether their harness asks a question when a request is unclear. Claude shows the cost, waits for a yes, runs HarnessEval, explains the result and proposes one new instruction." src="docs/images/claude-light.svg">
</picture>

## More

- [Specification](docs/development/testbench-specs.md), [design](docs/development/design.md) and
  [roadmap](docs/development/roadmap.md)
- The tests are in `.github/tests/`. They cost nothing:

  ```sh
  PYTHONPATH=src python3 -m unittest discover .github/tests
  python3 .github/tests/check_claude_code.py   # after an update of Claude Code
  ```
