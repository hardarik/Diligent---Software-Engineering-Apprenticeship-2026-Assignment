"""Tests for the Smart Expense Tracker API.

Covers all required functionality:
- Add expense
- View expenses
- Filter by category
- Total expenses (overall and by category)
- Delete expense
- Validation failures
- Deleting a missing expense
"""

import json

from fastapi import status


# ── Add Expense ──────────────────────────────────────────────────────────


class TestAddExpense:
    """Tests for POST /expenses."""

    def test_add_expense_success(self, client, sample_expense):
        """Adding a valid expense returns 201 with the expense data."""
        response = client.post("/expenses", json=sample_expense)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert "id" in data
        assert data["title"] == sample_expense["title"]
        assert data["amount"] == sample_expense["amount"]
        assert data["category"] == sample_expense["category"]
        assert data["date"] == sample_expense["date"]

    def test_add_multiple_expenses(self, client, sample_expense):
        """Multiple expenses can be added and each gets a unique id."""
        resp1 = client.post("/expenses", json=sample_expense)
        resp2 = client.post("/expenses", json={
            "title": "Taxi",
            "amount": 25.00,
            "category": "Transport",
            "date": "2025-07-02",
        })

        assert resp1.status_code == status.HTTP_201_CREATED
        assert resp2.status_code == status.HTTP_201_CREATED
        assert resp1.json()["id"] != resp2.json()["id"]


# ── View All Expenses ────────────────────────────────────────────────────


class TestViewExpenses:
    """Tests for GET /expenses."""

    def test_view_empty(self, client):
        """Returns an empty list when no expenses exist."""
        response = client.get("/expenses")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_view_all(self, client, sample_expense):
        """Returns all added expenses."""
        client.post("/expenses", json=sample_expense)
        client.post("/expenses", json={
            "title": "Coffee",
            "amount": 4.50,
            "category": "Food",
            "date": "2025-07-03",
        })

        response = client.get("/expenses")
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 2


# ── Filter by Category ──────────────────────────────────────────────────


class TestFilterByCategory:
    """Tests for GET /expenses?category=..."""

    def test_filter_returns_matching(self, client):
        """Only expenses with the matching category are returned."""
        client.post("/expenses", json={
            "title": "Lunch",
            "amount": 12.50,
            "category": "Food",
            "date": "2025-07-01",
        })
        client.post("/expenses", json={
            "title": "Taxi",
            "amount": 25.00,
            "category": "Transport",
            "date": "2025-07-02",
        })

        response = client.get("/expenses", params={"category": "Food"})
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["category"] == "Food"

    def test_filter_no_match(self, client, sample_expense):
        """Returns an empty list when no expenses match the category."""
        client.post("/expenses", json=sample_expense)

        response = client.get("/expenses", params={"category": "Entertainment"})
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []


# ── Total Expenses ───────────────────────────────────────────────────────


class TestTotalExpenses:
    """Tests for GET /expenses/total."""

    def test_total_all(self, client):
        """Overall total sums every expense amount."""
        client.post("/expenses", json={
            "title": "Lunch",
            "amount": 12.50,
            "category": "Food",
            "date": "2025-07-01",
        })
        client.post("/expenses", json={
            "title": "Taxi",
            "amount": 25.00,
            "category": "Transport",
            "date": "2025-07-02",
        })

        response = client.get("/expenses/total")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"total": 37.50}

    def test_total_empty(self, client):
        """Total is zero when no expenses exist."""
        response = client.get("/expenses/total")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"total": 0}


# ── Total by Category ───────────────────────────────────────────────────


