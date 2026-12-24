"""The commands, and the questions to the user."""

import argparse
import hashlib
import shutil
import sys
from datetime import datetime
from pathlib import Path

from . import (
    INPUTS, OUTPUTS, ROOT, UserError, __version__, claude_code, compare, config, cost, protect, report,
    runner, scenario, terminal,
)

# After this many unusable runs in a row, the setup needs the user.
UNUSABLE_LIMIT = 3


def main(arguments=None):
    options = _parser().parse_args(arguments)
    try:
        return options.action(options)
    except UserError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nStopped.", file=sys.stderr)
        return 130


def _parser():
    parser = argparse.ArgumentParser(prog="HarnessEval", description="Test the agents of a harness.")
    commands = parser.add_subparsers(required=True, metavar="command")

    check = commands.add_parser("check", help="validate the settings, the scenarios and the setup")
    check.set_defaults(action=_check)

    run = commands.add_parser("run", help="run the agent, grade the runs and write the report")
    run.add_argument("scenarios", nargs="*", help="names of scenarios (default: all)")
    run.add_argument("--runs", type=int, help="runs per scenario")
    run.add_argument("--target", type=int, help="success rate to prove, in %%")
    run.add_argument("--budget", type=int, help="limit, in tokens")
    run.add_argument("--model", help="model of the main agent, and of the subagents without their own")
    run.set_defaults(action=_run)

    judge = commands.add_parser("judge", help="grade recorded runs again, without running the agent")
    judge.add_argument("results", nargs="?", help="folder in outputs/ (default: the latest)")
    judge.set_defaults(action=_judge)

    comparison = commands.add_parser("compare", help="show what changed between two campaigns")
    comparison.add_argument("before", nargs="?", help="folder in outputs/ (default: the one before the latest)")
    comparison.add_argument("after", nargs="?", help="folder in outputs/ (default: the latest)")
    comparison.set_defaults(action=_compare)

    for command in (run, judge):
        command.add_argument("--judges", type=int, help="number of judges")
        command.add_argument("--yes", action="store_true", help="accept the estimated cost")
    return parser


class Setup:
    """What every command needs, checked before any model is called."""

    def __init__(self, names=(), **options):
        self.declared = claude_code.agents(INPUTS / "harness")
        self.settings = config.load(INPUTS, tuple(self.declared), **options)
        self.scenarios = scenario.load_all(INPUTS / "scenarios", names)
        self.skills = claude_code.skills(INPUTS / "harness")
        for item in self.scenarios:
            for skill in (*item.expected_skills, *item.unexpected_skills):
                if skill not in self.skills:
                    raise UserError(f"{item.name}.toml: `{skill}` is not a skill of inputs/harness/.")
        self.hidden = protect.hidden_paths(ROOT)
        self.wrap = protect.wrapper(self.hidden)
        protect.check(ROOT, self.hidden)
        self.claude_code = claude_code.version()
        with runner.project(INPUTS, self.settings.agent_models, self.hidden):
            pass

    def show_models(self):
        terminal.title("Models")
        print(f"  main agent: {self.settings.main_model}")
        for name, model in self.settings.agent_models.items():
            asked = self.declared[name]
            replaced = f" instead of {asked}" if asked and asked not in ("inherit", model) else ""
            print(f"  {name}: {model}{replaced}")
        judges = f"{self.settings.judge_count} × " if self.settings.judge_count > 1 else ""
        print(f"  judge: {judges}{self.settings.judge_model}")


def _check(options):
    setup = Setup()
    terminal.title("Scenarios")
    width = max(len(item.name) for item in setup.scenarios)
    for item in setup.scenarios:
        print(f"  {item.name:<{width}}  {len(item.rubric)} criteria, {terminal.plural(len(item.facts), 'fact')}")
    print()
    setup.show_models()
    if setup.skills:
        print()
        terminal.title("Skills")
    for name, skill in setup.skills.items():
        notes = []
        if skill["model"] not in (None, "inherit"):
            notes.append(f"its model {skill['model']} is ignored, it uses the one of the agent")
        if not skill["described"]:
            notes.append("it has no description, so the agent cannot choose it")
        print(f"  {name}" + (f": {'; '.join(notes)}" if notes else ""))
    ignored = [path.name for path in sorted((INPUTS / "harness").iterdir())
               if path.name not in (*claude_code.HARNESS_FILES, *claude_code.PERSONAL_FILES)]
    if ignored:
        print(f"\nNot copied from inputs/harness/: {', '.join(ignored)}")
    print(f"\n{terminal.paint('✓', terminal.GREEN)} Everything is ready. Next: ./HarnessEval run")
    return 0


