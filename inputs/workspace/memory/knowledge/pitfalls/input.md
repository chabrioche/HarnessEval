# input

<!-- One entry per choice, fact or explanation: a "### <title>" heading and at most 7 lines:
"<what it is>" (1 to 3 lines) / "Why: <reason, or how it was established>" /
"Files: <paths>" (required; "./" for the whole working folder) /
"Since: YYYY-MM-DD" (written or last confirmed). "Rejected: <alternative> (<why not>)" is required
in decisions/; elsewhere, add it only when there was a real alternative.
Say what the code does not show; never paste code.
A blank line between entries, none inside (not even after the ### heading). ≤ 100 lines; past
that, split the topic, or propose merging or dropping entries. -->

### A file with semicolons stops on KeyError: 'category'
Spreadsheets set to French save CSV files with semicolons: each line is then read as one column.
Why: found on the file of October, where the error message does not tell the cause
Files: expenses.py, data/
Since: 2026-11-26
