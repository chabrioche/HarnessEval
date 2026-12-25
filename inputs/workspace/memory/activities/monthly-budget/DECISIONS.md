# Decisions — Monthly budget

<!-- Append-only; a replaced decision gets "(replaced YYYY-MM-DD)" at the end of its heading.
Each decision is 3 lines: "### YYYY-MM-DD — <decision>" / "Why: <reason>" /
"Rejected: <alternative> (<why not>)". -->

### 2026-12-15 — Keep the budgets in their own CSV file
Why: they change without a change of the code
Rejected: a table in expenses.py (each new budget would be a change of the code)

### 2026-12-15 — Mark a category on its own line of the summary
Why: the amount and the warning are read together
Rejected: a list of the categories at the end (on a phone, it is read apart from the amounts)
