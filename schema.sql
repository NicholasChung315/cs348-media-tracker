-- =====================================================================
-- CS348 Project - Personal Media Tracker
-- schema.sql : database design (SQLite)
--
-- 7 tables:
--   Lookups (5) : MediaTypes, Statuses, Creators, Series, Genres
--   Main    (1) : Entries
--   Link    (1) : EntryGenres  (Entries <-> Genres, many-to-many)
--
-- Notes on SQLite:
--   * No BOOLEAN or DATE types. Dates are TEXT in 'YYYY-MM-DD' format,
--     which sorts and compares correctly as text.
--   * Foreign keys are OFF by default in SQLite. The app must run
--     "PRAGMA foreign_keys = ON;" on every connection. (Also set below
--     so this file behaves correctly when run in the sqlite3 shell.)
-- =====================================================================

PRAGMA foreign_keys = ON;

-- Drop children before parents so re-running this file resets cleanly.
DROP TABLE IF EXISTS EntryGenres;
DROP TABLE IF EXISTS Entries;
DROP TABLE IF EXISTS Genres;
DROP TABLE IF EXISTS Series;
DROP TABLE IF EXISTS Creators;
DROP TABLE IF EXISTS Statuses;
DROP TABLE IF EXISTS MediaTypes;


-- ---------------------------------------------------------------------
-- LOOKUP TABLES (fill the dropdowns / checkboxes in the UI)
-- ---------------------------------------------------------------------

-- What kind of thing an entry is. Anything that differs by media type
-- is stored here once, so the app never hard-codes it:
--   unit_label    : what "progress" counts ("45 / 120 chapters",
--                   "12 / 24 episodes")
--   revisit_label : the word for going back to it ("Reread" for books,
--                   "Rewatch" for anime, "Replay" for games)
CREATE TABLE MediaTypes (
    type_id        INTEGER PRIMARY KEY,
    name           TEXT    NOT NULL UNIQUE,
    unit_label     TEXT    NOT NULL,
    revisit_label  TEXT    NOT NULL
);

-- Where I am with an entry. sort_order keeps dropdowns and reports in
-- a logical order (Plan to Start ... Dropped) instead of alphabetical.
CREATE TABLE Statuses (
    status_id   INTEGER PRIMARY KEY,
    name        TEXT    NOT NULL UNIQUE,
    sort_order  INTEGER NOT NULL UNIQUE
);

-- Author, mangaka, director, or studio.
CREATE TABLE Creators (
    creator_id  INTEGER PRIMARY KEY,
    name        TEXT    NOT NULL UNIQUE
);

-- A franchise that groups related entries
-- (e.g. the Frieren manga and the Frieren anime).
CREATE TABLE Series (
    series_id   INTEGER PRIMARY KEY,
    name        TEXT    NOT NULL UNIQUE,
    notes       TEXT                      -- e.g. 'anime S1 ends ~ch. 60'
);

CREATE TABLE Genres (
    genre_id    INTEGER PRIMARY KEY,
    name        TEXT    NOT NULL UNIQUE
);


