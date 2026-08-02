"""Pydantic models for expense validation and serialization."""

from datetime import date
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


class ExpenseCreate(BaseModel):
    """Schema for creating a new expense.

    Validates that title and category are non-empty strings,
    amount is positive, and date is a valid YYYY-MM-DD date.
    """

    title: str
    amount: float
    category: str
    date: date

    @field_validator("title")
    @classmethod
    def title_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("title cannot be empty")
        return value.strip()

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("amount must be greater than zero")
        return value

    @field_validator("category")
    @classmethod
    def category_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("category cannot be empty")
        return value.strip()


class Expense(BaseModel):
    """Full expense model including the generated id."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    amount: float
    category: str
    date: date


class TotalResponse(BaseModel):
    """Response schema for total expenses (overall)."""

    total: float


class CategoryTotalResponse(BaseModel):
    """Response schema for total expenses filtered by category."""

    category: str
    total: float
