"""Show which index SQLite uses for each important query in the app.

Run from the project folder:   python explain_indexes.py
With --compare, each query is also shown WITHOUT the index it relies on
(the index is dropped inside a transaction and restored right after):
                               python explain_indexes.py --compare

For each query this prints SQLite's EXPLAIN QUERY PLAN. "USING INDEX x"
or "USING COVERING INDEX x" means the index is used; "SCAN e" (with no
index) would mean SQLite reads every row of the table.

The filter queries are built with the app's own build_filters() and
REPORT_FROM, so they are the same SQL the Entries page and Report run.
"""
import sqlite3
import sys

from werkzeug.datastructures import MultiDict

import app as media_app
import db

QUERIES = []


def add(label, where_used, sql, params=(), index=None):
    QUERIES.append((label, where_used, sql, params, index))


def filtered(label, where_used, args, index=None):
    """A query exactly as the Report / Entries page would build it."""
    where_sql, params, _, _ = media_app.build_filters(MultiDict(args))
    sql = f"SELECT e.entry_id {media_app.REPORT_FROM}{where_sql}"
    add(label, where_used, sql, params, index)


# ---- Dropdowns (every time a form or filter bar loads) --------------------
add("Genre checkboxes", "Add/Edit form, filter bars (get_lookups)",
    "SELECT genre_id, name FROM Genres ORDER BY name")
add("Status dropdown", "Add/Edit form, filter bars (get_lookups)",
    "SELECT status_id, name FROM Statuses ORDER BY sort_order")
add("Creator dropdown", "Add/Edit form, filter bars (get_lookups)",
    "SELECT creator_id, name FROM Creators ORDER BY name")

# ---- Filters (Report + Entries page) -------------------------------------
filtered("Type + Status filter", "Report demo: Anime + Completed",
         {"type_id": "6", "status_id": "5"}, "idx_entries_type_status")
filtered("Type filter", "Entries page / Home 'By type' links", {"type_id": "9"}, "idx_entries_type_status")
filtered("Status filter", "Entries page / Home 'By status' links", {"status_id": "1"}, "idx_entries_status")
filtered("Finished date range", "Report: Finished from / to",
         {"finished_from": "2026-01-01", "finished_to": "2026-12-31"},
         "idx_entries_date_finished")
filtered("Creator filter", "Entries page / Report: Creator", {"creator_id": "1"}, "idx_entries_creator")
filtered("Series filter", "Entries page / Report: Series", {"series_id": "1"}, "idx_entries_series")

# ---- Sorting ---------------------------------------------------------------
add("Default Entries sort", "Entries page: Recently updated",
    "SELECT e.entry_id FROM Entries e ORDER BY e.last_updated DESC, e.entry_id DESC",
    index="idx_entries_last_updated")

# ---- Genre lookups ---------------------------------------------------------
add("Genre filter (EXISTS)", "Report / Entries: Genre filter",
    "SELECT e.entry_id FROM Entries e WHERE EXISTS (SELECT 1 FROM EntryGenres eg "
    "WHERE eg.entry_id = e.entry_id AND eg.genre_id = ?)", (5,))
add("Entries with a genre", "Delete-genre RESTRICT check",
    "SELECT entry_id FROM EntryGenres WHERE genre_id = ?", (5,), "idx_entrygenres_genre")


def plan(conn, sql, params):
    return [row[-1] for row in conn.execute("EXPLAIN QUERY PLAN " + sql, params)]


def main():
    compare = "--compare" in sys.argv
    # isolation_level=None: we control BEGIN/ROLLBACK ourselves.
    # cached_statements=0: re-plan every query (so the dropped index is noticed).
    conn = sqlite3.connect(db.DATABASE, isolation_level=None, cached_statements=0)
    for label, where_used, sql, params, index in QUERIES:
        print(f"\n== {label}  [{where_used}]")
        for line in plan(conn, sql, params):
            print("   ", line)
        if compare and index:
            conn.execute("BEGIN")
            conn.execute(f"DROP INDEX {index}")   # index names are fixed strings above
            print(f"    -- without {index}:")
            for line in plan(conn, sql, params):
                print("      ", line)
            conn.execute("ROLLBACK")              # the index is restored
    conn.close()


if __name__ == "__main__":
    main()