-- ---------------------------------------------------------------------
-- MAIN TABLE: one row per title I track (Requirement 1 add/edit/delete)
-- ---------------------------------------------------------------------
CREATE TABLE Entries (
    entry_id          INTEGER PRIMARY KEY,

    -- Identity ---------------------------------------------------------
    title             TEXT    NOT NULL CHECK (length(trim(title)) > 0),
    type_id           INTEGER NOT NULL
                      REFERENCES MediaTypes(type_id) ON DELETE RESTRICT,
    creator_id        INTEGER
                      REFERENCES Creators(creator_id) ON DELETE SET NULL,
    series_id         INTEGER
                      REFERENCES Series(series_id)    ON DELETE SET NULL,
    link              TEXT,                    -- URL to read/watch

    -- Status -----------------------------------------------------------
    status_id         INTEGER NOT NULL
                      REFERENCES Statuses(status_id)  ON DELETE RESTRICT,
    priority          TEXT
                      CHECK (priority IN ('High', 'Medium', 'Low')),
    release_status    TEXT
                      CHECK (release_status IN ('Ongoing', 'Finished', 'Hiatus')),

    -- Progress ---------------------------------------------------------
    progress          INTEGER NOT NULL DEFAULT 0 CHECK (progress >= 0),
    total_units       INTEGER CHECK (total_units > 0),
    latest_known      INTEGER,                 -- latest released ch./ep. I know of
    caught_up_date    TEXT,                    -- when I last caught up

    -- Opinion ----------------------------------------------------------
    -- 0.0 to 10.0, at most one decimal place (7.3 ok, 7.35 rejected).
    rating            REAL
                      CHECK (rating BETWEEN 0.0 AND 10.0
                             AND rating = ROUND(rating, 1)),
    -- "Revisit" = reread / rewatch / replay; the word shown in the app
    -- comes from MediaTypes.revisit_label for this entry's type.
    times_revisited   INTEGER NOT NULL DEFAULT 0 CHECK (times_revisited >= 0),
    recommend_revisit TEXT
                      CHECK (recommend_revisit IN ('Yes', 'Maybe', 'No')),
    comments          TEXT,

    -- Ownership --------------------------------------------------------
    owned_format      TEXT
                      CHECK (owned_format IN ('Physical', 'Digital', 'Both')),
    volumes_owned     INTEGER NOT NULL DEFAULT 0 CHECK (volumes_owned >= 0),
    total_volumes     INTEGER CHECK (total_volumes > 0),
    price_per_volume  REAL    CHECK (price_per_volume >= 0),

    -- Dates ('YYYY-MM-DD') ---------------------------------------------
    date_started      TEXT,
    date_finished     TEXT,
    date_added        TEXT NOT NULL DEFAULT (date('now', 'localtime')),
    last_updated      TEXT NOT NULL DEFAULT (date('now', 'localtime')),

    -- Concurrency ------------------------------------------------------
    -- Bumped by 1 on every edit. An edit only succeeds if the version is
    -- still the one the user loaded, so two people editing the same entry
    -- can't silently overwrite each other (optimistic concurrency control).
    version           INTEGER NOT NULL DEFAULT 1 CHECK (version >= 1),

    -- Rules that involve more than one column --------------------------
    -- Can't be further than the total, or further than what's released.
    CHECK (total_units  IS NULL OR progress <= total_units),
    CHECK (latest_known IS NULL OR latest_known >= progress),

    -- Ownership must be consistent: not owned <=> 0 volumes.
    CHECK ((owned_format IS NULL     AND volumes_owned = 0) OR
           (owned_format IS NOT NULL AND volumes_owned > 0)),
    CHECK (total_volumes IS NULL OR volumes_owned <= total_volumes),

    -- Dates must be real 'YYYY-MM-DD' dates. date() returns NULL for a
    -- bad value like '2026-13-45' or '11/10/2026'. We compare with IS,
    -- not =, because a CHECK that evaluates to NULL counts as passing.
    CHECK (date_started   IS NULL OR date(date_started)   IS date_started),
    CHECK (date_finished  IS NULL OR date(date_finished)  IS date_finished),
    CHECK (caught_up_date IS NULL OR date(caught_up_date) IS caught_up_date),
    CHECK (date(date_added)   IS date_added),
    CHECK (date(last_updated) IS last_updated),

    -- Can't finish before starting.
    CHECK (date_started IS NULL OR date_finished IS NULL
           OR date_finished >= date_started)
);


-- ---------------------------------------------------------------------
-- LINK TABLE: Entries <-> Genres (many-to-many)
-- ---------------------------------------------------------------------
-- Deleting an entry removes its genre links automatically (CASCADE).
-- Deleting a genre that entries still use is blocked (RESTRICT).
CREATE TABLE EntryGenres (
    entry_id  INTEGER NOT NULL
              REFERENCES Entries(entry_id) ON DELETE CASCADE,
    genre_id  INTEGER NOT NULL
              REFERENCES Genres(genre_id)  ON DELETE RESTRICT,
    PRIMARY KEY (entry_id, genre_id)
);


-- ---------------------------------------------------------------------
-- INDEXES
-- ---------------------------------------------------------------------
-- SQLite already creates an index for every PRIMARY KEY and UNIQUE
-- constraint. Those automatic indexes cover:
--   * every lookup by id (e.g. loading one entry for the edit page)
--   * the dropdown queries: ORDER BY name on Genres / Creators / Series /
--     MediaTypes uses the UNIQUE(name) index, and Statuses ORDER BY
--     sort_order uses UNIQUE(sort_order)
--   * EntryGenres(entry_id, genre_id): the genre list shown for each entry
--     and the report's "has this genre" check
-- The indexes below cover the remaining frequent queries. Run
-- `python explain_indexes.py` to see which index each query uses.

-- Entries page + Report: filter by Type, or by Type AND Status
-- (e.g. the demo report "Anime, Completed"). A composite index serves
-- both, because type_id is its first column.
CREATE INDEX idx_entries_type_status ON Entries(type_id, status_id);

-- Entries page + Report: filter by Status alone (also the Home page
-- status links). The composite index above can't help here because
-- status_id isn't its first column.
CREATE INDEX idx_entries_status ON Entries(status_id);

-- Report: "Finished from / to" date range (the year-in-review report),
-- and the "Finished (newest / oldest)" sort.
CREATE INDEX idx_entries_date_finished ON Entries(date_finished);

-- Entries page + Report: Creator and Series filters. These are also the
-- foreign keys with ON DELETE SET NULL: without an index, deleting a
-- creator or series would scan every entry to find the ones to clear.
CREATE INDEX idx_entries_creator ON Entries(creator_id);
CREATE INDEX idx_entries_series  ON Entries(series_id);

-- Entries page: default sort "Recently updated" (newest first).
CREATE INDEX idx_entries_last_updated ON Entries(last_updated, entry_id);

-- EntryGenres: the primary key starts with entry_id, so it can't find
-- rows by genre. This index serves "all entries with genre X" and the
-- ON DELETE RESTRICT check when someone tries to delete a genre.
CREATE INDEX idx_entrygenres_genre ON EntryGenres(genre_id);

