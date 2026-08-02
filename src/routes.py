"""FastAPI route handlers for the Expense Tracker API."""

from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from src.models import (
    CategoryTotalResponse,
    Expense,
    ExpenseCreate,
    TotalResponse,
)
from src.storage import (
    add_expense,
    calculate_total,
    delete_expense,
    get_all_expenses,
    get_expenses_by_category,
)

router = APIRouter(prefix="/expenses", tags=["Expenses"])


@router.post(
    "",
    response_model=Expense,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new expense",
)
def create_expense(payload: ExpenseCreate) -> dict:
    """Create and store a new expense.

    Accepts title, amount, category, and date. An id is auto-generated.
    """
    expense = Expense(**payload.model_dump())
    return add_expense(expense)


@router.get(
    "",
    response_model=list[Expense],
    summary="View all expenses or filter by category",
)
def list_expenses(
    category: Optional[str] = Query(None, description="Filter by category"),
) -> list[dict]:
    """Return all expenses, optionally filtered by category."""
    if category:
        return get_expenses_by_category(category)
    return get_all_expenses()


@router.get(
    "/total",
    response_model=TotalResponse | CategoryTotalResponse,
    summary="Calculate total expenses",
)
def total_expenses(
    category: Optional[str] = Query(None, description="Category to total"),
) -> dict:
    """Return the sum of all expense amounts.

    If a category query parameter is provided, returns the total
    for that category only.
    """
    total = calculate_total(category)
    if category:
        return {"category": category, "total": total}
    return {"total": total}


@router.delete(
    "/{expense_id}",
    response_model=Expense,
    summary="Delete an expense",
)
def remove_expense(expense_id: str) -> dict:
    """Delete an expense by its id.

    Returns 404 if the expense does not exist.
    """
    removed = delete_expense(expense_id)
    if removed is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with id '{expense_id}' not found",
        )
    return removed
