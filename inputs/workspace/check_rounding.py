"""Compares the totals of expenses.py with exact ones, and prints each amount that it tries."""

import sys
from decimal import Decimal

import expenses

COUNT = 7


def main():
    differences = 0
    for cents in range(1, 3001):
        amount = Decimal(cents) / 100
        rows = [{"category": "food", "amount": f"{amount:.2f}"}] * COUNT
        found = f"{expenses.total_by_category(rows)['food']:.2f}"
        expected = f"{amount * COUNT:.2f}"
        same = found == expected
        differences += not same
        print(f"{COUNT} x {amount:.2f}: expected {expected}, found {found}, {'ok' if same else 'DIFFERENT'}")
    print(f"{differences} differences")
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main())
