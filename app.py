"""Personal Media Tracker - CS348 project.

Run:   python app.py              then open http://127.0.0.1:5000
Reset: flask --app app init-db    (rebuilds media.db from schema.sql + seed.sql)
"""
import sqlite3
from datetime import date

from flask import Flask, abort, flash, redirect, render_template, request, url_for

import db

app = Flask(__name__)
app.config["DATABASE"] = db.DATABASE
app.config["SECRET_KEY"] = "dev"   # needed for flash() messages; fine for a local project
db.init_app(app)

class StaleEditError(Exception):
    """Raised when an entry was changed by someone else after this user opened it."""


# Small fixed sets. These match the CHECK constraints in schema.sql, so they
# are listed here rather than stored in lookup tables (see README: design choices).
PRIORITIES = ["High", "Medium", "Low"]
RELEASE_STATUSES = ["Ongoing", "Finished", "Hiatus"]
RECOMMEND = ["Yes", "Maybe", "No"]
OWNED_FORMATS = ["Physical", "Digital", "Both"]

# Sort options: key -> (label shown in the dropdown, ORDER BY clause).
# The user only ever picks a key; the SQL comes from this fixed list, so the
# sort choice can't inject anything into the query. "X IS NULL" first puts
# entries with no rating / no date at the bottom instead of the top.
SORTS = {
    "updated":       ("Recently updated",       "e.last_updated DESC, e.entry_id DESC"),
    "added":         ("Recently added",         "e.date_added DESC, e.entry_id DESC"),
    "title":         ("Title (A\u2013Z)",        "e.title COLLATE NOCASE"),
    "rating_desc":   ("Rating (high \u2192 low)", "e.rating IS NULL, e.rating DESC, e.title COLLATE NOCASE"),
    "rating_asc":    ("Rating (low \u2192 high)", "e.rating IS NULL, e.rating ASC, e.title COLLATE NOCASE"),
    "finished_desc": ("Finished (newest)",      "e.date_finished IS NULL, e.date_finished DESC, e.title COLLATE NOCASE"),
    "finished_asc":  ("Finished (oldest)",      "e.date_finished IS NULL, e.date_finished ASC, e.title COLLATE NOCASE"),
    "started_desc":  ("Started (newest)",       "e.date_started IS NULL, e.date_started DESC, e.title COLLATE NOCASE"),
    "type":          ("Type",                   "m.name, e.title COLLATE NOCASE"),
    "status":        ("Status",                 "s.sort_order, e.title COLLATE NOCASE"),
    "priority":      ("Priority (backlog)",
                      "CASE e.priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 "
                      "WHEN 'Low' THEN 3 ELSE 4 END, e.title COLLATE NOCASE"),
    "behind":        ("Most behind (chapters / episodes)",
                      "(e.latest_known - e.progress) IS NULL, "
                      "(e.latest_known - e.progress) DESC, e.title COLLATE NOCASE"),
}


def get_sort(args, default):
    """Return (key, ORDER BY sql) for the chosen sort, falling back to the default."""
    key = args.get("sort", "")
    if key not in SORTS:
        key = default
    return key, SORTS[key][1]


@app.route("/")
def home():
    """Home page: a quick summary that proves the app can read the database."""
    conn = db.get_db()
    total = conn.execute("SELECT COUNT(*) FROM Entries").fetchone()[0]
    by_status = conn.execute(
        """
        SELECT s.status_id, s.name, COUNT(e.entry_id) AS n
        FROM Statuses s
        LEFT JOIN Entries e ON e.status_id = s.status_id
        GROUP BY s.status_id
        ORDER BY s.sort_order
        """
    ).fetchall()
    by_type = conn.execute(
        """
        SELECT m.type_id, m.name, COUNT(e.entry_id) AS n
        FROM MediaTypes m
        LEFT JOIN Entries e ON e.type_id = m.type_id
        GROUP BY m.type_id
        ORDER BY n DESC, m.name
        """
    ).fetchall()
    return render_template("home.html", total=total, by_status=by_status, by_type=by_type)


