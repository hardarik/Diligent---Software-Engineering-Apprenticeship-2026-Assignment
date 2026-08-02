# AI_NOTES.md

## 1. Which parts were AI-generated vs. written by me

I used ChatGPT to help generate the initial project structure, FastAPI route templates, Pydantic models, and sample test cases. Specifically:

- **AI-generated (initial drafts):** Project scaffolding (`main.py`, `routes.py`, `models.py`, `storage.py`), Pydantic model definitions, route handler stubs, and the `conftest.py` fixture setup.
- **Written by me:** Final integration of modules, validation logic refinements, error message wording, test scenario design, and this documentation.

I treated the AI output as a starting point and a code review partner, not as a final product.

## 2. What I validated, tested, or changed

- **Validation rules:** Reviewed and tested that empty strings (including whitespace-only) are rejected for `title` and `category`. The AI's initial draft only checked for missing fields; I added the `.strip()` check and explicit `ValueError` messages.
- **Amount validation:** Confirmed the validator correctly rejects both zero and negative values — the AI's first version only checked for negatives.
- **Storage layer:** Verified that `expenses.json` updates correctly on every add and delete, and that data survives a server restart. I also added error handling for corrupted/empty JSON files.
- **HTTP status codes:** Changed the create endpoint to return `201 Created` instead of the default `200 OK` that the AI initially generated.
- **Test isolation:** The AI's initial test setup didn't clean up the data file between tests, which caused test ordering issues. I rewrote the `conftest.py` fixture to use a separate `test_expenses.json` that is created and removed for each test.
- **All 20 pytest tests:** Ran the full suite and confirmed every test passes. Tested edge cases like filtering by a nonexistent category and deleting an ID that doesn't exist.

## 3. AI suggestions I decided not to use

- **SQLite storage:** The AI suggested using SQLite for "more robust persistence." I rejected this because the assignment explicitly requires JSON file or in-memory storage only.
- **Authentication middleware:** The AI offered to add API key authentication. I excluded it because the assignment says no authentication is needed, and adding it would over-complicate the submission.
- **Docker support:** The AI generated a `Dockerfile` and `docker-compose.yml`. I removed them because the assignment says to only pick one optional bonus, and I chose Swagger/OpenAPI documentation instead.
- **Separate response models per endpoint:** The AI created overly granular response schemas. I simplified to a few shared models (`Expense`, `TotalResponse`, `CategoryTotalResponse`) to keep the codebase clean without sacrificing type safety.
- **Auto-incrementing integer IDs:** The AI suggested sequential integer IDs. I opted for UUIDs to avoid ID conflicts and because they are more realistic for a REST API.
