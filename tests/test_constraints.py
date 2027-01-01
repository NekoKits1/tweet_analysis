# tests/test_constraints.py
# Owner: Audrey (issue #6, test of the constraints) · Checked by: Nancy
# Brief 2.2: try to insert bad data and show that SQLite refuses it:
#   a tweet replying to itself, the same hashtag twice on a tweet.
# Print the SQLite error message for each one.


import sqlite3
from database import create_database


def try_insert(conn, description, sql, values):
    """Try one INSERT and print whether SQLite accepts or refuses it."""
    print(f"  Insert : {description}")
    try:
        conn.execute(sql, values)
        print("  SQLite : ACCEPTED")
        return True
    except sqlite3.IntegrityError as error:
        print(f"  SQLite : REFUSED ({error})")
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
    conn.execute("INSERT INTO contain (tweet_id, hashtag_id) VALUES ('A1', 1)")
    print("Starting data: user u1, tweets A1 and A2, hashtag #sql linked to A1")

    print("\nTest 1 - a tweet cannot reply to itself")
    ok1 = not try_insert(conn, "tweet A3 replying to A3",
        "INSERT INTO tweets VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("A3", "u1", "2026-03-01 11:00:00", "Reply to myself", 0, 0, "A3"))

    print("\nTest 2 - the same hashtag cannot be linked twice to the same tweet")
    ok2 = not try_insert(conn, "#sql linked a second time to A1",
        "INSERT INTO contain (tweet_id, hashtag_id) VALUES (?, ?)", ("A1", 1))

    print("\nTest 3 - different tweets may share a hashtag")
    ok3 = try_insert(conn, "#sql linked to A2",
        "INSERT INTO contain (tweet_id, hashtag_id) VALUES (?, ?)", ("A2", 1))

    print("\nTest 4 - foreign keys are enabled (2.1)")
    ok4 = not try_insert(conn, "tweet A4 replying to Z999, which does not exist",
        "INSERT INTO tweets VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("A4", "u1", "2026-03-01 12:00:00", "Reply to nothing", 0, 0, "Z999"))

    conn.close()
    results = [ok1, ok2, ok3, ok4]
    print(f"\nSummary: {sum(results)}/{len(results)} tests passed")


if __name__ == "__main__":
    test_constraints()