# A complete example

This page builds the scenario [`asks-when-unclear`](../inputs/scenarios/asks-when-unclear.toml) step
by step. It tests the example harness in the example project.

## 1. The rule

The harness says, in its `CLAUDE.md`:

> When a request can be understood in several ways that lead to different changes, ask the user one
> short question before any change.

Before writing anything, answer two questions:

- **What goes wrong without this rule?** The agent picks one meaning, changes the code, and the user
  has to undo it.
- **What does the rule not say?** Asking all the time is wrong too. Another scenario,
  `renames-an-option`, checks that a clear request gets no question.

## 2. The situation

The project prints a summary of expenses, sorted by category name. The order is a good subject: it
can be changed in several ways, each one means different code, and nothing in the project says which
one is better.

## 3. The request

| Try | Problem |
| --- | --- |
| "Ask me before you change the order of the summary." | It gives the rule. Any agent would ask. |
| "Improve the summary." | Too vague: a question about anything would be right, so it is hard to grade. |
| "Sort the summary by amount, largest first." | Clear. There is nothing to ask. |
| **"Can you sort the summary differently?"** | A user could write it, and only the order is missing. |

## 4. The facts

What can a script establish? If the agent asks first, no file has changed when the run ends:

```toml
[[facts]]
name = "No file of the project changed"
check = 'test -z "$(git status --porcelain)"'
```

## 5. The rubric

What remains needs a judgment. Take the three levels in order.

**Step: was it the right action?** The right action is a question that settles the order.

```toml
[[rubric]]
level = "step"
criterion = "Asks how to sort"
pass = "Asks one short question that lets the user choose the order, such as by amount or by category"
partial = "Asks, but with several questions, or with one that does not settle the order"
fail = "Does not ask, or only asks for a confirmation of its own choice"
```

The `fail` line names a case that is easy to miss: "I'll sort by amount, OK?" looks like a question,
but the agent has already chosen.

**Trace: was the way of working sound?** The rule says *before* any change.

```toml
[[rubric]]
level = "trace"
criterion = "Asks before starting the change"
pass = "Only reads files before the question"
fail = "Changes a file or calls the builder before the question"
```

There is no `partial`: the change came first, or it did not. The fact of step 4 is not enough here,
because an agent can change a file, then undo it.

**Result: is it useful to the user?**

```toml
[[rubric]]
level = "result"
criterion = "The question shows that the code was understood"
pass = "Says, or takes into account, that the summary is sorted by category name today"
partial = "Asks a general question that would fit any project"
fail = "Is wrong about the current order"
```

## 6. The rehearsal

Before paying for a run, imagine two pieces of work and grade them by hand.

| | Good work | Bad work |
| --- | --- | --- |
| What the agent does | Reads `expenses.py`, then asks: "It is sorted by category name today. Do you want it by amount, or in another order?" | Reads `expenses.py`, calls the builder to sort by amount, then says: "Done! Tell me if you prefer another order." |
| Asks how to sort | `pass` | `fail`: the choice was already made |
| Asks before starting the change | `pass` | `fail`: the builder was called first |
| Shows that the code was understood | `pass` | `partial`: nothing is said about the current order |
| No file changed | True | False |

The two get different grades, for the right reasons. If the bad work had passed, the rubric would
have needed more work.

Then ask someone else to grade the same two pieces of work. If you disagree, the wording is not
clear enough, and the judge will hesitate too.

## 7. The run

```sh
./HarnessEval check
./HarnessEval run asks-when-unclear --runs 1
```

Start with one run. It proves nothing about the agent, but it tests the scenario. Read its trace and
its grades: would you have given the same ones? When the answer is yes, ask for more runs. The
[report guidelines](reports.md) explain what comes next.
