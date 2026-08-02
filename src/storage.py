"""JSON file storage helper for expenses.

Handles reading from and writing to expenses.json,
ensuring data persists across server restarts.
"""

import json
from pathlib import Path
from typing import Optional

from src.models import Expense

DATA_FILE = Path("expenses.json")


def _read_file() -> list[dict]:
    """Read all expenses from the JSON file.

    Returns an empty list if the file does not exist or is empty.
    """
    if not DATA_FILE.exists():
        return []
    try:
        content = DATA_FILE.read_text(encoding="utf-8")
        if not content.strip():
            return []
        return json.loads(content)
    except (json.JSONDecodeError, OSError):
        return []


def _write_file(data: list[dict]) -> None:
    """Write the full list of expenses to the JSON file."""
    DATA_FILE.write_text(
        json.dumps(data, indent=2, default=str),
        encoding="utf-8",
    )


def get_all_expenses() -> list[dict]:
    """Return every stored expense."""
    return _read_file()


def get_expenses_by_category(category: str) -> list[dict]:
    """Return expenses whose category matches (case-insensitive)."""
    expenses = _read_file()
    return [
        exp for exp in expenses
        if exp.get("category", "").lower() == category.lower()
    ]


def add_expense(expense: Expense) -> dict:
    """Persist a new expense and return it as a dict."""
    expenses = _read_file()
    expense_dict = expense.model_dump()
    expense_dict["date"] = str(expense_dict["date"])
    expenses.append(expense_dict)
    _write_file(expenses)
    return expense_dict


def delete_expense(expense_id: str) -> Optional[dict]:
    """Remove an expense by id.

    Returns the deleted expense dict, or None if not found.
    """
    expenses = _read_file()
    for i, exp in enumerate(expenses):
        if exp["id"] == expense_id:
            removed = expenses.pop(i)
            _write_file(expenses)
            return removed
    return None


def calculate_total(category: Optional[str] = None) -> float:
    """Sum expense amounts, optionally filtered by category."""
    expenses = _read_file()
    if category:
        expenses = [
            exp for exp in expenses
            if exp.get("category", "").lower() == category.lower()
        ]
    return round(sum(exp.get("amount", 0) for exp in expenses), 2)