class TestTotalByCategory:
    """Tests for GET /expenses/total?category=..."""

    def test_total_by_category(self, client):
        """Total for a specific category only sums matching expenses."""
        client.post("/expenses", json={
            "title": "Lunch",
            "amount": 12.50,
            "category": "Food",
            "date": "2025-07-01",
        })
        client.post("/expenses", json={
            "title": "Dinner",
            "amount": 30.00,
            "category": "Food",
            "date": "2025-07-02",
        })
        client.post("/expenses", json={
            "title": "Taxi",
            "amount": 25.00,
            "category": "Transport",
            "date": "2025-07-03",
        })

        response = client.get("/expenses/total", params={"category": "Food"})
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"category": "Food", "total": 42.50}

    def test_total_by_nonexistent_category(self, client, sample_expense):
        """Total for a non-matching category returns zero."""
        client.post("/expenses", json=sample_expense)

        response = client.get("/expenses/total", params={"category": "Travel"})
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {"category": "Travel", "total": 0}


# ── Delete Expense ───────────────────────────────────────────────────────


class TestDeleteExpense:
    """Tests for DELETE /expenses/{id}."""

    def test_delete_success(self, client, sample_expense):
        """Deleting an existing expense removes it and returns it."""
        create_resp = client.post("/expenses", json=sample_expense)
        expense_id = create_resp.json()["id"]

        delete_resp = client.delete(f"/expenses/{expense_id}")
        assert delete_resp.status_code == status.HTTP_200_OK
        assert delete_resp.json()["id"] == expense_id

        # Verify it's gone
        list_resp = client.get("/expenses")
        assert len(list_resp.json()) == 0

    def test_delete_nonexistent(self, client):
        """Deleting a non-existent expense returns 404."""
        response = client.delete("/expenses/nonexistent-id")
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "not found" in response.json()["detail"].lower()


# ── Validation Failures ─────────────────────────────────────────────────


class TestValidation:
    """Tests for input validation on POST /expenses."""

    def test_missing_title(self, client):
        """Request without title returns 422."""
        response = client.post("/expenses", json={
            "amount": 10.00,
            "category": "Food",
            "date": "2025-07-01",
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_empty_title(self, client):
        """Empty string title returns 422."""
        response = client.post("/expenses", json={
            "title": "   ",
            "amount": 10.00,
            "category": "Food",
            "date": "2025-07-01",
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_negative_amount(self, client):
        """Negative amount returns 422."""
        response = client.post("/expenses", json={
            "title": "Lunch",
            "amount": -5.00,
            "category": "Food",
            "date": "2025-07-01",
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_zero_amount(self, client):
        """Zero amount returns 422."""
        response = client.post("/expenses", json={
            "title": "Lunch",
            "amount": 0,
            "category": "Food",
            "date": "2025-07-01",
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_missing_category(self, client):
        """Request without category returns 422."""
        response = client.post("/expenses", json={
            "title": "Lunch",
            "amount": 10.00,
            "date": "2025-07-01",
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_empty_category(self, client):
        """Empty string category returns 422."""
        response = client.post("/expenses", json={
            "title": "Lunch",
            "amount": 10.00,
            "category": "",
            "date": "2025-07-01",
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_invalid_date(self, client):
        """Invalid date format returns 422."""
        response = client.post("/expenses", json={
            "title": "Lunch",
            "amount": 10.00,
            "category": "Food",
            "date": "not-a-date",
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_missing_amount(self, client):
        """Request without amount returns 422."""
        response = client.post("/expenses", json={
            "title": "Lunch",
            "category": "Food",
            "date": "2025-07-01",
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_missing_date(self, client):
        """Request without date returns 422."""
        response = client.post("/expenses", json={
            "title": "Lunch",
            "amount": 10.00,
            "category": "Food",
        })
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# ── Data Persistence ─────────────────────────────────────────────────────


class TestPersistence:
    """Tests that data persists in the JSON file."""

    def test_data_written_to_file(self, client, sample_expense):
        """Adding an expense writes it to the JSON file."""
        from src import storage

        client.post("/expenses", json=sample_expense)

        raw = json.loads(storage.DATA_FILE.read_text(encoding="utf-8"))
        assert len(raw) == 1
        assert raw[0]["title"] == sample_expense["title"]
