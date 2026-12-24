import re
import unittest

from harness_eval import ROOT

SKILLS = ROOT / ".claude/skills"


class SkillsTest(unittest.TestCase):
    def test_both_skills_are_there(self):
        self.assertEqual(sorted(path.name for path in SKILLS.iterdir()),
                         ["populate-scenarios", "populate-workspace"])

    def test_the_header_names_the_folder_and_says_when_to_use_the_skill(self):
        for path in SKILLS.glob("*/SKILL.md"):
            header = path.read_text().split("---")[1]
            self.assertIn(f"\nname: {path.parent.name}\n", header)
            self.assertRegex(header, r"\ndescription: .*Use it when")

    def test_the_links_lead_to_a_file(self):
        for path in SKILLS.glob("*/SKILL.md"):
            links = re.findall(r"\]\(([^)#]+)", path.read_text())
            self.assertTrue(links)
            for link in links:
                self.assertTrue((path.parent / link).exists(), f"{path}: {link}")
