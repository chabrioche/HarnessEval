import tempfile
import unittest
from pathlib import Path

from harness_workbench import ROOT, UserError, card
from test_compare import campaign


class CardTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, told, **versions):
        data = {**campaign(3, 4, **versions), "date": "2026-12-25 02:00"}
        return card.write_markdown(told, self.folder, data)

    def author(self, text):
        path = self.folder / "card.toml"
        path.write_text(text)
        return card.author(path)

    def test_shows_the_measures_with_their_number_of_runs(self):
        text = self.write({})
        self.assertIn("| asks | 3 of 4 | 30% to 95% | 0 | 1,000 |", text)

    def test_names_only_the_subagents_with_another_model(self):
        self.assertIn("- **Agent model:** sonnet\n- **Judge model:** sonnet\n", self.write({}))
        text = self.write({}, agent_models={"builder": "sonnet", "analyzer": "opus"}, judge_count=2)
        self.assertIn("- **Agent model:** sonnet (analyzer: opus)\n- **Judge model:** 2 × sonnet\n", text)

    def test_shows_the_same_work_without_the_harness(self):
        data = {**campaign(3, 4), "date": "2026-12-25 02:00", "needs_harness": ["plans"]}
        for name in ("plans", "later"):
            data["scenarios"][name] = data["scenarios"]["asks"]
        without = {**campaign(1, 4, tool_version="2.0"), "date": "2026-12-20 02:00"}
        text = card.write_markdown({}, self.folder, data, (self.folder, without, ["asks"]))
        self.assertIn("| Tokens per run | Without harness |\n| --- | --- | --- | --- | --- | --- |\n", text)
        self.assertIn("| 1,000 | 1 of 4, 1,000 tokens |\n", text)
        self.assertRegex(text, r"\| plans .* \| n/a \|\n")
        self.assertRegex(text, r"\| later .* \| not run \|\n")
        self.assertIn("on 2026-12-20 with Claude Code 2.0", text)
        self.assertNotIn("ithout harness", self.write({}))

    def test_never_fills_in_for_the_author(self):
        for told in ({}, {"owner": " "}):
            text = self.write(told)
            self.assertEqual(text.count(card.MISSING), 3)
            self.assertEqual(len(card.missing(told)), 4)
        self.assertEqual(card.author(self.folder / "none.toml"), {})

    def test_shows_what_the_author_says(self):
        text = self.write(self.author('name = "Mine"\nowner = "Me"\n'))
        self.assertIn("# Mine\n", text)
        self.assertIn("**Owner:** Me", text)

    def test_refuses_a_wrong_file(self):
        for text in ("name = 3", 'owner = ["Me"]', 'other = "x"', "name ="):
            with self.subTest(text), self.assertRaises(UserError):
                self.author(text)

    def test_the_file_of_the_repository_is_complete(self):
        self.assertEqual(card.missing(card.author(ROOT / "inputs/card.toml")), [])


if __name__ == "__main__":
    unittest.main()
