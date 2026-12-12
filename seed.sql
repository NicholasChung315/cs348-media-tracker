-- =====================================================================
-- CS348 Project - Personal Media Tracker
-- seed.sql : sample data. Run AFTER schema.sql.
--
-- Order matters: lookup tables first, then Entries (which point to the
-- lookups through foreign keys), then EntryGenres (which points to both).
-- IDs are given explicitly so the file is easy to read and the links
-- between tables are visible.
-- =====================================================================

PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

-- ---------------------------------------------------------------------
-- Lookup tables
-- ---------------------------------------------------------------------
INSERT INTO MediaTypes (type_id, name, unit_label, revisit_label) VALUES
    (1, 'Manga', 'chapters', 'Reread'),
    (2, 'Manhwa', 'chapters', 'Reread'),
    (3, 'Light Novel', 'volumes', 'Reread'),
    (4, 'Web Novel', 'chapters', 'Reread'),
    (5, 'Book', 'pages', 'Reread'),
    (6, 'Anime', 'episodes', 'Rewatch'),
    (7, 'TV Show', 'episodes', 'Rewatch'),
    (8, 'Movie', 'minutes', 'Rewatch'),
    (9, 'Game', 'hours', 'Replay');

INSERT INTO Statuses (status_id, name, sort_order) VALUES
    (1, 'Plan to Start', 1),
    (2, 'In Progress', 2),
    (3, 'Caught Up', 3),
    (4, 'On Hold', 4),
    (5, 'Completed', 5),
    (6, 'Dropped', 6);

INSERT INTO Genres (genre_id, name) VALUES
    (1, 'Action'),
    (2, 'Adventure'),
    (3, 'Comedy'),
    (4, 'Drama'),
    (5, 'Fantasy'),
    (6, 'Horror'),
    (7, 'Mystery'),
    (8, 'Psychological'),
    (9, 'Romance'),
    (10, 'Sci-Fi'),
    (11, 'Slice of Life'),
    (12, 'Sports');

INSERT INTO Creators (creator_id, name) VALUES
    (1, 'Madhouse'),
    (2, 'Cuttlefish That Loves Diving'),
    (3, 'Bones'),
    (4, 'Shin Noah'),
    (5, 'Jee Gab Song'),
    (6, 'FromSoftware'),
    (7, 'B.CMAY Pictures'),
    (8, 'OLM'),
    (9, 'Sunrise'),
    (10, 'SIU'),
    (11, 'Chugong'),
    (12, 'Intelligent Systems'),
    (13, 'Atlus'),
    (14, 'Grinding Gear Games'),
    (15, 'Christopher Paolini'),
    (16, 'Muneyuki Kaneshiro'),
    (17, 'DreamWorks Animation'),
    (18, 'Gordon Ramsay');

INSERT INTO Series (series_id, name, notes) VALUES
    (1, 'Frieren', 'Anime S1 = 28 eps, S2 = 10 eps'),
    (2, 'LOTM', 'Anime S1 covers volume 1 of the novel'),
    (3, 'Hunter x Hunter', NULL),
    (4, 'Fullmetal Alchemist', NULL),
    (5, 'SSS-Class Suicide Hunter', NULL),
    (6, 'The Novel''s Extra', NULL),
    (7, 'Elden Ring', NULL),
    (8, 'The Apothecary Diaries', NULL),
    (9, 'Code Geass', NULL),
    (10, 'Tower of God', NULL),
    (11, 'Solo Leveling', NULL),
    (12, 'Fire Emblem', NULL),
    (13, 'Persona', NULL),
    (14, 'Path of Exile', NULL),
    (15, 'Inheritance Cycle', NULL),
    (16, 'Blue Lock', NULL),
    (17, 'Puss in Boots', NULL),
    (18, 'Kitchen Nightmares', NULL);

