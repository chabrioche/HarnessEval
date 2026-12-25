# Rounding check

<!-- ≤ 100 lines; past that, merge findings and drop superseded ones. -->

## Where we are

<!-- ≤ 5 lines: current step · blocker (or none) · next action. Filled when the activity
starts, then rewritten whole on every plan update. -->

Done on 2026-12-04. No difference found, so the totals were left as they were.

## Brief

<!-- 2–4 lines: goal of the activity and what is out of scope. -->

Find out whether the total of a month can be wrong by a cent.
Out of scope: the amounts of the bank itself.

## Definition of done

<!-- 1 to 5 results the user can check once all the steps are done: "- [ ] <result>". -->

- [x] A command compares the totals with exact ones, for many amounts

## Context

<!-- What is given and the code does not show: constraints, deadlines, people, dependencies.
One bullet each. -->

- The question came from the accountant, who found one cent too many in the old spreadsheet

## Findings

<!-- One bullet per thing discovered during the work that the code does not show, with the file it
concerns: "- <finding> (src/path.ts)". Stale ones are replaced, not kept. -->

- The cent came from the spreadsheet, which rounded each line (check_rounding.py)

## Docs

<!-- One line per document the user provided, in docs/ or as a link:
"- [name](docs/file) — what it is, when to read it". -->