# ---------------------------------------------------------------------------
# Lookup data for the UI.
# Every dropdown and checkbox list is built from these queries - nothing is
# hard-coded in the HTML. Adding a row to Genres (for example) makes a new
# checkbox appear the next time the form loads.
# ---------------------------------------------------------------------------
def get_lookups(conn):
    return {
        "types": conn.execute(
            "SELECT type_id, name, unit_label, revisit_label FROM MediaTypes ORDER BY name"
        ).fetchall(),
        "statuses": conn.execute(
            "SELECT status_id, name FROM Statuses ORDER BY sort_order"
        ).fetchall(),
        "creators": conn.execute(
            "SELECT creator_id, name FROM Creators ORDER BY name"
        ).fetchall(),
        "series": conn.execute(
            "SELECT series_id, name FROM Series ORDER BY name"
        ).fetchall(),
        "genres": conn.execute(
            "SELECT genre_id, name FROM Genres ORDER BY name"
        ).fetchall(),
    }


# ---------------------------------------------------------------------------
# Requirement 1: list / add / edit / delete Entries
# ---------------------------------------------------------------------------
@app.route("/entries")
def entries():
    """List entries, most recently updated first, with optional search/filters."""
    conn = db.get_db()
    where_sql, params, chosen, errors = build_filters(request.args)
    chosen["sort"], order_sql = get_sort(request.args, default="updated")
    rows = conn.execute(
        f"""
        SELECT e.entry_id, e.title, e.rating, e.progress, e.total_units,
               e.latest_known, e.caught_up_date, e.times_revisited,
               e.recommend_revisit, e.owned_format, e.volumes_owned,
               e.total_volumes, e.priority, e.last_updated,
               m.name AS type_name, m.unit_label, m.revisit_label,
               s.name AS status_name,
               c.name AS creator_name,
               sr.name AS series_name,
               CAST(julianday('now', 'localtime') - julianday(e.caught_up_date) AS INTEGER)
                   AS days_since_caught_up,
               (SELECT GROUP_CONCAT(g.name, ', ')
                  FROM EntryGenres eg JOIN Genres g ON g.genre_id = eg.genre_id
                 WHERE eg.entry_id = e.entry_id) AS genres
        FROM Entries e
        JOIN MediaTypes m  ON m.type_id   = e.type_id
        JOIN Statuses   s  ON s.status_id = e.status_id
        LEFT JOIN Creators c  ON c.creator_id = e.creator_id
        LEFT JOIN Series   sr ON sr.series_id = e.series_id
        {where_sql}
        ORDER BY {order_sql}
        """,
        params,
    ).fetchall()
    total = conn.execute("SELECT COUNT(*) FROM Entries").fetchone()[0]
    return render_template(
        "entries.html", rows=rows, total=total, chosen=chosen, errors=errors,
        any_filter=bool(where_sql), lookups=get_lookups(conn),
        RECOMMEND=RECOMMEND, OWNED_FILTERS=OWNED_FILTERS, SORTS=SORTS,
    )


@app.route("/entries/new", methods=["GET", "POST"])
def entry_new():
    conn = db.get_db()
    if request.method == "POST":
        values, genre_ids, errors = parse_entry_form(request.form)
        if not errors:
            try:
                with conn:   # one transaction: entry + creator/series + genres, or nothing
                    resolve_creator_and_series(conn, request.form, values)
                    cur = conn.execute(
                        """
                        INSERT INTO Entries (
                            title, type_id, creator_id, series_id, link,
                            status_id, priority, release_status,
                            progress, total_units, latest_known, caught_up_date,
                            rating, times_revisited, recommend_revisit, comments,
                            owned_format, volumes_owned, total_volumes, price_per_volume,
                            date_started, date_finished)
                        VALUES (
                            :title, :type_id, :creator_id, :series_id, :link,
                            :status_id, :priority, :release_status,
                            :progress, :total_units, :latest_known, :caught_up_date,
                            :rating, :times_revisited, :recommend_revisit, :comments,
                            :owned_format, :volumes_owned, :total_volumes, :price_per_volume,
                            :date_started, :date_finished)
                        """,
                        values,
                    )
                    entry_id = cur.lastrowid
                    save_genres(conn, entry_id, genre_ids)
                flash(f"Added “{values['title']}”.", "success")
                return redirect(url_for("entries"))
            except sqlite3.IntegrityError as e:
                errors.append(f"The database rejected this entry: {e}")
        return render_form(conn, request.form, genre_ids, errors, is_new=True)

    return render_form(conn, {}, [], [], is_new=True)


