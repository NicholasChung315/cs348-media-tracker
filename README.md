# Personal Media Tracker (CS348 Project)

Tracks everything I read, watch and play (manga, web novels, books, anime,
TV, movies, games) with ratings, progress, status, ownership and notes.

**Stack:** Python 3.13, Flask 3.1, SQLite.

## How to run

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask --app app init-db     # (re)build media.db from schema.sql + seed.sql
python app.py               # http://127.0.0.1:5000
```

## Files

| File | Purpose |
|---|---|
| `schema.sql` | Tables, constraints and indexes |
| `seed.sql` | Sample data (25 entries) |
| `db.py` | Database connection and transaction settings, `init-db` command |
| `app.py` | Pages: entries list, add / edit / delete, report |
| `templates/`, `static/` | HTML and CSS |
| `explain_indexes.py` | Shows which index each query uses (`--compare`: with vs. without) |
| `sql_injection_demo.py` | Same input run through an unsafe and a safe query |

## Database design

**Entries** (main table) references the lookup tables **MediaTypes**,
**Statuses**, **Creators** and **Series**; **EntryGenres** links Entries and
**Genres** (many-to-many). CHECK constraints enforce valid ratings, progress,
ownership and dates.

## SQL injection protection

- All user values are passed as parameters (`?` / `:name`), never pasted into
  SQL: `entry_new`, `entry_edit`, `entry_delete`, `save_genres`.
- `build_filters()` builds the WHERE clause from fixed strings in the code;
  user values go in a separate `params` list.
- Column names can't be parameters, so sorting uses a whitelist (`SORTS`).
  Table names in `find_or_create()` are fixed in the code.
- Numbers and dates are converted and validated before use.

## Indexes

Automatic PRIMARY KEY / UNIQUE indexes already cover id lookups and the
dropdowns (`ORDER BY name` on each lookup table). Added indexes:

| Index | Supports |
|---|---|
| `Entries(type_id, status_id)` | Type, or Type + Status filter (e.g. "Anime, Completed" report) |
| `Entries(status_id)` | Status filter alone (not served by the composite index) |
| `Entries(date_finished)` | Report "Finished from / to" range, "Finished" sort |
| `Entries(creator_id)`, `Entries(series_id)` | Creator / Series filters; ON DELETE SET NULL lookups |
| `Entries(last_updated, entry_id)` | Entries page default sort (Recently updated) |
| `EntryGenres(genre_id)` | Entries by genre; ON DELETE RESTRICT check on Genres |

## Transactions and isolation

- Each save is one transaction (`with conn:`), so an entry, any new
  creator / series and its genres commit or roll back together.
- Isolation level: **SERIALIZABLE** (SQLite's default). Chosen because the
  report runs three queries that must agree; lower levels would allow
  non-repeatable reads or phantoms. The cost (one writer at a time) is
  negligible for this app.
- `db.py`: writes use `BEGIN IMMEDIATE`; WAL mode so reads don't block writes;
  the report's queries share one read transaction (`read_snapshot`).
- Multi-user edits: no transaction is held while a form is open. Instead each
  entry has a `version`; `UPDATE ... WHERE version = ?` rejects a save if
  someone else saved first (lost-update protection).

## Known limitations

- One creator and one series per entry.
- Rereading replaces the old rating rather than keeping a history.

## AI Usage

I used Claude as the only AI tool for this project. In Stage 1, I gave Claude the project requirements as context, brainstormed app ideas with it, and
chose the personal media tracker with its advice. I then reviewed the use cases it suggested, decided which ones to keep, and pushed back on suggestions
that didn't fit how I would actually use the app. For the database design, Claude drafted the tables and I made changes to the design, adding attributes
and values such as the 0.0–10.0 rating scale, separate times revisited and recommend revisit fields, a link and owned format in place of a Platforms 
able, and the Game and Web Novel media types. Claude wrote the schema, seed data and application code; I filled in the sample data with my own titles 
and ratings and had Claude complete details such as episode and chapter counts. I tested every part of the app by hand (adding, editing and deleting 
entries, the filters, and the report before and after a change) and made adjustments to the design and build with Claude's help, such as adding search, 
filtering and sorting to the Entries page. Testing also caught a bug where invalid dates were being accepted, which was fixed. In Stage 3, Claude 
proposed the indexes, transaction settings and version check; I asked questions about each, approved what the project needed and pushed back where 
something didn't fit. I verified everything myself. I confirmed each index is used with EXPLAIN QUERY PLAN, ran the SQL injection tests in the browser
and with the demo script, and tested the version check by editing the same entry in two browser tabs.