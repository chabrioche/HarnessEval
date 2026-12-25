import unittest

from harness_workbench import claude_code, facts


def call(number, skill, error=False):
    return [
        {"step": number, "agent": "main", "kind": "tool", "id": f"t{number}", "tool": "Skill",
         "input": {"skill": skill}},
        {"step": number + 1, "agent": "main", "kind": "result", "id": f"t{number}", "output": "",
         "error": error},
    ]


class SkillsUsedTest(unittest.TestCase):
    known = {"add-month": "add-month", "Add a month": "add-month"}

    def used(self, trace, prompt="Add March."):
        return [item["skill"] for item in facts.skills_used(trace, prompt, self.known, claude_code)]

    def test_counts_a_skill_once_under_the_name_of_its_folder(self):
        self.assertEqual(self.used(call(1, "Add a month") + call(3, "add-month")), ["add-month"])

    def test_ignores_a_call_that_failed(self):
        self.assertEqual(self.used(call(1, "add-month", error=True)), [])

    def test_keeps_a_skill_of_claude_code_itself(self):
        self.assertEqual(self.used(call(1, "simplify")), ["simplify"])

    def test_counts_a_skill_called_by_the_user(self):
        self.assertEqual(self.used([], "/add-month March"), ["add-month"])
        self.assertEqual(self.used([], "/tmp is full"), [])
