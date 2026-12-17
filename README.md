# AccuKnox: AI Security Engineer Trainee assignment

Satyam

| | |
|---|---|
| **Problem Statement 1** | Python scripts (API → SQLite, scores chart, CSV import) and links to my code. On this page, below. |
| **Problem Statement 2** | LLM, ML, AI and DL self-rating; chatbot architecture; vector databases. [problem-statement-2.md](problem-statement-2.md) |
| **Problem Statement 3** | A project I'm proud of, and why it's hard. [problem-statement-3.md](problem-statement-3.md) |

---

# Problem Statement 1

All three scripts are in this repo. Python 3.10+, standard library plus `requests` and `matplotlib`.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python q1_books.py        # books API → books.db → table
python q2_scores.py       # scores API → chart
python q3_csv_import.py   # users.csv → users.db
```

## Q1. API data retrieval and storage

`q1_books.py` fetches books from the Open Library search API (title, author, first publish year), stores them in SQLite (`books.db`) and prints them by reading back from the database, so what's shown is what was stored. Re-running it adds no duplicates.

```
Fetched 20 books, 20 new.

Title                                         Author                         Year
---------------------------------------------------------------------------------
Programming Python                            Mark Lutz                      1996
Learning Python                               Mark Lutz, David Ascher        1999
Python programming                            John M. Zelle                  2003
...
20 books in books.db
```

## Q2. Data processing and visualisation

`q2_scores.py` fetches student scores from an API I hosted on mockapi.io, skips invalid rows instead of counting them as 0, calculates the average and saves a bar chart. Bars below the average are orange; the red line is the average.

```
fetching scores from https://6b2392b23f297a0c91524d74.mockapi.io/api/v1/scores
skipped 1 invalid row(s): Arjun (score 'absent')
19 students, average score 75.32
highest: ('Isha', 95), lowest: ('Varun', 48)
chart saved to scores_chart.png
```

![Student test scores](scores_chart.png)

## Q3. CSV import to a database

`q3_csv_import.py` reads `data/users.csv` into SQLite (`users.db`). Emails are normalised and must be unique; bad rows are reported with their line numbers, not silently dropped.

```
valid rows: 7, inserted: 6, duplicates skipped: 1
  rejected line 6: {'name': 'Rohan Gupta', 'email': 'not-an-email'}
  rejected line 7: {'name': '', 'email': 'missing.name@example.com'}
users table now has 6 rows
```

## Assumptions

- **Books API:** Open Library (`openlibrary.org/search.json`). It is public, needs no key and returns title, authors and first publish year.
- **Several authors** are stored as one comma-separated string. A book is unique on `(title, author)`.
- **A missing publish year** is stored as `NULL` and the book is kept. A book with no title is skipped.
- **Scores API:** there is no public student-scores API, so I hosted the sample data on mockapi.io: `https://6b2392b23f297a0c91524d74.mockapi.io/api/v1/scores`. If that endpoint is unreachable, the script says so and serves the same data from `data/scores.json` on a local port, so it still runs offline. The script takes any URL that returns `[{"name": ..., "score": ...}]`.
- **Valid score** means a number between 0 and 100. Other rows (e.g. `"absent"`) are skipped and reported, not counted as 0, because counting them as 0 would pull the average down.
- **Email is the user's identity.** Emails are trimmed and lower-cased, and a repeated email is skipped (the first one wins). The email check covers the shape of the address only.
- **Re-running a script is safe.** Every table has a `UNIQUE` constraint and inserts use `INSERT OR IGNORE`, so nothing is duplicated.
- **Every SQL statement uses `?` parameters,** never string formatting. A name like `O'Brien, Sean` is stored correctly, and the code is not open to SQL injection.

## Q4. Most complex Python code

The most complex Python I've written is at my current company, and I can't share it because it's proprietary.

From my own projects: **cortex-django**, https://github.com/satyam45-dev/cortex-django (still a work in progress).

It's a Django port of the Go backend of Crossread, my AI analyst over Jira, Notion and Gmail. The two backends share one Postgres database and one session format, so either can be swapped in for the other: a run paused by the Go backend can be approved and finished by the Django one, and the reverse. It includes:

- a hand-written agent loop (tool calling, context compaction, citations) with pause and resume for human approval;
- Celery workers on separate queues for agent runs, write actions and indexing, with each approved write running exactly once;
- Jira, Notion and Gmail integrations with OAuth, and encrypted per-user API keys;
- 1,221 tests, including golden files that check its tool definitions and prompts match the Go backend byte for byte.

## Q5. Most complex database code

**Crossread**, https://github.com/satyam45-dev/crossread (Go, PostgreSQL 16 with pgvector). One Postgres holds the relational data, the vectors and the job queue.

- **Schema:** goose migrations in `backend/db/migrations`; 87 typed queries in `backend/db/queries`, compiled with sqlc.
- **Vector search:** `document_chunks.embedding vector(1536)` with an HNSW index using `vector_cosine_ops`. HNSW rather than IVFFlat, because IVFFlat builds its lists from the rows present at creation time, and the migration creates it on an empty table.
- **Exactly-once writes:** an approved action is claimed with a compare-and-set (`UPDATE ... SET status = 'executing' WHERE id = $1 AND status = 'approved'`), so a retried or duplicate job matches nothing and sends nothing.
- **Idempotent upserts:** `ON CONFLICT` on natural keys (idempotency key, `(source, external_id)`, per-run evidence) make crawls and retries safe to repeat.
- **Job queue in the same database** (River), so enqueueing a run commits in the same transaction as the data it depends on.
