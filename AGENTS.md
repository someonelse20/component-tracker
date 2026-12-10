# Component Tracker — Dev Guide

Single-page SQLite-backed API serving a vanilla JS frontend. No external DB, no npm build, no lint tools configured.

## Project layout

- `backend/app.py` — FastAPI server with SQLAlchemy ORM
- `backend/requirements.txt` — Python dependencies
- `backend/data/components.db` — SQLite file (auto-created)
- `frontend/index.html` — Single HTML file, no bundling
- `scripts/` — Utility scripts

## Run

From repo root:

```bash
cd backend
python app.py
```

Serves on `http://localhost:8000`.

## Endpoints

| Method | Path                                | Description                    |
|--------|-------------------------------------|--------------------------------|
| GET    | /health                             | Health check                   |
| GET    | /components?search=&category=&min_voltage=&workspace= | List components (paginated)    |
| GET    | /components/{id}                    | Component detail               |
| POST   | /components                         | Create component               |
| PATCH  | /components/{id}                    | Update component               |
| DELETE | /components/{id}                    | Delete component               |
| POST   | /components/{id}/electrical         | Add electrical rating          |
| POST   | /components/{id}/location           | Set location (create/update)   |
| GET    | /export.jsonl                       | Export all data as JSONL       |
| POST   | /import.jsonl                       | Import from JSONL              |

## Frontend

Open `frontend/index.html` in a browser with the API on port 8000. The HTML includes inline JS/CSS; no build step.

## Database schema

`components` table: id, name, part_number, description, category, footprint, package, quantity, min_price, last_added

Relationships:
- `electrical` — many-to-many via component_id (param_type, value, unit)
- `location` — one-to-one via component_id (workspace, rack, tray, bin, notes)

## Conventions

- Python: FastAPI + SQLAlchemy 2.x, single-file app style
- Frontend: Vanilla JS, no frameworks or bundlers
- Data import/export: JSONL format with `component`, `electrical`, `location` objects

## Pitfalls

- No tests or linters configured — you must add them
- SQLite file lives at `backend/data/components.db` — backup before bulk ops
- `uvicorn.run(..., reload=True)` in app.py — unsafe for production; use separate uvicorn process instead
- Frontend search/filter is debounced (300ms) — avoid spamming events
- Import mode dedupes by name OR part_number — conflicts overwrite silently
- Pagination uses page_size 50–200 via Query; default is 50
