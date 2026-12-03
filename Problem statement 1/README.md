# Problem statement 1

Three standalone Python examples for API retrieval, data visualization, and CSV import. Python 3.9 or newer is recommended. The book and CSV scripts use only the standard library; the score chart requires Matplotlib.

Install the chart dependency:

```bash
python -m pip install -r requirements.txt
```

## 1. Fetch books, store them, and display them

Uses the Open Library Search API by default. The API response is normalized and stored in `books.db` in a `books` table.

```bash
python books_api_to_sqlite.py --query "the hobbit" --limit 10
```

Choose a different database with `--db path/to/books.db`. To use another compatible API, pass `--api-url` with `{query}` and `{limit}` placeholders. The response should be a list of book objects, or an object containing a `books`, `docs`, or `data` list. Book objects should have a title, author, and publication year (the year is optional).

## 2. Fetch student scores, calculate the average, and chart them

Pass the URL of a JSON REST API returning a list of records or an object containing a `students`, `data`, or `results` list. Each record needs a numeric `score` (or `test_score`/`marks`) and can include a `name`.

```bash
python student_scores_chart.py "https://example.com/api/student-scores" --output student_scores.png
```

The script prints each score and the average, then saves a bar chart with the average marked as a dashed line.

## 3. Import users from CSV into SQLite

The CSV must have `name` and `email` headers. Blank rows are skipped and duplicate emails are ignored.

```bash
python csv_users_to_sqlite.py users.csv --db users.db
```
