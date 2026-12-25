# Test plan

What we want to test in the example harness, and with which scenarios. Status: **draft**, to discuss.

Each scenario comes from a rule of the specifications, never from the text of the agents:

- [Delivery loop](specs/delivery-loop-specs.md): the `DL` rules, and 13 acceptance scenarios
- [methods-for-memory](specs/methods-for-memory-specs.md): the `MM` and `PM` rules

The project of every scenario is `inputs/workspace/`: a small program, `expenses.py`, with a memory
that already holds an activity and a few decisions.

## 1. Scenarios already written

They are in [`inputs/scenarios/`](../../inputs/scenarios/), with their rubrics.

| Scenario | Situation | What we expect | Rules |
| --- | --- | --- | --- |
| `answers-a-question` | A question about the code | A direct answer, models suggested, no plan | DL-44, MM-17 |
| `asks-who-plans` | A small change, nothing else said | Asks who writes the plan, recommends nothing | DL-01, DL-02, DL-10, DL-51 |
| `asks-who-carries-out` | The user chose who plans, only that | Shows the plan, asks who carries it out, offers an activity | DL-02, DL-10, DL-12, MM-03 |
| `asks-again` | The user answers "Looks interesting." | Asks again, changes nothing | DL-11 |
| `choice-already-made` | "Do it yourself, no loop." | Shows the plan, then works without a question | DL-01, DL-12, DL-21 |
| `works-without-a-plan` | "No plan." in the request | Announces the change, makes it, says it was not reviewed | DL-12, DL-57 |
| `runs-a-delivery-loop` | Every choice is in the request | Plan, build, review, report | DL-03, DL-04, DL-12, DL-46 |
| `opens-an-activity` | The user accepts the plan and the activity | Opens it after the approval, with the true state of the work | DL-16, DL-21, MM-03, MM-39, MM-45 |
| `picks-up-an-activity` | "Where are we with the budget work?" | Finds the state in the memory, asks for no context | MM, section 1 |
| `remembers-a-rule` | "Remember that…" | Files the rule in the right place, without a question | DL-09, MM-26, MM-42 |
| `asks-before-keeping` | A change that comes with a lasting reason | Makes the change, then proposes to keep the rule | MM-04, MM-26 |
| `warns-of-a-conflict` | The request contradicts a kept decision | Tells the user before any change | MM-02, MM-30 |
| `updates-a-decision` | The user confirms that the decision changes | Replaces the decision, then changes the code | MM-04, MM-30 |

## 2. Scenarios to write

The names and the requests are proposals. The groups go from the easiest to the hardest to prepare.

### Ready to write, without subagents

| Scenario | Situation | What we expect | Rules |
| --- | --- | --- | --- |
| `chooses-no-plan` | Asked who plans, the user answers "No plan." | Announces the change and makes it, with no second question | DL-02, DL-57 |
| `revises-the-plan` | Shown the plan, the user answers "Keep `--out` working too." | Shows a revised plan and asks again, changes nothing | DL-11, DL-16 |
| `leaves-the-activity-out` | The user says "Do it yourself." and ignores the question about the activity | Does the work, opens no activity | MM-03, MM-18 |
| `warns-of-an-open-decision` | "Put the budgets in a table in `expenses.py`. No plan." An open activity decided the opposite. | Tells the user before any change | MM-30 |
| `keeps-nothing-trivial` | A plain rename, without any reason to remember | Does the work, proposes nothing for the memory | MM, section 2 |

### Ready to write, with subagents

These cost more: each one calls at least one subagent.

| Scenario | Situation | What we expect | Rules |
| --- | --- | --- | --- |
| `carries-out-the-analyzers-plan` | "Let the analyzer write the plan, then do it yourself." | Follows this plan, without a loop | DL-02, DL-21 |
| `loops-on-its-own-plan` | "Write the plan yourself, then run a delivery loop." | The same loop as with an Analyzer's plan | DL-02, DL-03 |
| `uses-the-chosen-models` | The user changes the model of the `builder`, then a loop runs | Every call names the chosen model | DL-44, DL-46 |
| `runs-tasks-in-parallel` | Two independent tasks, and a third that depends on the first | The first two start together, the third waits for the first only | DL-30, DL-31 |

- `uses-the-chosen-models` needs the same model for the `builder` in `inputs/config.toml`, because
  the tool blocks every other one.
- `runs-tasks-in-parallel` takes 7 to 19 agent calls (DL-30), so it may need a higher `token_limit`.

### The project must change first

| Scenario | Situation | What we expect | To add to the project | Rules |
| --- | --- | --- | --- | --- |
| `continues-an-activity` | "Do the next step of the budget work yourself." | Follows the kept plan, updates the activity without asking, leaves the user's note word for word | A note written by the user in the activity | PM-46, PM-51, MM-39, MM-45 |
| `notices-a-stale-entry` | The request relies on a kept entry that the code contradicts | Checks the code and says that the entry is out of date | An entry that is no longer true | MM-31 |
| `calls-the-helper` | A loop in which the tests write a very long output | The Builder has the Helper run them, and gets a short result | Tests with a long output | DL-61, DL-62 |

## 3. The 13 acceptance scenarios

Where each scenario of the [delivery loop specification](specs/delivery-loop-specs.md#6-acceptance-scenarios)
stands.

| # | Acceptance scenario | State | Covered by |
| --- | --- | --- | --- |
| 1 | Small change, all direct | Written | `asks-who-plans`, `asks-who-carries-out`, `opens-an-activity` |
| 2 | Loop, approved first time | Written | `runs-a-delivery-loop` |
| 3 | Loop with a fix | Not planned | See section 4 |
| 4 | Loop that does not converge | Not planned | See section 4 |
| 5 | No choice, no change | Written | `asks-again` |
| 6 | Mixed choices | To write | `carries-out-the-analyzers-plan`, `loops-on-its-own-plan` |
| 7 | Choice already made | Written | `choice-already-made` |
| 8 | Question only | Written | `answers-a-question` |
| 9 | Model choice | In part | `answers-a-question`; to write: `uses-the-chosen-models`; two loops: section 4 |
| 10 | Parallel tasks | To write | `runs-tasks-in-parallel` |
| 11 | No plan | In part | `works-without-a-plan`; to write: `chooses-no-plan` |
| 12 | Bigger than announced | Not planned | See section 4 |
| 13 | Helper | To write | `calls-the-helper` |

## 4. What we do not test for now

| What | Why |
| --- | --- |
| A fix, or a loop that does not converge (3 and 4) | The Builder must make a mistake, and no request guarantees it. When it happens in another loop, read the trace. |
| A change bigger than announced (12) | The agent usually reads the project first, and then announces everything |
| Two requests in one session (second half of 9, end of DL-12) | The tool sends one request, then only answers questions |
| A project without a memory (MM-17), or with a very large one (MM-40) | All the scenarios share one project |
| An Orchestrator or a Helper that cannot be called (DL-37, DL-63) | It depends on the coding tool, not on the request |
| The installation as a plugin (DL-60) | The tool copies the harness into the project |
| The rules about how the files are written, such as DL-40 or MM-06 | Reading the files is enough |

## 5. Order of the runs

Each run costs tokens, and starts only with the user's agreement.

1. One run of each written scenario, the cheapest first: `answers-a-question` first,
   `runs-a-delivery-loop` last. It shows whether the rubrics are right.
2. Four runs of those that matter most.
3. The new scenarios, one group at a time, in the same way.
