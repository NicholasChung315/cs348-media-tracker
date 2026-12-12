"""Database helpers for the Personal Media Tracker.

One SQLite connection is opened per request and closed when the request ends.

Settings on every connection:
  * foreign_keys = ON: SQLite leaves foreign keys OFF by default, so without
    this the FOREIGN KEY rules in schema.sql would not be enforced.
  * isolation_level = "IMMEDIATE": every write transaction starts with
    BEGIN IMMEDIATE, which takes SQLite's write lock at the start instead of
    halfway through. Two users saving at the same moment are then simply
    queued one after the other, rather than one failing with "database is
    locked" after it has already read data.
  * timeout = 5: a request that has to wait for that lock waits up to 5
    seconds before giving up.
  * journal_mode = WAL: readers never block the writer and the writer never
    blocks readers, so browsing and reports keep working while someone saves.

SQLite transactions are always SERIALIZABLE (its strictest isolation level):
only one write transaction runs at a time, and a read transaction sees one
consistent snapshot of the database.
"""
import os
import sqlite3
from contextlib import contextmanager

import click
from flask import current_app, g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "media.db")
SCHEMA_FILE = os.path.join(BASE_DIR, "schema.sql")
SEED_FILE = os.path.join(BASE_DIR, "seed.sql")


def connect(path):
    """Open a connection with the settings described at the top of this file."""
    conn = sqlite3.connect(path, timeout=5, isolation_level="IMMEDIATE")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def get_db():
    """Return this request's connection, opening it on first use."""
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(exception=None):
    """Close the connection at the end of the request (registered as teardown)."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


@contextmanager
def read_snapshot(conn):
    """Run several SELECTs inside one read transaction.

    The report runs three queries (rows, statistics, by-type). Inside one
    transaction they all see the same snapshot, so a save that happens
    between them can't make the statistics disagree with the list.
    """
    conn.execute("BEGIN DEFERRED")
    try:
        yield conn
    finally:
        conn.commit()   # ends the read transaction (nothing was written)


def init_db(path):
    """Rebuild the database from scratch: schema.sql, then seed.sql."""
    conn = sqlite3.connect(path)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        with open(SCHEMA_FILE, encoding="utf-8") as f:
            conn.executescript(f.read())
        with open(SEED_FILE, encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()
    finally:
        conn.close()


@click.command("init-db")
def init_db_command():
    """flask --app app init-db : reset the database to the sample data."""
    init_db(current_app.config["DATABASE"])
    click.echo("Database rebuilt from schema.sql + seed.sql.")


def init_app(app):
    """Hook the helpers above into the Flask app."""
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    # First run: create the database automatically if it doesn't exist yet.
    if not os.path.exists(app.config["DATABASE"]):
        init_db(app.config["DATABASE"])