-- ---------------------------------------------------------------------
-- Entries (main table)
-- date_added = when I started it; last_updated = most recent date known.
-- ---------------------------------------------------------------------
-- 1. Frieren: Beyond Journey's End (Season 1)
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (1, 'Frieren: Beyond Journey''s End (Season 1)', 6, 1, 1, NULL, 5, NULL, 'Finished', 28, 28, NULL, NULL, 9.5, 0, NULL, NULL, NULL, 0, NULL, NULL, '2025-12-20', '2026-01-10', '2025-12-20', '2026-01-10');
-- 2. Lord of Mysteries
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (2, 'Lord of Mysteries', 4, 2, 2, NULL, 5, NULL, 'Finished', 1432, NULL, NULL, NULL, 10.0, 0, NULL, NULL, NULL, 0, NULL, NULL, '2024-11-01', '2025-06-30', '2024-11-01', '2025-06-30');
-- 3. Frieren: Beyond Journey's End (Season 2)
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (3, 'Frieren: Beyond Journey''s End (Season 2)', 6, 1, 1, NULL, 5, NULL, 'Finished', 10, 10, NULL, NULL, 9.2, 0, NULL, NULL, NULL, 0, NULL, NULL, '2026-03-28', '2026-04-02', '2026-03-28', '2026-04-02');
-- 4. Hunter x Hunter (2011)
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (4, 'Hunter x Hunter (2011)', 6, 1, 3, NULL, 5, NULL, 'Finished', 148, 148, NULL, NULL, 10.0, 0, NULL, NULL, NULL, 0, NULL, NULL, '2026-05-01', '2026-06-15', '2026-05-01', '2026-06-15');
-- 5. Fullmetal Alchemist: Brotherhood
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (5, 'Fullmetal Alchemist: Brotherhood', 6, 3, 4, NULL, 5, NULL, 'Finished', 64, 64, NULL, NULL, 8.9, 0, NULL, NULL, NULL, 0, NULL, NULL, '2025-02-10', '2025-03-15', '2025-02-10', '2025-03-15');
-- 6. SSS-Class Suicide Hunter
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (6, 'SSS-Class Suicide Hunter', 2, 4, 5, NULL, 3, NULL, 'Ongoing', 158, NULL, 158, '2026-11-07', 9.9, 0, NULL, 'Also published in English as SSS-Class Revival Hunter', NULL, 0, NULL, NULL, '2025-04-01', NULL, '2025-04-01', '2026-11-07');
-- 7. The Novel's Extra
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (7, 'The Novel''s Extra', 4, 5, 6, NULL, 5, NULL, 'Finished', 479, 479, NULL, NULL, 8.5, 0, NULL, 'Prologue + 378 main chapters + 100 side-story chapters', NULL, 0, NULL, NULL, '2025-03-20', '2025-05-12', '2025-03-20', '2025-05-12');
-- 8. Elden Ring
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (8, 'Elden Ring', 9, 6, 7, NULL, 5, NULL, 'Finished', 0, NULL, NULL, NULL, 10.0, 2, 'Yes', NULL, NULL, 0, NULL, NULL, '2025-07-01', '2025-08-30', '2025-07-01', '2025-08-30');
-- 9. Lord of Mysteries (Season 1)
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (9, 'Lord of Mysteries (Season 1)', 6, 7, 2, NULL, 5, NULL, 'Finished', 13, 13, NULL, NULL, 10.0, 0, NULL, NULL, NULL, 0, NULL, NULL, '2026-02-10', '2026-02-20', '2026-02-10', '2026-02-20');
-- 10. The Apothecary Diaries (Season 1)
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (10, 'The Apothecary Diaries (Season 1)', 6, 8, 8, NULL, 5, NULL, 'Finished', 24, 24, NULL, NULL, 9.5, 0, NULL, NULL, NULL, 0, NULL, NULL, '2025-11-01', '2025-11-20', '2025-11-01', '2025-11-20');
-- 11. The Apothecary Diaries (Season 2)
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (11, 'The Apothecary Diaries (Season 2)', 6, 8, 8, NULL, 5, NULL, 'Finished', 24, 24, NULL, NULL, 9.4, 0, NULL, NULL, NULL, 0, NULL, NULL, '2026-01-05', '2026-01-25', '2026-01-05', '2026-01-25');
-- 12. The Apothecary Diaries (Season 3)
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (12, 'The Apothecary Diaries (Season 3)', 6, 8, 8, NULL, 1, NULL, 'Ongoing', 0, 24, NULL, NULL, NULL, 0, NULL, 'Airing now: part 1 from Oct 2026, part 2 in Apr 2027', NULL, 0, NULL, NULL, NULL, NULL, '2026-11-01', '2026-11-01');
-- 13. Code Geass: Lelouch of the Rebellion
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (13, 'Code Geass: Lelouch of the Rebellion', 6, 9, 9, NULL, 5, NULL, 'Finished', 25, 25, NULL, NULL, 7.5, 0, NULL, NULL, NULL, 0, NULL, NULL, '2026-06-28', '2026-07-10', '2026-06-28', '2026-07-10');
-- 14. Code Geass: Lelouch of the Rebellion R2
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (14, 'Code Geass: Lelouch of the Rebellion R2', 6, 9, 9, NULL, 5, NULL, 'Finished', 25, 25, NULL, NULL, 9.0, 0, NULL, NULL, NULL, 0, NULL, NULL, '2026-07-12', '2026-07-24', '2026-07-12', '2026-07-24');
-- 15. Tower of God
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (15, 'Tower of God', 2, 10, 10, NULL, 3, NULL, 'Hiatus', 652, NULL, 652, '2026-02-20', 9.5, 0, NULL, 'Ch. 652 = Season 3 finale; on hiatus since Feb 2026', NULL, 0, NULL, NULL, '2024-08-01', NULL, '2024-08-01', '2026-02-20');
-- 16. Solo Leveling
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (16, 'Solo Leveling', 2, 11, 11, NULL, 5, NULL, 'Finished', 200, 200, NULL, NULL, 7.5, 0, NULL, '179 main chapters + side story', NULL, 0, NULL, NULL, '2025-01-05', '2025-02-14', '2025-01-05', '2025-02-14');
-- 17. Fire Emblem: Three Houses
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (17, 'Fire Emblem: Three Houses', 9, 12, 12, NULL, 2, NULL, 'Finished', 0, NULL, NULL, NULL, 9.0, 0, NULL, NULL, NULL, 0, NULL, NULL, '2026-08-25', NULL, '2026-08-25', '2026-08-25');
-- 18. Fire Emblem: Fortune's Weave
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (18, 'Fire Emblem: Fortune''s Weave', 9, 12, 12, NULL, 1, 'High', 'Finished', 0, NULL, NULL, NULL, NULL, 0, NULL, 'Released Sep 17, 2026 (Switch 2)', NULL, 0, NULL, NULL, NULL, NULL, '2026-11-01', '2026-11-01');
-- 19. Persona 3 Reload
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (19, 'Persona 3 Reload', 9, 13, 13, NULL, 4, NULL, 'Finished', 0, NULL, NULL, NULL, 9.7, 0, NULL, NULL, NULL, 0, NULL, NULL, '2026-03-05', NULL, '2026-03-05', '2026-03-05');
-- 20. Path of Exile 2
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (20, 'Path of Exile 2', 9, 14, 14, NULL, 6, NULL, 'Ongoing', 0, NULL, NULL, NULL, 6.0, 0, NULL, 'Still in early access', NULL, 0, NULL, NULL, '2025-01-10', NULL, '2025-01-10', '2025-01-10');
-- 21. Eragon
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (21, 'Eragon', 5, 15, 15, NULL, 5, NULL, 'Finished', 503, 503, NULL, NULL, 8.5, 0, NULL, 'Book 1 of 4', 'Physical', 1, 1, 9.99, '2025-06-01', '2025-07-10', '2025-06-01', '2025-07-10');
-- 22. Eldest
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (22, 'Eldest', 5, 15, 15, NULL, 5, NULL, 'Finished', 668, 668, NULL, NULL, 9.2, 0, NULL, 'Book 2 of 4', 'Physical', 1, 1, 9.99, '2025-07-15', '2025-09-05', '2025-07-15', '2025-09-05');
-- 23. Blue Lock
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (23, 'Blue Lock', 1, 16, 16, NULL, 3, NULL, 'Ongoing', 387, NULL, 387, '2026-11-01', 9.2, 0, NULL, NULL, NULL, 0, NULL, NULL, '2024-05-01', NULL, '2024-05-01', '2026-11-01');
-- 24. Puss in Boots: The Last Wish
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (24, 'Puss in Boots: The Last Wish', 8, 17, 17, NULL, 5, NULL, 'Finished', 102, 102, NULL, NULL, 9.0, 0, NULL, NULL, NULL, 0, NULL, NULL, '2026-08-14', '2026-08-14', '2026-08-14', '2026-08-14');
-- 25. Kitchen Nightmares
INSERT INTO Entries (entry_id, title, type_id, creator_id, series_id, link, status_id, priority, release_status, progress, total_units, latest_known, caught_up_date, rating, times_revisited, recommend_revisit, comments, owned_format, volumes_owned, total_volumes, price_per_volume, date_started, date_finished, date_added, last_updated)
VALUES (25, 'Kitchen Nightmares', 7, 18, 18, NULL, 6, NULL, 'Ongoing', 5, NULL, NULL, NULL, NULL, 0, NULL, 'Dropped after 5 episodes', NULL, 0, NULL, NULL, '2026-05-20', NULL, '2026-05-20', '2026-05-20');

