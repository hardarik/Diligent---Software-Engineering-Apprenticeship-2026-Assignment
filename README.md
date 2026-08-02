# Smart Expense Tracker API

A REST API for managing personal expenses, built with **Python 3.12** and **FastAPI**. Data is persisted in a local JSON file — no database required.

## Features

- **Add an expense** — `POST /expenses`
- **View all expenses** — `GET /expenses`
- **Filter by category** — `GET /expenses?category=Food`
- **Calculate total expenses** — `GET /expenses/total`
- **Calculate total by category** — `GET /expenses/total?category=Food`
- **Delete an expense** — `DELETE /expenses/{id}`
- **OpenAPI / Swagger docs** — available at `/docs` (bonus feature)

## Folder Structure

```
smart-expense-tracker/
├── README.md
├── AI_NOTES.md
├── requirements.txt
├── expenses.json          # auto-created at runtime
├── src/
│   ├── __init__.py
│   ├── main.py            # FastAPI app entry point
│   ├── models.py          # Pydantic models & validation
│   ├── routes.py          # API route handlers
│   └── storage.py         # JSON file read/write helpers
└── tests/
    ├── __init__.py
    ├── conftest.py         # pytest fixtures
    └── test_expenses.py    # test suite
```

## Installation

```bash
pip install -r requirements.txt
```

## How to Run

```bash
uvicorn src.main:app --reload
```

The server starts at **http://127.0.0.1:8000**.

Interactive API docs are available at **http://127.0.0.1:8000/docs**.

## How to Run Tests

```bash
pytest
```

## API Endpoints

| Method   | Endpoint             | Description                          |
|----------|----------------------|--------------------------------------|
| `GET`    | `/`                  | Health check                         |
| `POST`   | `/expenses`          | Add a new expense                    |
| `GET`    | `/expenses`          | View all expenses                    |
| `GET`    | `/expenses?category=` | Filter expenses by category         |
| `GET`    | `/expenses/total`    | Get total of all expenses            |
| `GET`    | `/expenses/total?category=` | Get total for a specific category |
| `DELETE` | `/expenses/{id}`     | Delete an expense by id              |

## Example Requests & Responses

### Add an Expense

**Request:**

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"title": "Lunch", "amount": 12.50, "category": "Food", "date": "2025-07-01"}'
```

**Response** (`201 Created`):

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Lunch",
  "amount": 12.5,
  "category": "Food",
  "date": "2025-07-01"
}
```

### View All Expenses

**Request:**

```bash
curl http://127.0.0.1:8000/expenses
```

**Response** (`200 OK`):

```json
[
  {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "title": "Lunch",
    "amount": 12.5,
    "category": "Food",
    "date": "2025-07-01"
  }
]
```

### Filter by Category

**Request:**

```bash
curl "http://127.0.0.1:8000/expenses?category=Food"
```

**Response** (`200 OK`):

```json
[
  {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "title": "Lunch",
    "amount": 12.5,
    "category": "Food",
    "date": "2025-07-01"
  }
]
```

### Get Total Expenses

**Request:**

```bash
curl http://127.0.0.1:8000/expenses/total
```

**Response** (`200 OK`):

```json
{
  "total": 12.5
}
```

### Get Total by Category

**Request:**

```bash
curl "http://127.0.0.1:8000/expenses/total?category=Food"
```

**Response** (`200 OK`):

```json
{
  "category": "Food",
  "total": 12.5
}
```

### Delete an Expense

**Request:**

```bash
curl -X DELETE http://127.0.0.1:8000/expenses/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

**Response** (`200 OK`):

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Lunch",
  "amount": 12.5,
  "category": "Food",
  "date": "2025-07-01"
}
```

### Error: Delete Non-Existent Expense

**Response** (`404 Not Found`):

```json
{
  "detail": "Expense with id 'nonexistent-id' not found"
}
```

### Error: Invalid Input

**Response** (`422 Unprocessable Entity`):

```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "amount"],
      "msg": "Value error, amount must be greater than zero",
      "input": -5
    }
  ]
}
```
