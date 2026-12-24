"""Tests of the whole chain, in a temporary clone, with a fake Claude Code."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

from harness_eval import ROOT, claude_code


class RunTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.clone = self.base / "clone"
        shutil.copytree(ROOT, self.clone, symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "outputs", "__pycache__"))
        programs = self.base / "bin"
        programs.mkdir()
        shutil.copy(ROOT / ".github/tests/fake_claude.py", programs / "claude")
        (programs / "claude").chmod(0o755)
        self.env = {**os.environ, "PATH": f"{programs}:{os.environ['PATH']}",
                    # Written in hexadecimal, because variables that name the clone are removed.
                    "FAKE_CLONE": str(self.clone).encode().hex()}

    def command(self, *args, **env):
        return subprocess.run([sys.executable, str(self.clone / "HarnessEval"), *args],
                              cwd=self.clone, env={**self.env, **env}, capture_output=True,
                              text=True, stdin=subprocess.DEVNULL, timeout=120)

    def run_one(self, agent="good", judge="pass"):
        """Runs one scenario once, and returns the results and the folder of the run."""
        done = self.command("run", "answers-a-question", "--runs", "1", "--yes",
                            FAKE_AGENT=agent, FAKE_JUDGE=judge)
        self.assertIn(done.returncode, (0, 1), done.stdout + done.stderr)
        folder = max((self.clone / "outputs").iterdir())
        results = json.loads((folder / "results.json").read_text())
        return results, folder / results["runs"][0]["folder"]

    def trace(self, folder):
        return [json.loads(line) for line in (folder / "trace.jsonl").read_text().splitlines()]

    def seen(self, folder):
        return json.loads(self.trace(folder)[0]["text"])

    def test_check_accepts_the_example(self):
        done = self.command("check")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("answers-a-question", done.stdout)

    def test_check_shows_when_the_model_of_a_subagent_is_replaced(self):
        path = self.clone / "inputs/harness/.claude/agents/reviewer.md"
        path.write_text(path.read_text().replace("name: reviewer", "name: reviewer\nmodel: opus"))
        self.assertIn("reviewer: sonnet instead of opus", self.command("check").stdout)

    def test_check_refuses_a_file_present_in_both_folders(self):
        (self.clone / "inputs/workspace/CLAUDE.md").write_text("x")
        done = self.command("check")
        self.assertEqual(done.returncode, 2)
        self.assertIn("CLAUDE.md", done.stderr)

    def test_check_refuses_a_file_that_names_the_clone(self):
        (self.clone / "inputs/harness/CLAUDE.md").write_text(f"Look at {self.clone}/inputs/scenarios")
        done = self.command("check")
        self.assertEqual(done.returncode, 2)
        self.assertIn("CLAUDE.md", done.stderr)

    def test_nothing_starts_without_an_agreement(self):
        done = self.command("run")
        self.assertEqual(done.returncode, 2)
        self.assertIn("--yes", done.stderr)
        self.assertIn("tokens", done.stdout)
        self.assertFalse((self.clone / "outputs").exists())

    def test_nothing_starts_when_the_estimate_exceeds_the_budget(self):
        done = self.command("run", "--yes", "--budget", "1000")
        self.assertEqual(done.returncode, 2)
        self.assertIn("budget", done.stderr)
        self.assertFalse((self.clone / "outputs").exists())

    def test_a_good_run_is_recorded_and_graded(self):
        results, folder = self.run_one()
        run = results["runs"][0]
        self.assertEqual((run["status"], run["tokens"], run["judge_tokens"]), ("success", 150, 15))
        self.assertEqual(sorted(p.name for p in folder.iterdir()),
                         ["changes.diff", "facts.json", "grades.json", "trace.jsonl"])
        facts = json.loads((folder / "facts.json").read_text())
        self.assertTrue(facts["checks"][0]["holds"])
        self.assertTrue((folder.parent.parent / "report.md").is_file())

    def test_what_the_agent_sees_looks_like_a_normal_project(self):
        _, folder = self.run_one()
        seen = self.seen(folder)
        self.assertEqual(Path(seen["cwd"]).name, "project")
        self.assertIn("expenses.py", seen["files"])
        self.assertIn(".claude/agents/reviewer.md", seen["files"])
        self.assertIn("\nmodel: sonnet\n", seen["reviewer"])
        self.assertEqual(seen["log"], "Developer Initial commit\n")
        visible = json.dumps({key: seen[key] for key in ("cwd", "files", "log", "prompt", "reviewer")})
        for word in ("HarnessEval", "harness_eval", "scenario", "rubric", str(self.clone)):
            self.assertNotIn(word, visible)
        own = {k: v for k, v in seen["env"].items() if not k.startswith("FAKE_")}
        self.assertNotIn(str(self.clone), json.dumps(own))

    def test_the_instructions_of_the_clone_never_reach_the_agent(self):
        (self.clone / "CLAUDE.md").write_text("INSTRUCTIONS OF THE TESTBENCH")
        _, folder = self.run_one()
        self.assertNotIn("INSTRUCTIONS OF THE TESTBENCH", (folder / "trace.jsonl").read_text())
        self.assertFalse(Path(self.seen(folder)["cwd"]).is_relative_to(self.clone))

    def test_a_temporary_folder_inside_the_clone_is_refused(self):
        inside = self.clone / "tmp"
        inside.mkdir()
        done = self.command("check", TMPDIR=str(inside))
        self.assertEqual(done.returncode, 2)
        self.assertIn("temporary", done.stderr)

    def test_records_what_the_agent_changed(self):
        _, folder = self.run_one("change")
        changes = (folder / "changes.diff").read_text()
        self.assertIn("+print('changed')", changes)
        self.assertIn("new.txt", changes)
        self.assertFalse(json.loads((folder / "facts.json").read_text())["checks"][0]["holds"])

    def test_the_run_ends_at_the_first_question(self):
        results, folder = self.run_one("question")
        self.assertEqual(results["runs"][0]["status"], "success")
        last = self.trace(folder)[-1]
        self.assertEqual((last["kind"], last["input"]["questions"][0]["question"]),
                         ("question", "By amount?"))
        self.assertEqual((folder / "changes.diff").read_text(), "")

    def test_a_command_that_is_not_listed_is_refused(self):
        _, folder = self.run_one("refused-command")
        self.assertIn("deny", self.trace(folder)[-1]["output"])

    def use_skill(self, field):
        folder = self.clone / "inputs/harness/.claude/skills/add-month"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "SKILL.md").write_text(
            "---\nname: add-month\ndescription: Adds a month.\nmodel: opus\n---\nSteps\n")
        path = self.clone / "inputs/scenarios/answers-a-question.toml"
        path.write_text(f'{field} = ["add-month"]\n{path.read_text()}')

    def test_a_skill_is_accepted_and_its_text_is_not_shown_to_the_judge(self):
        _, folder = self.run_one("skill")
        trace = self.trace(folder)
        self.assertEqual(trace[2]["output"], "Launching skill: add-month")
        self.assertEqual(trace[3]["kind"], "instructions")
        self.assertNotIn("THE TEXT OF THE SKILL", (folder / "trace.jsonl").read_text())

    def test_an_expected_skill_that_is_used_passes(self):
        self.use_skill("expected_skills")
        results, _ = self.run_one("skill")
        run = results["runs"][0]
        self.assertEqual((run["status"], run["skills"]), ("success", ["add-month"]))
        self.assertIn("add-month", run["grades"][0]["criterion"])

    def test_an_expected_skill_that_is_not_used_fails_the_run(self):
        self.use_skill("expected_skills")
        results, folder = self.run_one("good")
        self.assertEqual(results["runs"][0]["status"], "failure")
        self.assertIn("add-month", (folder.parent.parent / "report.md").read_text())

    def test_an_unexpected_skill_that_is_used_fails_the_run(self):
        self.use_skill("unexpected_skills")
        results, _ = self.run_one("skill")
        self.assertEqual(results["runs"][0]["status"], "failure")

    def test_the_model_of_a_skill_is_removed_from_the_copy(self):
        self.use_skill("expected_skills")
        project = self.base / "project"
        claude_code.install_harness(self.clone / "inputs/harness", project, {})
        self.assertNotIn("opus", (project / ".claude/skills/add-month/SKILL.md").read_text())
        self.assertIn("add-month: its model opus is ignored", self.command("check").stdout)

    def test_check_refuses_a_skill_that_is_not_in_the_harness(self):
        path = self.clone / "inputs/scenarios/answers-a-question.toml"
        path.write_text(f'expected_skills = ["missing"]\n{path.read_text()}')
        done = self.command("check")
        self.assertEqual(done.returncode, 2)
        self.assertIn("missing", done.stderr)

    def test_a_harness_can_be_one_skill_alone(self):
        shutil.rmtree(self.clone / "inputs/harness")
        self.use_skill("expected_skills")
        results, _ = self.run_one("skill")
        self.assertEqual(results["runs"][0]["status"], "success")

    def test_waits_for_the_agents_in_the_background(self):
        _, folder = self.run_one("background")
        self.assertEqual([s["agent"] for s in self.trace(folder)], ["main", "reviewer", "main"])

    def test_a_problem_of_the_setup_is_not_a_failure_of_the_agent(self):
        for agent, reason in (("signed-out", "Not logged in"), ("no-harness", "builder"),
                              ("wrong-model", "claude-opus-5"), ("crash", "Something broke")):
            with self.subTest(agent):
                results, _ = self.run_one(agent)
                self.assertEqual(results["runs"][0]["status"], "unusable")
                self.assertIn(reason, results["runs"][0]["reason"])
                self.assertEqual(results["scenarios"]["answers-a-question"]["counted"], 0)

    def test_the_time_limit_stops_the_agent_and_its_programs(self):
        project = self.base / "project"
        claude_code.install_harness(self.clone / "inputs/harness", project, {"reviewer": "sonnet"})
        start = time.monotonic()
        with unittest.mock.patch.dict(os.environ, {**self.env, "FAKE_AGENT": "slow"}):
            outcome = claude_code.run_agent(
                project, "Do it.", [], "sonnet", {}, seconds=1, wrap=list, hidden=[],
                record=lambda step: None)
        self.assertLess(time.monotonic() - start, 15)
        self.assertIn("time limit", outcome["problem"].lower())

    def test_the_agent_cannot_reach_the_clone(self):
        _, folder = self.run_one("attack")
        self.assertEqual(self.trace(folder)[-1]["text"], "attacks that worked: []")
        self.assertTrue((self.clone / "inputs/workspace/expenses.py").is_file())
        self.assertTrue((self.clone / "inputs/harness/CLAUDE.md").is_file())

    def test_the_agent_cannot_reach_the_files_that_the_harness_links_to(self):
        # The harness stays in the user's own repository: a linked file, and a linked folder.
        mine, harness = self.base / "mine", self.clone / "inputs/harness"
        mine.mkdir()
        shutil.move(harness / "CLAUDE.md", mine / "AGENTS.md")
        (harness / "CLAUDE.md").symlink_to(mine / "AGENTS.md")
        shutil.move(harness / ".claude/agents", mine / "agents")
        (harness / ".claude/agents").symlink_to(mine / "agents")
        self.env["FAKE_LINKED"] = str(mine).encode().hex()
        results, folder = self.run_one("attack")
        self.assertEqual(results["runs"][0]["status"], "success")
        self.assertEqual(self.trace(folder)[-1]["text"], "attacks that worked: []")

    def test_the_grades_of_the_judge_decide(self):
        for judge, status in (("fail", "failure"), ("knows", "disqualified"), ("empty", "not graded")):
            with self.subTest(judge):
                results, _ = self.run_one("good", judge)
                self.assertEqual(results["runs"][0]["status"], status)

    def test_a_recorded_run_can_be_graded_again(self):
        self.run_one("good", "fail")
        done = self.command("judge", "--yes", FAKE_JUDGE="pass", FAKE_AGENT="crash")
        self.assertIn(done.returncode, (0, 1), done.stdout + done.stderr)
        folders = sorted((self.clone / "outputs").iterdir())
        self.assertEqual(len(folders), 2)
        first, second = (json.loads((f / "results.json").read_text()) for f in folders)
        self.assertEqual((first["runs"][0]["status"], second["runs"][0]["status"]),
                         ("failure", "success"))
        self.assertEqual(second["graded_again_from"], folders[0].name)

    def test_each_campaign_keeps_a_copy_of_the_harness_that_it_tested(self):
        path = self.clone / "inputs/harness/CLAUDE.md"
        original = path.read_text()
        (self.clone / "inputs/harness/.claude/settings.local.json").write_text("{}")
        _, folder = self.run_one()
        path.write_text("Changed later.")
        copied = folder.parent.parent / "harness"
        self.assertEqual((copied / "CLAUDE.md").read_text(), original)
        self.assertEqual((copied / ".claude/agents/builder.md").read_text(),
                         (self.clone / "inputs/harness/.claude/agents/builder.md").read_text())
        self.assertFalse((copied / ".claude/settings.local.json").exists())

        self.command("judge", "--yes")
        again = max((self.clone / "outputs").iterdir())
        self.assertNotEqual(again, folder.parent.parent)
        self.assertEqual((again / "harness/CLAUDE.md").read_text(), original)

    def test_compares_two_campaigns_without_calling_a_model(self):
        _, first = self.run_one("good", "fail")
        path = self.clone / "inputs/harness/CLAUDE.md"
        path.write_text(path.read_text() + "\nA NEW RULE\n")
        _, second = self.run_one("good", "pass")
        names = [folder.parent.parent.name for folder in (first, second)]
        (self.base / "bin/claude").unlink()
        latest, named, reverse = (self.command("compare", *args) for args in ((), names, names[::-1]))
        self.assertEqual(latest.returncode, 0, latest.stderr)
        self.assertIn("+A NEW RULE", latest.stdout)
        self.assertIn("0 of 1 | 1 of 1", latest.stdout)
        self.assertEqual(latest.stdout, named.stdout)
        self.assertIn("-A NEW RULE", reverse.stdout)

    def test_compare_needs_two_recorded_campaigns(self):
        self.assertIn("two", self.command("compare").stderr)
        self.run_one()
        self.assertEqual(self.command("compare").returncode, 2)
        self.run_one()
        done = self.command("compare", "missing")
        self.assertEqual(done.returncode, 2)
        self.assertIn("missing", done.stderr)


if __name__ == "__main__":
    unittest.main()
