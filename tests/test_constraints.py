# tests/test_constraints.py
# Owner: Audrey (issue #6, test of the constraints) · Checked by: Nancy
# Brief 2.2: try to insert bad data and show that SQLite refuses it:
#   a tweet replying to itself, the same hashtag twice on a tweet.
# Print the SQLite error message for each one.
# Works on a copy of the real data, in memory: twitter.db is never changed.
# Run from the repo root:  python -m tests.test_constraints

import io
import sqlite3
from contextlib import redirect_stdout

from cleaning import clean_data
from database import create_database, import_data


def load_real_data():
    """Build the real database (cleaned CSV) in memory, without printing the import."""
    with redirect_stdout(io.StringIO()):
        rows, conflicts = clean_data("data/Twitter_Data.csv")
        conn = create_database(":memory:")
        import_data(conn, rows)
    return conn


def run_test(conn, sql, values):
    """Run one statement. Return ("ACCEPTED", "") or ("REFUSED", SQLite's message)."""
    try:
        conn.execute(sql, values)
        return "ACCEPTED", ""
    except sqlite3.IntegrityError as error:
        return "REFUSED", str(error)


def test_constraints():
    conn = load_real_data()

    # Pick real rows from the data
    tweet, hashtag_id = conn.execute(
        "SELECT tweet_id, hashtag_id FROM contain ORDER BY tweet_id LIMIT 1"
    ).fetchone()
    tag = conn.execute(
        "SELECT tag FROM hashtags WHERE hashtag_id = ?", (hashtag_id,)
    ).fetchone()[0]
    other_tweet = conn.execute(
        """SELECT tweet_id FROM tweets
           WHERE tweet_id NOT IN (SELECT tweet_id FROM contain WHERE hashtag_id = ?)
           ORDER BY tweet_id LIMIT 1""",
        (hashtag_id,)
    ).fetchone()[0]
    missing_tweet = "T9999"   # no tweet has this ID

    # One line per test: (what we try, SQL, values, expected result)
    tests = [
        (f"{tweet} replies to itself",
         "UPDATE tweets SET reply_to = tweet_id WHERE tweet_id = ?",
         (tweet,), "REFUSED"),
        (f"#{tag} linked a second time to {tweet}",
         "INSERT INTO contain (tweet_id, hashtag_id) VALUES (?, ?)",
         (tweet, hashtag_id), "REFUSED"),
        (f"#{tag} linked to another tweet, {other_tweet}",
         "INSERT INTO contain (tweet_id, hashtag_id) VALUES (?, ?)",
         (other_tweet, hashtag_id), "ACCEPTED"),
        (f"{other_tweet} replies to {missing_tweet}, which does not exist",
         "UPDATE tweets SET reply_to = ? WHERE tweet_id = ?",
         (missing_tweet, other_tweet), "REFUSED"),
    ]

    passed = 0
    failed = 0
    for number, (description, sql, values, expected) in enumerate(tests, start=1):
        result, message = run_test(conn, sql, values)
        if result == expected:
            passed += 1
            status = "PASS"
        else:
            failed += 1
            status = "FAIL"
        print(f"Test {number}: {status}  {description}  (expected {expected}, got {result})")
        if message:
            print(f"        SQLite: {message}")

    conn.close()
    print(f"\nPassed: {passed}   Failed: {failed}")
    print(f"Summary: {passed}/{len(tests)} tests passed")


if __name__ == "__main__":
    test_constraints()
