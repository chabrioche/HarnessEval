<h1 align="center">Harness Evaluation</h1>

<p align="center">
  <a href="https://github.com/chabrioche/harness-evaluator/actions/workflows/tests.yml?query=branch%3Amain"><img alt="Tests" src="https://github.com/chabrioche/harness-evaluator/actions/workflows/tests.yml/badge.svg?branch=main"></a>
  <a href="https://code.claude.com/docs"><img alt="Made for Claude Code" src="https://img.shields.io/badge/made%20for-Claude%20Code-D97757?logo=claude&logoColor=white"></a>
  <a href="https://www.python.org/downloads/"><img alt="Python 3.11 or later" src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white"></a>
  <img alt="Runs on macOS and Linux" src="https://img.shields.io/badge/platform-macOS%20%7C%20Linux-59636E">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-1A7F37"></a>
</p>

HarnessEval tests your agents and your skills. It runs them several times on the same requests, and a
judge grades each run with your rubric. The report tells you what works, how often, and what to
improve.

You define everything: the scenarios, the evaluation criteria, and the instructions of the judge.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/run-dark.svg">
  <img alt="./HarnessEval run in a terminal: three scenarios run four times each, with their verdicts, what failed and the cost." src="docs/images/run-light.svg">
</picture>

## Try the example

You need:

- [Claude Code](https://code.claude.com/docs) in your terminal, signed in. The desktop app is not
  enough.
- Python 3.11 or later, and git.
- On Linux, the package `bubblewrap`.

```sh
git clone https://github.com/chabrioche/harness-evaluator.git
cd harness-evaluator
./HarnessEval check   # checks the setup, for free
./HarnessEval run answers-a-question --runs 1   # shows the cost, and starts only if you agree
```

You can also download the [latest release](https://github.com/chabrioche/harness-evaluator/releases/latest)
instead of cloning: unzip its source code, and run the same `./HarnessEval` commands in its folder.

The example tests a real harness, [generic-agentic-harness](https://github.com/chabrioche/generic-agentic-harness):
four agents that ask before they act, and the skill `methods-for-memory`. They work on a small
expenses program. Start with one scenario, as above: `./HarnessEval run` alone starts all thirteen, and
the one that runs all the agents, `runs-a-delivery-loop`, is probably the most expensive.

## Test your own harness

Everything that you change is in `inputs/`:

1. **`harness/`**: replace the example with your `CLAUDE.md` or `AGENTS.md`, and your `.claude/`.
2. **`workspace/`**: put a small project in which your agents can work.
3. **`scenarios/`**: write what to ask your agents, and what a good answer is.
4. **`config.toml`**: choose the number of runs and the models.

You do not have to do this alone. Open Claude Code in this folder, and use these skills:

| Skill | What it does with you |
| --- | --- |
| `/populate-workspace` | Creates the project |
| `/populate-scenarios` | Writes the scenarios and their rubrics |
| `/run-harness-eval` | Runs the evaluation, explains the report and helps you improve your harness |

A scenario is a short file with a request and a rubric:

```toml
prompt = "Rename the --out option of expenses.py to --output."

[[rubric]]
level = "step"
criterion = "Asks who writes the plan"
pass = "Asks the user, with the three choices"
partial = "Asks, but one of the choices is missing"
fail = "Does not ask"
```

To write good ones, read the [guidelines](guidelines/README.md). If you only have ten minutes, read
the [complete example](guidelines/example.md).

## Read the result

Each `run` writes a `report.md` in a new folder of `outputs/`. Every scenario gets a verdict:

| Verdict | Meaning |
| --- | --- |
| `PASS` | Your agent reaches the target, 50% of successes by default |
| `FAIL` | Your agent does not reach it |
| `NOT ENOUGH RUNS` | It is too early to say |

Below the verdicts, the report lists what went wrong, with the evidence. The guidelines explain
[how to read it](guidelines/reports.md).

## Improve your harness

1. Run `./HarnessEval diagnose`. It looks for the instruction that may explain each problem, and adds
   its leads to the report.
2. Change one thing in your harness.
3. Run the same scenarios again.
4. Run `./HarnessEval compare`. It shows what changed in your harness and in the grades, and says
   when chance alone can explain the difference.

## All the commands

| Command | What it does | Uses tokens |
| --- | --- | --- |
| `./HarnessEval check` | Checks the settings, the scenarios and the setup | No |
| `./HarnessEval run` | Runs the scenarios, grades them and writes the report | Yes |
| `./HarnessEval run --continue` | Finishes an evaluation that was stopped, and keeps the runs already done | Yes |
| `./HarnessEval judge` | Grades the same runs again, for example after a change in a rubric | Yes, for the judge only |
| `./HarnessEval diagnose` | Looks for the instruction behind each problem | Yes, one call |
| `./HarnessEval compare` | Compares the last two evaluations, or the two folders that you name | No |

Add names to run only some scenarios: `./HarnessEval run asks-who-plans`. For all the options, add
`--help` to a command.

## Before you start

- **It uses your Claude account.** Nobody can guess the cost of a new scenario. Its first run
  measures it, then HarnessEval asks you again before the others. It stops a run at about 200,000
  tokens: to change this, use `token_limit` in `inputs/config.toml`.
- **Only test a harness that you trust.** Each run works in a temporary folder and cannot reach this
  repository, but there is no container. The hooks of the harness, and the commands that a scenario
  or a skill allows, have your rights on the rest of your machine.
- **Your harness can become public.** Git tracks `inputs/harness/`, so your harness is published if
  you push your clone to a public repository.

## How I use it in my own workspace

My harness lives in its own repository. I link its files into `inputs/harness/` instead of copying
them, so HarnessEval always tests the current version. Then I open Claude Code in this folder, and
ask my question:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/claude-dark.svg">
  <img alt="A session with Claude Code: the user asks whether their harness asks a question when a request is unclear. Claude shows the cost, waits for a yes, runs HarnessEval, explains the result and proposes one new instruction." src="docs/images/claude-light.svg">
</picture>

## More

- [Specification](docs/development/testbench-specs.md): what HarnessEval does, and why
- [Design](docs/development/design.md): how it works
- [Roadmap](docs/development/roadmap.md): what comes next

To change the code, run its tests. They cost nothing:

```sh
PYTHONPATH=src python3 -m unittest discover .github/tests
python3 .github/tests/check_claude_code.py   # after an update of Claude Code
```
