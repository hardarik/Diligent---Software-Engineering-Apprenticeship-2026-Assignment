"""Smart Expense Tracker API — application entry point.

A simple REST API for managing personal expenses with
JSON file persistence and automatic OpenAPI documentation.
"""

from fastapi import FastAPI

from src.routes import router

app = FastAPI(
    title="Smart Expense Tracker API",
    description=(
        "A REST API to manage personal expenses. "
        "Supports adding, viewing, filtering, totaling, and deleting expenses. "
        "Data is persisted in a local JSON file."
    ),
    version="1.0.0",
)

app.include_router(router)


@app.get("/", tags=["Root"], summary="Health check")
def root() -> dict:
    """Return a simple welcome message confirming the API is running."""
    return {"message": "Welcome to the Smart Expense Tracker API"}
