# database.py
# Owner: Nancy (issues #5, #6 and #7) · Checked by: Audrey
# Brief 2.1: create twitter.db from tables.sql, with PRAGMA foreign_keys = ON.
# Brief 2.3: import the cleaned rows with executemany(), whatever the CSV order
#   (287 replies come before their parent in the CSV).
# Shared names: create_database(db_path) -> conn, import_data(conn, rows)
# Uses: clean_data (cleaning.py), extract_tags (extraction.py)

import sqlite3

def create_database(db_path):
    """Create twitter.db and run tables.sql."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")

    with open("tables.sql", encoding="utf-8") as f:
        conn.executescript(f.read())

    print(f"Database created: {db_path}")
    return conn


def import_data(conn, rows):
    """Import cleaned rows into the database."""

    # 1. Extract unique usernames
    usernames = set()
    for r in rows:
        usernames.add(r["username"])
    conn.executemany(
        "INSERT OR IGNORE INTO users (username) VALUES (?)",
        [(u,) for u in usernames]
    )

    # 2. Insert tweets WITHOUT reply_to (to avoid ordering issues)
    conn.executemany(
        """INSERT INTO tweets (tweet_id, username, created_at, text, likes, retweets)
           VALUES (?, ?, ?, ?, ?, ?)""",
        [(r["tweet_id"], r["username"], r["created_at"],
          r["text"], int(r["likes"]), int(r["retweets"])) for r in rows]
    )

    # 3. Update reply_to now that all tweets exist
    replies = [(r["reply_to"], r["tweet_id"]) for r in rows if r["reply_to"]]
    conn.executemany(
        "UPDATE tweets SET reply_to = ? WHERE tweet_id = ?",
        replies
    )

    # 4. Extract and insert hashtags and mentions
    from extraction import extract_tags
    for r in rows:
        hashtags, mentions_list = extract_tags(r["text"])

        for tag in hashtags:
            conn.execute(
                "INSERT OR IGNORE INTO hashtags (tag) VALUES (?)", (tag,)
            )
            hashtag_id = conn.execute(
                "SELECT hashtag_id FROM hashtags WHERE tag = ?", (tag,)
            ).fetchone()[0]
            conn.execute(
                "INSERT OR IGNORE INTO tweet_hashtags (tweet_id, hashtag_id) VALUES (?, ?)",
                (r["tweet_id"], hashtag_id)
            )

        for mentioned_user in mentions_list:
            conn.execute(
                "INSERT OR IGNORE INTO mentions (tweet_id, username) VALUES (?, ?)",
                (r["tweet_id"], mentioned_user)
            )

    conn.commit()

    # 5. Summary
    counts = {}
    for table in ["users", "tweets", "hashtags", "tweet_hashtags", "mentions"]:
        n = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        counts[table] = n
        print(f"{table}: {n} rows")

    print(f"\nIncluding {len(replies)} replies")
    return counts