"""Shared pytest fixtures for the expense tracker test suite."""

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src import storage


@pytest.fixture(autouse=True)
def clean_data_file():
    """Ensure each test starts with a clean expenses.json file.

    Sets the storage DATA_FILE to a temporary test file, removes it
    before each test, and cleans up after.
    """
    test_file = Path("test_expenses.json")
    storage.DATA_FILE = test_file

    # Remove leftover file before the test
    if test_file.exists():
        test_file.unlink()

    yield

    # Clean up after the test
    if test_file.exists():
        test_file.unlink()


@pytest.fixture
def client():
    """Provide a FastAPI TestClient for making HTTP requests."""
    return TestClient(app)


@pytest.fixture
def sample_expense() -> dict:
    """Return a valid expense payload for reuse across tests."""
    return {
        "title": "Lunch",
        "amount": 12.50,
        "category": "Food",
        "date": "2025-07-01",
    }