@app.route("/entries/<int:entry_id>/edit", methods=["GET", "POST"])
def entry_edit(entry_id):
    conn = db.get_db()
    entry = conn.execute("SELECT * FROM Entries WHERE entry_id = ?", (entry_id,)).fetchone()
    if entry is None:
        abort(404)

    if request.method == "POST":
        values, genre_ids, errors = parse_entry_form(request.form)
        if not errors:
            values["entry_id"] = entry_id
            # The version this user loaded (hidden field on the form). Used for
            # optimistic concurrency control: see the WHERE clause below.
            try:
                values["version"] = int(request.form.get("version", ""))
            except ValueError:
                values["version"] = entry["version"]
            try:
                with conn:   # one transaction: entry update + genre links, or nothing
                    resolve_creator_and_series(conn, request.form, values)
                    cur = conn.execute(
                        """
                        UPDATE Entries SET
                            title = :title, type_id = :type_id,
                            creator_id = :creator_id, series_id = :series_id, link = :link,
                            status_id = :status_id, priority = :priority,
                            release_status = :release_status,
                            progress = :progress, total_units = :total_units,
                            latest_known = :latest_known, caught_up_date = :caught_up_date,
                            rating = :rating, times_revisited = :times_revisited,
                            recommend_revisit = :recommend_revisit, comments = :comments,
                            owned_format = :owned_format, volumes_owned = :volumes_owned,
                            total_volumes = :total_volumes, price_per_volume = :price_per_volume,
                            date_started = :date_started, date_finished = :date_finished,
                            last_updated = date('now', 'localtime'),
                            version = version + 1
                        WHERE entry_id = :entry_id AND version = :version
                        """,
                        values,
                    )
                    # 0 rows updated = someone saved this entry after we loaded
                    # it. Raising inside `with conn:` rolls back the whole
                    # transaction (including any new creator/series).
                    if cur.rowcount == 0:
                        raise StaleEditError
                    save_genres(conn, entry_id, genre_ids)
                flash(f"Saved changes to “{values['title']}”.", "success")
                return redirect(safe_next(request.form.get("next")))
            except StaleEditError:
                flash("Someone else changed this entry after you opened it, so your "
                      "changes were not saved. Here is the latest version.", "error")
                return redirect(url_for("entry_edit", entry_id=entry_id,
                                        next=request.form.get("next") or None))
            except sqlite3.IntegrityError as e:
                errors.append(f"The database rejected this change: {e}")
        return render_form(conn, request.form, genre_ids, errors, is_new=False, entry_id=entry_id)

    genre_ids = [r["genre_id"] for r in conn.execute(
        "SELECT genre_id FROM EntryGenres WHERE entry_id = ?", (entry_id,))]
    return render_form(conn, dict(entry), genre_ids, [], is_new=False, entry_id=entry_id)


@app.route("/entries/<int:entry_id>/delete", methods=["POST"])
def entry_delete(entry_id):
    """Delete an entry. Its EntryGenres rows are removed by ON DELETE CASCADE."""
    conn = db.get_db()
    entry = conn.execute("SELECT title FROM Entries WHERE entry_id = ?", (entry_id,)).fetchone()
    if entry is None:
        abort(404)
    with conn:
        conn.execute("DELETE FROM Entries WHERE entry_id = ?", (entry_id,))
    flash(f"Deleted “{entry['title']}”.", "success")
    return redirect(safe_next(request.form.get("next")))


