# Parts Price Ledger — FastAPI + Postgres + React/Vite

Full-stack rebuild of the static parts-price benchmark. Line items live in
Postgres, medians and market flags are computed live in SQL, PDF invoices are
parsed on upload with a human review step, and the frontend keeps the original
ledger look.

## Stack

| Layer     | Choice                                         |
|-----------|------------------------------------------------|
| Database  | PostgreSQL 16 (`percentile_cont` medians)      |
| Backend   | FastAPI + SQLAlchemy 2, JWT auth               |
| Ingestion | pdfplumber extraction → review → confirm       |
| Frontend  | React 18 + Vite + TypeScript + TanStack Query  |

## Quick start (Docker)

```bash
cp backend/.env.example backend/.env   # then edit JWT_SECRET + admin creds
docker compose up --build
```

* Frontend: http://localhost:5173 (sign in with ADMIN_EMAIL / ADMIN_PASSWORD)
* API docs: http://localhost:8000/docs

Seed the full dataset (562 line items from the original site, bundled as
`legacy_data.json`) — or `sample_data.json` for a tiny fixture:

```bash
docker compose exec backend python seed.py legacy_data.json
```

## Quick start (no Docker)

```bash
# 1. Postgres
createdb partsledger  # or any Postgres you have; set DATABASE_URL accordingly

# 2. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # edit DATABASE_URL to point at your Postgres
uvicorn app.main:app --reload

# 3. Seed
python seed.py legacy_data.json

# 4. Frontend
cd ../frontend
npm install
npm run dev   # proxies /api to http://localhost:8000
```

## Importing your existing data

`backend/legacy_data.json` already contains the full dataset extracted from
the old static site's `<script id="parts-data">` block (562 line items,
82 invoices, 16 source PDFs). If the static site gets updated, re-extract
that JSON block into a file and run `python seed.py <file>` again.

Note on grouping: the rebuild's normaliser is deliberately stricter than the
original's clustering — it no longer merges structurally different parts
whose descriptions overlap (the original put a $15 RADIATOR GRILLE BRACKET
in the same group as $600+ RADIATOR GRILLEs, and a $73 condenser fan
alongside a $1,398 condenser). You'll see ~412 browse groups instead of 368;
the strict exact-match benchmark that drives the above/below-market flags is
unchanged and reproduces the original's numbers exactly.

Invoices are deduplicated on (source, invoice no, chassis). Group and
exact-match keys are recomputed by `app/grouping.py`, so tweaking the
normaliser and re-seeding re-clusters everything.

## How the benchmark works

Mirrors the original methodology, now computed live in Postgres:

* **Fuzzy groups (Browse tab)** — descriptions are tokenised; side markers
  (LH/RH), filler (ASSY, UNIT) are dropped; FR/FRT/FRONT fold together; the
  sorted token set is the `group_key`. Badges read *Pricier / Cheaper /
  Typical in group*.
* **Exact-match benchmark (Flagged + All items)** — prices are only compared
  when the description text matches exactly (`exact_key`). With 2+ listings,
  an item at ≥1.5× the exact-match median stamps **above market**, ≤0.67×
  stamps **below market**; a lone listing reads **no exact match**.

Medians use `percentile_cont(0.5)` — nothing is pre-baked, so every confirmed
upload immediately shifts the stats.

## PDF ingestion pipeline

1. `POST /api/ingest/upload` — stores the PDF, runs `app/ingest/pdf_extractor.py`
   (pdfplumber table extraction, text-line regex fallback, header guessing
   for invoice no / date / chassis / SG plate).
2. Job lands in **parsed** status. The Upload tab shows the drafted rows.
3. Reviewer fixes descriptions/prices, fills in vehicle/supplier, confirms.
4. `POST /api/ingest/jobs/{id}/confirm` writes the invoice + line items with
   freshly computed group/exact keys. Stats update instantly.

Nothing enters the ledger without review — extraction is a draft, never an
autocommit. Supplier-specific parsers can be added in `pdf_extractor.py`
without touching the rest of the pipeline.

## API overview

| Endpoint                          | Purpose                                  |
|-----------------------------------|------------------------------------------|
| `POST /api/auth/login`            | OAuth2 password form → JWT               |
| `GET  /api/stats`                 | Ledger totals for the hero panel         |
| `GET  /api/groups`                | Fuzzy groups + prices (search/filter/sort) |
| `GET  /api/groups/{key}/items`    | Group detail with in-group + exact flags |
| `GET  /api/items`                 | All line items with exact-match stamps   |
| `GET  /api/items/flagged`         | Items ≥1.5× exact-match median           |
| `POST /api/ingest/upload`         | Upload + parse a PDF invoice             |
| `GET  /api/ingest/jobs`           | Recent ingest jobs                       |
| `POST /api/ingest/jobs/{id}/confirm` | Review-approved import               |

All ledger and ingest routes require a Bearer token — the data never ships to
unauthenticated visitors, unlike the old client-side gate.

## Production notes

* Set a strong `JWT_SECRET` and real admin credentials; add users directly in
  the `users` table (passwords hashed with bcrypt) or extend `auth_routes.py`
  with a registration/invite flow.
* Build the frontend with `npm run build` and serve `dist/` from a CDN or
  nginx; point it at the API with a reverse proxy on `/api`.
* For schema evolution beyond `create_all`, add Alembic.
* If invoice volume grows, move parsing into a background worker (the
  extractor is already a pure function of the file path).
