# AccuKnox Assignment: Problem Statement 1

Python 3.10+, standard library plus `requests` and `matplotlib`.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Q1: API → SQLite → display
```bash
python q1_books.py                       # default search: "python programming"
python q1_books.py "kubernetes" --limit 30
```
Fetches books from the Open Library search API, stores them in `books.db`, then prints them by reading back from the database.

## Q2: scores API → average → bar chart
```bash
python q2_scores.py                      # fetches from the mockapi.io endpoint
python q2_scores.py --url <any-json-endpoint>
```
Prints the average, highest and lowest scores and saves `scores_chart.png`. Bars below the average are orange.

![chart](scores_chart.png)

## Q3: CSV → SQLite
```bash
python q3_csv_import.py                  # reads data/users.csv into users.db
```
Prints how many rows were inserted, how many were skipped as duplicates and how many were rejected (with line numbers).

## Assumptions
- **Books API:** Open Library (`openlibrary.org/search.json`). It is public, needs no key and returns title, authors and first publish year.
- **Several authors** are stored as one comma-separated string. A book is unique on `(title, author)`.
- **A missing publish year** is stored as `NULL` and the book is kept. A book with no title is skipped.
- **Scores API:** there is no public student-scores API, so I hosted the sample data on mockapi.io: `https://6b2392b23f297a0c91524d74.mockapi.io/api/v1/scores`. If that endpoint is unreachable, the script says so and serves the same data from `data/scores.json` on a local port, so it still runs offline. The script takes any URL that returns `[{"name": ..., "score": ...}]`.
- **Valid score** means a number between 0 and 100. Other rows (e.g. `"absent"`) are skipped and reported, not counted as 0, because counting them as 0 would pull the average down.
- **Email is the user's identity.** Emails are trimmed and lower-cased, and a repeated email is skipped (the first one wins). The email check covers the shape of the address only.
- **Re-running a script is safe.** Every table has a `UNIQUE` constraint and inserts use `INSERT OR IGNORE`, so nothing is duplicated.
- **Every SQL statement uses `?` parameters,** never string formatting. A name like `O'Brien, Sean` is stored correctly, and the code is not open to SQL injection.
