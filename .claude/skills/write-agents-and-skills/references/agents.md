# What makes a good agent

An agent here is a subagent: another agent calls it, and it works in its own context.

## The description

The caller reads it to decide. Say when to call the agent, when not to, and what to give it. Keep it short: it is
loaded in every session, and the details belong in the body.

| Weak | Better |
| --- | --- |
| "Expert in code quality" | "Reviews finished changes against their task. Call it after the tests pass, with the task and the list of changed files. It does not fix anything." |

## The body

- **Input:** the agent does not see the conversation, the files already read or the skills already loaded. List what
  it must receive, and what to do when something is missing.
- **Questions:** in Claude Code, a subagent cannot ask the user. Have it return its question to the caller.
- **Output:** the caller sees only the final answer. Give its parts, their order and a length. Ask for evidence that
  the caller can check, such as `path:line` or the command and its result, and for what was not done.
- **Limits:** one mission, and when to stop.

## The settings

- **Tools:** only those that it needs. An agent that reviews has no reason to change files. If nothing is set, it
  gets nearly everything that the caller has.
- **Model:** if nothing is set, it uses the model of the caller. A cheaper one suits searches and long logs. Check the
  result before you trust it with a judgment.
- **Claude Code** needs `name` and `description`, and limits the tools with `tools`.
- **OpenCode** needs `mode: subagent`, because a new agent is a main agent by default, and limits the tools with
  `permissions`.

## When several agents work together

- Run them in parallel when their parts are independent. For steps that depend on each other, keep one agent.
- Have the caller check what comes back before it uses it: mistakes grow when they pass from agent to agent.
- To know whether an agent is worth it, give its work back to its caller, and compare quality and cost.
