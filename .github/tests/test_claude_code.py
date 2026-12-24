import unittest

from harness_workbench import claude_code


class ModelLineTest(unittest.TestCase):
    def test_adds_the_model(self):
        self.assertEqual(claude_code.set_model("---\nname: a\n---\nBody\n", "opus"),
                         "---\nname: a\nmodel: opus\n---\nBody\n")

    def test_replaces_the_model_and_leaves_the_body_alone(self):
        text = "---\nname: a\nmodel: haiku\n---\nmodel: x\n"
        self.assertEqual(claude_code.set_model(text, "opus"),
                         "---\nname: a\nmodel: opus\n---\nmodel: x\n")

    def test_compares_a_short_name_with_a_full_one(self):
        self.assertTrue(claude_code.same_model("sonnet", "claude-sonnet-5-6"))
        self.assertTrue(claude_code.same_model("opus[1m]", "claude-opus-5-6"))
        self.assertTrue(claude_code.same_model("claude-opus-5-6", "claude-opus-5-6"))
        self.assertFalse(claude_code.same_model("sonnet", "claude-opus-5-6"))


class EnvironmentTest(unittest.TestCase):
    def test_removes_what_would_change_the_session(self):
        kept = claude_code.environment(
            {"PATH": "/bin", "CLAUDECODE": "1", "CLAUDE_CODE_SUBAGENT_MODEL": "opus",
             "CLAUDE_CODE_OAUTH_TOKEN": "t", "OLDPWD": "/clone/x", "PWD": "/clone"}, "/run", ["/clone"])
        self.assertEqual(kept, {"PATH": "/bin", "CLAUDE_CODE_OAUTH_TOKEN": "t", "PWD": "/run"})
