# tests/test_constraints.py
# Owner: Audrey (issue #6, test of the constraints) · Checked by: Nancy
# Brief 2.2: try to insert bad data and show that SQLite refuses it:
#   a tweet replying to itself, the same hashtag twice on a tweet.
# Print the SQLite error message for each one.


import sqlite3
from database import create_database


def try_insert(conn, description, sql, values):
    """Try one INSERT and print whether SQLite accepts or refuses it."""
    try:
        conn.execute(sql, values)
        print(f"ACCEPTED  {description}")
        return True
    except sqlite3.IntegrityError as error:
        print(f"REFUSED   {description}")
        print(f"          SQLite says: {error}")
        return False


def test_constraints():
    """Insert valid data, then bad data, and show what SQLite accepts or refuses."""
    conn = create_database(":memory:")

    # Valid starting data: one user, two tweets, one hashtag
    conn.execute("INSERT INTO users (username) VALUES ('u1')")
    conn.execute("INSERT INTO tweets (tweet_id, username, created_at, text, likes, retweets) "
                 "VALUES ('A1', 'u1', '2026-03-01 09:00:00', 'First #sql', 0, 0)")
    conn.execute("INSERT INTO tweets (tweet_id, username, created_at, text, likes, retweets) "
                 "VALUES ('A2', 'u1', '2026-03-01 10:00:00', 'Second #sql', 0, 0)")
    conn.execute("INSERT INTO hashtags (hashtag_id, tag) VALUES (1, 'sql')")
    conn.execute("INSERT INTO tweet_hashtags (tweet_id, hashtag_id) VALUES ('A1', 1)")

    print("Rule 1: a tweet cannot reply to itself")
    ok1 = not try_insert(conn, "A3 replying to A3",
        "INSERT INTO tweets VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("A3", "u1", "2026-03-01 11:00:00", "Reply to myself", 0, 0, "A3"))

    print("\nRule 2: the same hashtag cannot be linked twice to the same tweet")
    ok2 = not try_insert(conn, "#sql linked a second time to A1",
        "INSERT INTO tweet_hashtags (tweet_id, hashtag_id) VALUES (?, ?)", ("A1", 1))

    print("\nRule 2 (other half): different tweets may share a hashtag")
    ok3 = try_insert(conn, "#sql linked to A2",
        "INSERT INTO tweet_hashtags (tweet_id, hashtag_id) VALUES (?, ?)", ("A2", 1))

    print("\nForeign keys are enabled (2.1)")
    ok4 = not try_insert(conn, "A4 replying to a missing tweet",
        "INSERT INTO tweets VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("A4", "u1", "2026-03-01 12:00:00", "Reply to nothing", 0, 0, "Z999"))

    conn.close()
    print("\nAll tests passed" if ok1 and ok2 and ok3 and ok4 else "\nA TEST FAILED")


if __name__ == "__main__":
    test_constraints()