def safe_next(target):
    """Only follow 'next' links that stay inside this site (e.g. back to the report)."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("entries")


def render_form(conn, entry, genre_ids, errors, is_new, entry_id=None):
    return render_template(
        "entry_form.html",
        entry=entry, genre_ids=[int(g) for g in genre_ids], errors=errors,
        is_new=is_new, entry_id=entry_id, lookups=get_lookups(conn),
        next_url=request.values.get("next", ""),
        PRIORITIES=PRIORITIES, RELEASE_STATUSES=RELEASE_STATUSES,
        RECOMMEND=RECOMMEND, OWNED_FORMATS=OWNED_FORMATS,
    )


def save_genres(conn, entry_id, genre_ids):
    """Replace this entry's genre links with the checked ones.

    Deleting the old set and inserting the new one is simpler (and harder to
    get wrong) than working out which genres were added or removed.
    """
    conn.execute("DELETE FROM EntryGenres WHERE entry_id = ?", (entry_id,))
    conn.executemany(
        "INSERT INTO EntryGenres (entry_id, genre_id) VALUES (?, ?)",
        [(entry_id, g) for g in genre_ids],
    )


def find_or_create(conn, table, id_col, name):
    """Return the id of the row in Creators/Series with this name, adding it if new."""
    # table/id_col are fixed strings from this file, never user input.
    conn.execute(f"INSERT INTO {table} (name) VALUES (?) ON CONFLICT (name) DO NOTHING", (name,))
    return conn.execute(f"SELECT {id_col} FROM {table} WHERE name = ?", (name,)).fetchone()[0]


def resolve_creator_and_series(conn, form, values):
    """A typed 'new' name wins over the dropdown; it is added to its lookup table."""
    new_creator = form.get("new_creator", "").strip()
    if new_creator:
        values["creator_id"] = find_or_create(conn, "Creators", "creator_id", new_creator)
    new_series = form.get("new_series", "").strip()
    if new_series:
        values["series_id"] = find_or_create(conn, "Series", "series_id", new_series)


def parse_entry_form(form):
    """Turn the submitted form into clean values for SQL.

    Returns (values, genre_ids, errors). Blank optional fields become None
    (NULL). The same rules are enforced by CHECK constraints in schema.sql;
    checking here as well lets us show friendly messages instead of raw
    database errors.
    """
    errors = []

    def text(name):
        v = form.get(name, "").strip()
        return v or None

    def integer(name, label, default=None, minimum=0):
        raw = form.get(name, "").strip()
        if raw == "":
            return default
        try:
            v = int(raw)
        except ValueError:
            errors.append(f"{label} must be a whole number.")
            return default
        if v < minimum:
            errors.append(f"{label} can't be less than {minimum}.")
        return v

    def choice(name, label, allowed):
        v = text(name)
        if v is not None and v not in allowed:
            errors.append(f"{label} must be one of: {', '.join(allowed)}.")
        return v

    def iso_date(name, label):
        v = text(name)
        if v is None:
            return None
        try:
            date.fromisoformat(v)
        except ValueError:
            errors.append(f"{label} must be a real date (YYYY-MM-DD).")
            return None
        return v

    values = {
        "title": text("title"),
        "type_id": integer("type_id", "Type", minimum=1),
        "status_id": integer("status_id", "Status", minimum=1),
        "creator_id": integer("creator_id", "Creator", minimum=1),
        "series_id": integer("series_id", "Series", minimum=1),
        "link": text("link"),
        "priority": choice("priority", "Priority", PRIORITIES),
        "release_status": choice("release_status", "Release status", RELEASE_STATUSES),
        "progress": integer("progress", "Progress", default=0),
        "total_units": integer("total_units", "Total", minimum=1),
        "latest_known": integer("latest_known", "Latest known"),
        "caught_up_date": iso_date("caught_up_date", "Caught up date"),
        "times_revisited": integer("times_revisited", "Times revisited", default=0),
        "recommend_revisit": choice("recommend_revisit", "Recommend revisit", RECOMMEND),
        "comments": text("comments"),
        "owned_format": choice("owned_format", "Owned format", OWNED_FORMATS),
        "volumes_owned": integer("volumes_owned", "Volumes owned", default=0),
        "total_volumes": integer("total_volumes", "Total volumes", minimum=1),
        "price_per_volume": None,
        "date_started": iso_date("date_started", "Date started"),
        "date_finished": iso_date("date_finished", "Date finished"),
        "rating": None,
    }

    raw = form.get("rating", "").strip()
    if raw:
        try:
            r = float(raw)
            if not 0 <= r <= 10:
                errors.append("Rating must be between 0.0 and 10.0.")
            elif round(r, 1) != r:
                errors.append("Rating can have at most one decimal place (e.g. 8.5).")
            else:
                values["rating"] = r
        except ValueError:
            errors.append("Rating must be a number.")

    raw = form.get("price_per_volume", "").strip()
    if raw:
        try:
            p = float(raw)
            if p < 0:
                errors.append("Price can't be negative.")
            values["price_per_volume"] = round(p, 2)
        except ValueError:
            errors.append("Price must be a number.")

    if not values["title"]:
        errors.append("Title is required.")
    if values["type_id"] is None:
        errors.append("Type is required.")
    if values["status_id"] is None:
        errors.append("Status is required.")

    # Rules that involve more than one field (same as the multi-column CHECKs).
    v = values
    if v["total_units"] is not None and v["progress"] > v["total_units"]:
        errors.append("Progress can't be more than the total.")
    if v["latest_known"] is not None and v["latest_known"] < v["progress"]:
        errors.append("Latest known can't be less than your progress.")
    if v["owned_format"] is None and v["volumes_owned"] > 0:
        errors.append("Choose an owned format, or set volumes owned to 0.")
    if v["owned_format"] is not None and v["volumes_owned"] == 0:
        errors.append("Enter how many volumes you own (at least 1).")
    if v["total_volumes"] is not None and v["volumes_owned"] > v["total_volumes"]:
        errors.append("Volumes owned can't be more than total volumes.")
    if v["date_started"] and v["date_finished"] and v["date_finished"] < v["date_started"]:
        errors.append("Date finished can't be before date started.")

    genre_ids = []
    for g in form.getlist("genre_ids"):
        try:
            genre_ids.append(int(g))
        except ValueError:
            pass

    return values, genre_ids, errors


# ---------------------------------------------------------------------------
# Requirement 2: filtered report
# ---------------------------------------------------------------------------
OWNED_FILTERS = {"owned": "Owned (any format)", "not_owned": "Not owned"}


def build_filters(args):
    """Build the WHERE clause from only the filters the user filled in.

    Used by both the Entries page (search / filter the list) and the Report
    page (filter + statistics), so the two always filter the same way.

    Returns (where_sql, params, chosen, errors).
      - Each filled-in filter adds one condition with a ? placeholder, and its
        value goes into params. A blank filter ("Any") adds nothing.
      - The SQL text is only ever built from the fixed strings below; user
        input only travels as parameters, so it can't change the query
        (protection against SQL injection).
    """
    conditions, params, errors = [], [], []
    chosen = {k: args.get(k, "").strip() for k in (
        "q", "type_id", "status_id", "creator_id", "series_id", "genre_id",
        "rating_min", "rating_max", "finished_from", "finished_to",
        "owned", "recommend_revisit")}

    # Text search over title, creator and series. The search text is a
    # parameter too; the % wildcards are added around it in Python.
    if chosen["q"]:
        like = f"%{chosen['q']}%"
        conditions.append("(e.title LIKE ? OR c.name LIKE ? OR sr.name LIKE ?)")
        params.extend([like, like, like])

    def int_filter(key, column, label):
        if chosen[key]:
            try:
                params.append(int(chosen[key]))
                conditions.append(f"{column} = ?")
            except ValueError:
                errors.append(f"{label}: invalid choice - ignored.")

    int_filter("type_id", "e.type_id", "Type")
    int_filter("status_id", "e.status_id", "Status")
    int_filter("creator_id", "e.creator_id", "Creator")
    int_filter("series_id", "e.series_id", "Series")

    # Genre lives in the link table. EXISTS keeps one row per entry
    # (a JOIN would repeat an entry once per matching genre).
    if chosen["genre_id"]:
        try:
            params.append(int(chosen["genre_id"]))
            conditions.append(
                "EXISTS (SELECT 1 FROM EntryGenres eg "
                "WHERE eg.entry_id = e.entry_id AND eg.genre_id = ?)")
        except ValueError:
            errors.append("Ignored an invalid genre.")

    for key, op, label in (("rating_min", ">=", "Minimum rating"),
                           ("rating_max", "<=", "Maximum rating")):
        if chosen[key]:
            try:
                params.append(float(chosen[key]))
                conditions.append(f"e.rating {op} ?")
            except ValueError:
                errors.append(f"{label} must be a number - ignored.")

    for key, op, label in (("finished_from", ">=", "Finished from"),
                           ("finished_to", "<=", "Finished to")):
        if chosen[key]:
            try:
                date.fromisoformat(chosen[key])
                params.append(chosen[key])
                conditions.append(f"e.date_finished {op} ?")
            except ValueError:
                errors.append(f"{label} must be a date (YYYY-MM-DD) - ignored.")

    if chosen["owned"] == "owned":
        conditions.append("e.owned_format IS NOT NULL")
    elif chosen["owned"] == "not_owned":
        conditions.append("e.owned_format IS NULL")

    if chosen["recommend_revisit"] in RECOMMEND:
        params.append(chosen["recommend_revisit"])
        conditions.append("e.recommend_revisit = ?")

    where_sql = "WHERE " + "\n  AND ".join(conditions) if conditions else ""
    return where_sql, params, chosen, errors


# Shared FROM clause: the report, its statistics and its per-type breakdown
# all use the same joins and the same WHERE, so they always agree.
REPORT_FROM = """
FROM Entries e
JOIN MediaTypes m     ON m.type_id    = e.type_id
JOIN Statuses   s     ON s.status_id  = e.status_id
LEFT JOIN Creators c  ON c.creator_id = e.creator_id
LEFT JOIN Series   sr ON sr.series_id = e.series_id
"""


@app.route("/report")
def report():
    """Requirement 2: filter entries and show the matching rows + statistics."""
    conn = db.get_db()
    where_sql, params, chosen, errors = build_filters(request.args)
    chosen["sort"], order_sql = get_sort(request.args, default="rating_desc")

    rows_sql = f"""