def _run(options):
    setup = Setup(options.scenarios, runs=options.runs, target=options.target, budget=options.budget,
                  model=options.model, judges=options.judges)
    settings = setup.settings
    total = settings.runs * len(setup.scenarios)
    agent, judge, source = cost.per_run(OUTPUTS, settings)
    one = agent + judge * settings.judge_count

    low, _ = report.interval(settings.runs, settings.runs)
    terminal.title(f"{terminal.plural(len(setup.scenarios), 'scenario')} × "
                   f"{terminal.plural(settings.runs, 'run')} = {terminal.plural(total, 'run')}")
    print(f"  If they all succeed, {terminal.plural(settings.runs, 'run')} can prove a success rate of "
          f"at least {low:.0%}.")
    if low < settings.target / 100:
        print(terminal.paint(f"  This is not enough for the target of {settings.target}%: "
                             f"it takes {report.runs_needed(settings.target)} runs.", terminal.YELLOW))
    print()
    setup.show_models()
    print()
    terminal.title(f"Estimated cost: {total * one:,} tokens")
    print(f"  {agent:,} per run and {judge:,} per judge, cache reads excluded")
    print(f"  Based on {source}")
    print()
    if settings.budget and total * one > settings.budget:
        raise UserError(f"The estimate is above the budget of {settings.budget:,} tokens.")
    _agree(options.yes)

    folder = _new_folder()
    data = _data(setup, folder)
    before = protect.protected(ROOT)
    claude_code.copy_harness(INPUTS / "harness", folder / "harness")
    spent = unusable = 0
    try:
        with terminal.Progress([item.name for item in setup.scenarios]) as progress:
            for item in setup.scenarios:
                progress.scenario(item.name, settings.runs)
                done = []
                try:
                    for number in range(1, settings.runs + 1):
                        if settings.budget and spent + one > settings.budget:
                            raise _Stop("The next run would exceed the budget.")
                        run = _one_run(setup, item, number, folder, progress)
                        data["runs"].append(run)
                        done.append(run)
                        spent += run["tokens"] + run["judge_tokens"]
                        if changed := protect.changed(before, protect.protected(ROOT)):
                            run["status"], run["reason"] = "unusable", "A protected file changed."
                            raise _Stop(f"Protected files changed: {', '.join(changed)}")
                        progress.run_done(run)
                        unusable = unusable + 1 if run["status"] == "unusable" else 0
                        if unusable == UNUSABLE_LIMIT:
                            raise _Stop(f"{UNUSABLE_LIMIT} unusable runs in a row: {run['reason']}")
                finally:
                    if done:
                        progress.scenario_done(report.summarize(done, settings.target))
    except _Stop as stop:
        data["stopped"] = str(stop)
        print(f"\n{terminal.paint('Stopped:', terminal.YELLOW)} {terminal.clean(stop)}")
    except KeyboardInterrupt:
        data["stopped"] = "Interrupted by the user."
    return _finish(folder, data, settings.target)


class _Stop(Exception):
    """The campaign cannot go on, but its report is still written."""


def _one_run(setup, item, number, folder, progress):
    name = f"runs/{item.name}-{number:02}"
    progress.step("the agent works")
    run = runner.run_once(INPUTS, item, setup.settings, folder / name, setup.wrap, setup.hidden)
    if not run["status"]:
        progress.step("the judge grades")
        run.update(runner.grade(item, setup.settings, folder / name, setup.wrap, setup.hidden))
    return {"number": number, "folder": name, **run}


