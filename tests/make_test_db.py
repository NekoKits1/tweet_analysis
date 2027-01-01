# tests/make_test_db.py
# Owner: Nancy (issue #8, test of check_integrity) · Checked by: Audrey
# Brief 2.4: build test_integrity.db with planted problems, one or more of each kind.
# Create it WITHOUT the hashtag constraint and with foreign keys OFF,
#   otherwise SQLite refuses the planted problems (team doc, section 5).


import sqlite3
import os


def make_test_db(db_path="test_integrity.db"):
    """Create a test database with planted integrity problems."""

    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)

    # Foreign keys OFF so we can plant problems
    conn.execute("PRAGMA foreign_keys = OFF")

    # Same tables as tables.sql, but without the pair key on contain and without
    # the CHECK on reply_to, and foreign keys are OFF: the planted problems can go in
    conn.executescript("""
        CREATE TABLE users (
            username TEXT PRIMARY KEY
        );

        CREATE TABLE tweets (
            tweet_id   TEXT PRIMARY KEY,
            username   TEXT NOT NULL,
            created_at TEXT NOT NULL,
            text       TEXT NOT NULL,
            likes      INTEGER DEFAULT 0,
            retweets   INTEGER DEFAULT 0,
            reply_to   TEXT
        );

        CREATE TABLE hashtags (
            hashtag_id INTEGER PRIMARY KEY AUTOINCREMENT,
            tag        TEXT NOT NULL UNIQUE
        );

        
        CREATE TABLE contain (
            tweet_id   TEXT    NOT NULL,
            hashtag_id INTEGER NOT NULL
        );

        CREATE TABLE mention (
            tweet_id TEXT NOT NULL,
            username TEXT NOT NULL,
            PRIMARY KEY (tweet_id, username)
        );
    """)

    # --- Clean data (no problems) ---
    conn.execute("INSERT INTO users VALUES ('alice')")
    conn.execute("INSERT INTO users VALUES ('bob')")

    conn.execute("""INSERT INTO tweets VALUES
        ('T1', 'alice', '2026-03-01 10:00:00', 'Hello world #python', 5, 2, NULL)""")
    conn.execute("""INSERT INTO tweets VALUES
        ('T2', 'bob', '2026-03-01 11:00:00', 'Nice post!', 3, 1, 'T1')""")

    conn.execute("INSERT INTO hashtags VALUES (1, 'python')")
    conn.execute("INSERT INTO contain VALUES ('T1', 1)")

    # --- Problem 1: author_without_account ---
    # 'ghost' is not in users table
    conn.execute("""INSERT INTO tweets VALUES
        ('T3', 'ghost', '2026-03-01 12:00:00', 'I have no account', 0, 0, NULL)""")

    # --- Problem 2: reply_to_missing_tweet ---
    # T4 replies to 'T999' which does not exist
    conn.execute("""INSERT INTO tweets VALUES
        ('T4', 'alice', '2026-03-01 13:00:00', 'Replying to nothing', 1, 0, 'T999')""")

    # --- Problem 3: reply_before_parent ---
    # T5 replies to T2, but T5's date is BEFORE T2's date
    conn.execute("""INSERT INTO tweets VALUES
        ('T5', 'bob', '2026-03-01 09:00:00', 'Time travel reply', 2, 0, 'T2')""")

    # --- Problem 4: negative_likes_or_retweets ---
    conn.execute("""INSERT INTO tweets VALUES
        ('T6', 'alice', '2026-03-01 14:00:00', 'Negative likes', -3, 0, NULL)""")
    conn.execute("""INSERT INTO tweets VALUES
        ('T7', 'bob', '2026-03-01 15:00:00', 'Negative retweets', 0, -1, NULL)""")

    # --- Problem 5: same_hashtag_twice ---
    # T1 already has hashtag 1 (python), we add it again
    conn.execute("INSERT INTO contain VALUES ('T1', 1)")

    conn.commit()

    # Summary
    print(f"Test database created: {db_path}")
    print("Planted problems:")
    print("  1. author_without_account: T3 (ghost)")
    print("  2. reply_to_missing_tweet: T4 (replies to T999)")
    print("  3. reply_before_parent: T5 (before T2)")
    print("  4. negative_likes_or_retweets: T6 (-3 likes), T7 (-1 retweets)")
    print("  5. same_hashtag_twice: T1 has #python twice")

    return conn


if __name__ == "__main__":
    conn = make_test_db()
    conn.close()