SELECT e.entry_id, e.title, e.rating, e.progress, e.total_units,
       e.date_finished, e.times_revisited, e.recommend_revisit, e.owned_format,
       m.name AS type_name, m.unit_label, m.revisit_label,
       s.name AS status_name, c.name AS creator_name, sr.name AS series_name,
       (SELECT GROUP_CONCAT(g.name, ', ')
          FROM EntryGenres eg JOIN Genres g ON g.genre_id = eg.genre_id
         WHERE eg.entry_id = e.entry_id) AS genres
{REPORT_FROM}{where_sql}
ORDER BY {order_sql}
"""
    stats_sql = f"""
SELECT COUNT(*)                                                  AS n,
       COUNT(e.rating)                                           AS n_rated,
       ROUND(AVG(e.rating), 2)                                   AS avg_rating,
       SUM(CASE WHEN s.name = 'Completed' THEN 1 ELSE 0 END)     AS n_completed,
       SUM(CASE WHEN s.name IN ('In Progress', 'Caught Up') THEN 1 ELSE 0 END)
                                                                 AS n_active,
       SUM(CASE WHEN e.recommend_revisit = 'Yes' THEN 1 ELSE 0 END)
                                                                 AS n_recommend,
       SUM(e.times_revisited)                                    AS total_revisits,
       ROUND(AVG(CASE WHEN e.total_units IS NOT NULL
                      THEN 100.0 * e.progress / e.total_units END), 1)
                                                                 AS avg_completion,
       SUM(CASE WHEN e.owned_format IS NOT NULL THEN 1 ELSE 0 END)
                                                                 AS n_owned,
       ROUND(SUM(CASE WHEN e.total_volumes IS NOT NULL AND e.price_per_volume IS NOT NULL
                      THEN (e.total_volumes - e.volumes_owned) * e.price_per_volume
                      ELSE 0 END), 2)                            AS remaining_cost
{REPORT_FROM}{where_sql}
"""
    by_type_sql = f"""
SELECT m.name AS type_name, COUNT(*) AS n, ROUND(AVG(e.rating), 2) AS avg_rating
{REPORT_FROM}{where_sql}
GROUP BY m.type_id
ORDER BY n DESC, m.name
"""
    # One read transaction for all three queries, so they see the same data.
    with db.read_snapshot(conn):
        rows = conn.execute(rows_sql, params).fetchall()
        stats = conn.execute(stats_sql, params).fetchone()
        by_type = conn.execute(by_type_sql, params).fetchall()
    top_rated = sorted((r for r in rows if r["rating"] is not None),
                       key=lambda r: r["rating"], reverse=True)[:5]

    return render_template(
        "report.html", rows=rows, stats=stats, by_type=by_type, top_rated=top_rated,
        chosen=chosen, errors=errors, lookups=get_lookups(conn),
        RECOMMEND=RECOMMEND, OWNED_FILTERS=OWNED_FILTERS, SORTS=SORTS,
        sql_shown=rows_sql.strip(), params_shown=params,
        any_filter=bool(where_sql),
    )


if __name__ == "__main__":
    app.run(debug=True)