-- ---------------------------------------------------------------------
-- EntryGenres (many-to-many links)
-- ---------------------------------------------------------------------
INSERT INTO EntryGenres (entry_id, genre_id) VALUES
    (1, 5),
    (1, 2),
    (1, 4),
    (2, 7),
    (2, 6),
    (2, 5),
    (2, 1),
    (2, 2),
    (3, 5),
    (3, 2),
    (3, 4),
    (4, 1),
    (4, 2),
    (4, 5),
    (5, 1),
    (5, 2),
    (5, 5),
    (6, 1),
    (6, 5),
    (7, 1),
    (7, 5),
    (7, 2),
    (8, 1),
    (8, 5),
    (8, 2),
    (9, 7),
    (9, 5),
    (9, 6),
    (10, 7),
    (10, 4),
    (10, 9),
    (11, 7),
    (11, 4),
    (11, 9),
    (12, 7),
    (12, 4),
    (12, 9),
    (13, 10),
    (13, 1),
    (13, 4),
    (14, 10),
    (14, 1),
    (14, 4),
    (15, 1),
    (15, 5),
    (15, 7),
    (16, 1),
    (16, 5),
    (16, 2),
    (17, 5),
    (17, 4),
    (18, 5),
    (18, 4),
    (19, 8),
    (19, 7),
    (19, 4),
    (20, 1),
    (20, 5),
    (21, 5),
    (21, 2),
    (22, 5),
    (22, 2),
    (23, 12),
    (23, 1),
    (23, 4),
    (24, 2),
    (24, 3),
    (24, 1);

COMMIT;
