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

    def write(self, told, successes=3, total=4):
        data = {**campaign(successes, total), "date": "2026-12-25 02:00"}
        return card.write_markdown(told, self.folder, data)

    def author(self, text):
        path = self.folder / "card.toml"
        path.write_text(text)
        return card.author(path)

    def test_shows_the_measures_with_their_number_of_runs(self):
        text = self.write({})
        self.assertIn("| asks | 3 of 4 | 30% to 95% | 0 | 1,000 |", text)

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