def _judge(options):
    if not (recorded := _recorded()):
        raise UserError("There is no recorded run to grade.")
    source = _campaign(options.results) if options.results else recorded[-1]
    old = report.read(source)
    setup = Setup(judges=options.judges)
    settings = setup.settings
    # The runs are graded with the rubric of today: this is how a rubric is improved.
    known = {item.name: item for item in setup.scenarios}
    if missing := sorted({run["scenario"] for run in old["runs"]} - set(known)):
        raise UserError(f"These scenarios no longer exist: {', '.join(missing)}.")
    changed = [name for name in {run["scenario"] for run in old["runs"]}
               if known[name].prompt != old["prompts"][name]]
    if changed:
        raise UserError(f"The request of these scenarios changed since the runs: {', '.join(changed)}.")

    usable = [run for run in old["runs"] if run["status"] != "unusable"]
    _, judge, origin = cost.per_run(OUTPUTS, settings)
    terminal.title(f"{terminal.plural(len(usable), 'recorded run')} from {source.name}, "
                   f"{terminal.plural(settings.judge_count, 'judge')}")
    print()
    terminal.title(f"Estimated cost: {len(usable) * judge * settings.judge_count:,} tokens")
    print(f"  Based on {origin}")
    print()
    _agree(options.yes)

    folder = _new_folder()
    for name in ("runs", "harness"):
        if (source / name).is_dir():
            shutil.copytree(source / name, folder / name)
    data = {**_data(setup, folder), "graded_again_from": source.name, "target": old["target"]}
    for name in ("main_model", "agent_models", "claude_code", "harness", "workspace"):
        data["versions"][name] = old["versions"][name]
    try:
        names = list(dict.fromkeys(run["scenario"] for run in old["runs"]))
        with terminal.Progress(names) as progress:
            for name in names:
                runs = [run for run in old["runs"] if run["scenario"] == name]
                progress.scenario(name, len(runs))
                done = []
                try:
                    for run in runs:
                        # The agent already ran: only the judge costs something here.
                        run = {**run, "tokens": 0, "cache_reads": 0, "judge_tokens": 0}
                        if run["status"] != "unusable":
                            progress.step("the judge grades")
                            run.update(runner.grade(known[name], settings, folder / run["folder"],
                                                    setup.wrap, setup.hidden))
                        data["runs"].append(run)
                        done.append(run)
                        progress.run_done(run)
                finally:
                    if done:
                        progress.scenario_done(report.summarize(done, data["target"]))
    except KeyboardInterrupt:
        data["stopped"] = "Interrupted by the user."
    return _finish(folder, data, data["target"])


def _compare(options):
    recorded = _recorded()
    if len(recorded) < 2:
        raise UserError("It takes two recorded campaigns to compare them.")
    before = _campaign(options.before) if options.before else recorded[-2]
    after = _campaign(options.after) if options.after else recorded[-1]
    if before == after:
        raise UserError(f"Choose two different campaigns: {before.name} is the latest.")
    text, worse = compare.write_markdown(before, report.read(before), after, report.read(after))
    print(text)
    return 1 if worse else 0


def _recorded():
    return sorted(path.parent for path in OUTPUTS.glob("*/results.json"))


def _campaign(name):
    folder = OUTPUTS / Path(name).name
    if folder not in _recorded():
        raise UserError(f"There is no campaign named {folder.name} in outputs/.")
    return folder


def _agree(yes):
    if yes:
        return
    if not sys.stdin.isatty():
        raise UserError("Nothing was started. Accept the estimated cost with --yes.")
    if input("Start? [y/N] ").strip().lower() not in ("y", "yes"):
        raise UserError("Nothing was started.")
    print()


def _new_folder():
    name = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    folder, number = OUTPUTS / name, 2
    while folder.exists():
        folder, number = OUTPUTS / f"{name}-{number}", number + 1
    folder.mkdir(parents=True)
    return folder


def _data(setup, folder):
    settings = setup.settings

    def fingerprint(path):
        files = protect.fingerprints([path])
        text = "".join(f"{Path(file).relative_to(ROOT)} {files[file]}\n" for file in sorted(files))
        return hashlib.sha256(text.encode()).hexdigest()

    return {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "target": settings.target,
        "versions": {
            "harness_eval": __version__,
            "claude_code": setup.claude_code,
            "main_model": settings.main_model,
            "agent_models": settings.agent_models,
            "judge_model": settings.judge_model,
            "judge_count": settings.judge_count,
            "judge": fingerprint(settings.judge_file),
            "harness": fingerprint(INPUTS / "harness"),
            "workspace": fingerprint(INPUTS / "workspace"),
            "scenarios": {s.name: fingerprint(INPUTS / f"scenarios/{s.name}.toml") for s in setup.scenarios},
        },
        "prompts": {item.name: item.prompt for item in setup.scenarios},
        "stopped": "",
        "scenarios": {},
        "runs": [],
    }


def _finish(folder, data, target):
    names = dict.fromkeys(run["scenario"] for run in data["runs"])
    data["scenarios"] = {
        name: report.summarize([run for run in data["runs"] if run["scenario"] == name], target)
        for name in names}
    report.write(folder, data)
    terminal.summary(data, folder.relative_to(ROOT) / "report.md")
    passed = data["scenarios"] and all(i["verdict"] == "PASS" for i in data["scenarios"].values())
    return 0 if passed and not data["stopped"] else 1
