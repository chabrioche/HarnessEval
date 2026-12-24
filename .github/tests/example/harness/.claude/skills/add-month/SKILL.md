---
name: add-month
description: Adds the expenses of a new month to the project, from a list that the user gives. Use it when the user wants to record or add expenses, not when they ask a question about expenses that are already there.
---

# Add a month

1. Write one file per month: `data/<month>.csv`, with the full name of the month in lowercase, such as
   `data/january.csv`. If the file already exists, stop and ask the user what to do with it.
2. Use the same columns as the other files: `date,category,amount`.
   - `date` is written `YYYY-MM-DD`. If the user gives no year, take the one of the other files.
   - `category` is one that the other files already use. If nothing fits, ask the user.
   - `amount` has two decimals, such as `12.50`.
3. Sort the lines by date.
4. Run `python3 expenses.py data/<month>.csv`, and give the total of the month to the user.

Do not change any other file.
