# Guidelines

How to prepare a good evaluation, and what to do with its result.

The advice lives in the skills of this repository, so that each skill works alone. Your agent follows it, and you can
read it here too:

| You want to | Read |
| --- | --- |
| See a whole scenario being built, with the reason for each choice | [A complete example](../.claude/skills/populate-scenarios/references/example.md) |
| Prepare the project in which the agents work | [Workspace](../.claude/skills/populate-workspace/references/workspace.md) |
| Choose what to test, and write the request | [Scenarios](../.claude/skills/populate-scenarios/references/scenarios.md) |
| Tell the judge what good work is | [Rubrics](../.claude/skills/populate-scenarios/references/rubrics.md) |
| Test a skill | [Skills](../.claude/skills/populate-scenarios/references/skills.md) |
| Build a harness from a spec | [Building](../.claude/skills/run-harness-workbench/references/building.md) |
| Add or change one agent or one skill, and check that it helps | [Test-driven development](../.claude/skills/agentic-test-driven-development/SKILL.md) |
| Write a good agent or a good skill | [Agents and skills](agents-and-skills.md) |
| Understand a report, and improve your harness | [Reports](../.claude/skills/run-harness-workbench/references/reports.md) |

If you only have ten minutes, read the example.

## Sources

These guidelines apply advice from:

- Anthropic, [Demystifying evals for AI
  agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): clear tasks, a
  reference solution, balanced cases, reading the transcripts.
- Agent Skills, [Optimizing skill
  descriptions](https://agentskills.io/skill-creation/optimizing-descriptions) and [Evaluating skill
  output quality](https://agentskills.io/skill-creation/evaluating-skills).
- Hamel Husain, [Using LLM-as-a-Judge for evaluation](https://hamel.dev/blog/posts/llm-judge/): few
  grades, an expert who decides, and a measure of the agreement between the judge and this expert.
- Shankar and others, [Who Validates the Validators?](https://arxiv.org/abs/2404.12272) (2024):
  grading real work changes the criteria of the person who grades.
- Zheng and others, [Judging LLM-as-a-Judge](https://arxiv.org/abs/2306.05685) (2023): what a model
  is worth as a judge, and its biases.
