# How to write a good agent or a good skill

The rules to apply are in the skill [`write-agents-and-skills`](../.claude/skills/write-agents-and-skills/SKILL.md), which your
agent follows when it writes. This page gives the main ideas, and the references behind them.

## The main ideas

- **Choose the lightest form.** An instruction for what is always needed, a skill for know-how that is needed sometimes,
  an agent for work to do apart, a hook for what must never fail.
- **Bring what the model does not know:** your conventions, your traps, an example of good work. A skill that a model
  writes alone, from general knowledge, can be worse than none.
- **Keep it short.** Remove each sentence without which the agent would still be right.
- **Take care of the description.** It decides whether the agent or the skill is used at all.
- **Check that it helps, then check again later.** A text that helped can harm once the project has changed.

You can read the details for [agents](../.claude/skills/write-agents-and-skills/references/agents.md) and for
[skills](../.claude/skills/write-agents-and-skills/references/skills.md). To create one and test it, follow
[the test-driven method](../.claude/skills/agentic-test-driven-development/SKILL.md). To test a skill that you already have, read
[how to evaluate a skill](../.claude/skills/populate-scenarios/references/skills.md).

## References

Research done on 25 December 2026. Models and tools change fast: after a few months, search again before you quote a
number. The studies are mostly preprints, on a few models and one kind of task. The longest ones were read only in part.

### What was measured

| Finding | Source |
| --- | --- |
| Skills written with care raised the success rate from 33.9% to 50.5%. Skills that the model wrote without help did worse than no skill (-8 to -12 points). Very complete skills brought almost nothing (+0.7), against about +20 for short and medium ones. | [SkillsBench](https://arxiv.org/html/2602.12670v4), June 2026 |
| Skills help mostly by making the way of working stable, much less by adding facts. As the library grew from 5 to 100 skills, agents used the right one far less often, but succeeded about as often. | [Demystifying Agent Skills](https://arxiv.org/pdf/2608.14036), August 2026 |
| A skill that helped can become worse than none when its environment changes: more than 10 points lost in some cases. | [When Agent Skills Go Stale](https://arxiv.org/abs/2611.22525), November 2026, abstract only |
| `AGENTS.md` files written by a model did not raise the success rate, and cost 20% to 23% more. Those written by developers gained 2.4 points, which luck can explain. | [Evaluating AGENTS.md](https://arxiv.org/html/2602.11988v3), September 2026 |
| Context files made no measurable difference to correctness, in 288 runs on 17 tasks. | [Do Context Files Help Coding Agents?](https://arxiv.org/abs/2607.27250), July 2026, abstract only |
| Several agents did much better than one on a task that splits into parallel parts (up to +81%), and worse on a task made of successive steps (-39% to -70%). Without a check between them, errors grew the most. | [Towards a Science of Scaling Agent Systems](https://arxiv.org/pdf/2512.08296v1), December 2025 |
| Expert personas ("you are an expert") lowered accuracy, and helped with style and safety. Measured on general questions, not on agents. | [PRISM](https://arxiv.org/abs/2603.18507), March 2026, abstract and press |
| 26.1% of 31,132 public skills had at least one vulnerability. | [Agent Skills in the Wild](https://arxiv.org/html/2601.10338v1), January 2026 |

### What the documentation says

- Claude Code: [subagents](https://code.claude.com/docs/en/sub-agents) (what they receive, no question to the user,
  default tools and model) and [skills](https://code.claude.com/docs/en/skills) (500 lines at most, cut
  descriptions, what remains after a long session). The limit of 150 lines in our skill is our own choice.
- OpenCode: [agents](https://opencode.ai/docs/agents) (modes, permissions, model) and
  [skills](https://opencode.ai/docs/skills).
- Agent Skills, the shared format: [best practices](https://agentskills.io/skill-creation/best-practices).
- Anthropic: [skill authoring best
  practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), with the limit of
  1,024 characters and the third person.

### What experienced people advise

This comes from practice. The numbers behind it, if any, are not public.

- Anthropic, [When to fold subagents into your main agent
  loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop), October
  2026: one agent with skills is often better, faster and cheaper than several agents. Keep a subagent for a context that
  grows too much, parallel work, or tools and instructions that conflict.
- Anthropic, [How we use
  skills](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/), June 2026: do not state the
  obvious, collect the traps, leave freedom.
- Anthropic, [The new rules of context
  engineering](https://claude.com/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models), July 2026:
  recent models need fewer rules. More than 80% of the system prompt of Claude Code was removed without a measurable loss
  in their own tests.
- Addy Osmani, [Audit your agent files](https://addyosmani.com/blog/audit-your-agent-files/), August 2026: these files go
  stale. Try without them, and turn hard rules into tests, hooks or permissions.
- Jesse Vincent's [Superpowers](https://github.com/obra/superpowers), a popular set of skills: see an agent fail without
  the skill before you write it.

### Where they disagree

- **Skill or `AGENTS.md`?** [Vercel](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals) (January
  2026) got 100% with an index in `AGENTS.md`, and 53% with a skill, which was not opened in 56% of cases.
  [Developers](https://news.ycombinator.com/item?id=46809708) answered that there were few tests, and that a better
  description could close much of the gap. Here: put what is always needed in `AGENTS.md`, and the rest in a skill whose
  use is tested.
- **What goes in the description?** The documentation asks for what the skill does and when to use it. Superpowers wants
  only when, because agents followed the summary instead of the skill. Here: a few words on what, then when, and never
  the steps.
- **Firm or flexible?** The documentation of Anthropic suggests stronger words, such as `MUST`, when a rule is forgotten.
  Its more recent article removes such rules. Superpowers keeps firm bans for rules that agents break under pressure, and
  found that they work badly for the shape of an answer. Here: explain first, and be firm only after a failure.
- **One agent or several?** The measures go both ways, depending on whether the work splits into independent parts.
