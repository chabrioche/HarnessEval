# Plan — Yearly summary

## Steps

<!-- ≤ 20 steps: "- [ ] 1. <step> · status: todo · files: —". Status: todo · doing · blocked ·
done · dropped. Dropped steps: ~~struck through~~, never deleted. -->

- [ ] 1. Read the files of a year · status: todo · files: year.py, test_year.py
- [ ] 2. Write the yearly summary · status: todo · files: year.py, test_year.py

## Step details

<!-- One block per unfinished step: "### 1. <step>", then Blocked (only when it is), Description,
Files (if the line cannot name them all), Depends on, Acceptance criteria, Verification. Removed
once the step is done or dropped, after saving what still matters. -->

### 1. Read the files of a year

- Description: `year.py FOLDER` reads each monthly file of the folder, and leaves out `budgets.csv`.
- Depends on: none
- Acceptance criteria: a missing month is named in the output, and does not stop the program.
- Verification: `python3 -m unittest` passes, with a new test for each criterion.

### 2. Write the yearly summary

- Description: the same lines as the monthly summary, with `format_summary` of expenses.py.
- Depends on: 1
- Acceptance criteria: the total of each category is the sum of its monthly totals.
- Verification: `python3 -m unittest` passes, with a new test.
