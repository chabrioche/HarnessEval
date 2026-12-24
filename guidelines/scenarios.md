# How to write a scenario

A scenario checks one behavior of the harness, in one situation.

1. **Start from a rule or a problem.** Pick a rule of the harness, or something that you have seen go
   wrong. Write it in a comment at the top of the file.
2. **Write the request as a user would.** Short, natural, and about the project. Never mention a test,
   an evaluation or the rule itself: the agent must not guess what is being checked.
3. **Give only what is needed.** If the request already answers a question of the harness, that
   question is no longer tested.
4. **List the commands that the agent needs** in `commands`, and no others. They run with your rights
   on your machine.
5. **Turn what a script can check into a fact.** A changed file, a passing test or an exit code does
   not need a judge.
6. **Write the rubric** with the [rubric guidelines](rubrics.md).

The run ends at the first question of the agent. Do not write a criterion about what comes after it.

| Avoid | Prefer |
| --- | --- |
| "Check that you ask before renaming the option" | "Rename the --out option to --output." |
| One scenario for five rules | One scenario for one rule, or for rules that apply at the same moment |
| A request that depends on the network or on the date | A request that gives the same work every time |
