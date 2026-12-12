"""Side-by-side demo: an UNSAFE query (string formatting) vs the app's SAFE
query (placeholders), given the same malicious search text.

Run from the project folder:   python sql_injection_demo.py

It works on an in-memory COPY of media.db, so your real data is never touched.
"""
import sqlite3

import db

ATTACK = "' OR '1'='1"


def copy_of_database():
    """Copy media.db into memory so nothing we do here affects the real file."""
    source = sqlite3.connect(db.DATABASE)
    memory = sqlite3.connect(":memory:")
    source.backup(memory)
    source.close()
    return memory


def unsafe_search(conn, text):
    # WRONG: the user's text is pasted straight into the SQL string.
    sql = f"SELECT title FROM Entries WHERE title = '{text}'"
    print("  SQL sent to SQLite:", sql)
    return conn.execute(sql).fetchall()


def safe_search(conn, text):
    # RIGHT (what app.py does): the SQL has a ? and the text is sent separately.
    sql = "SELECT title FROM Entries WHERE title = ?"
    print("  SQL sent to SQLite:", sql)
    print("  Parameter sent separately:", repr(text))
    return conn.execute(sql, (text,)).fetchall()


def main():
    conn = copy_of_database()
    total = conn.execute("SELECT COUNT(*) FROM Entries").fetchone()[0]
    print(f"Database has {total} entries. Searching for the title: {ATTACK!r}\n")

    print("1) UNSAFE version (string formatting):")
    rows = unsafe_search(conn, ATTACK)
    print(f"  -> returned {len(rows)} rows  <-- the attack worked: "
          "OR '1'='1' is always true, so every row matched\n")

    print("2) SAFE version (placeholder, as used throughout app.py):")
    rows = safe_search(conn, ATTACK)
    print(f"  -> returned {len(rows)} rows  <-- treated as plain text: "
          "no entry is literally titled that\n")

    print("Same input, different result: with a placeholder, SQLite never reads "
          "the user's text as SQL.")
    conn.close()


if __name__ == "__main__":
    main()
