# integrity.py
# Owner: Audrey (issue #8) · Checked by: Nancy (tests/make_test_db.py)
# Brief 2.4: SQL queries that find, for each problem, the count and the tweet IDs:
#   author without account, reply to a missing tweet, reply before its parent,
#   negative likes or retweets, same hashtag twice on a tweet.
# Shared names: check_integrity(conn) -> dict {problem: (count, [tweet_ids])}
#   problem keys: see EXPECTED_INTEGRITY_COUNTS in tests/mini_expected.py

import sqlite3


def check_integrity(conn):
    """2.4: find the 5 kinds of integrity problems, with their count and tweet IDs."""
    results = {}

    # Problem 1: author without account
    # A LEFT JOIN keeps every tweet; if no user has the same name, u.username is NULL.
    rows = conn.execute(
        """SELECT t.tweet_id
           FROM tweets t
           LEFT JOIN users u ON t.username = u.username
           WHERE u.username IS NULL"""
    ).fetchall()
    ids = [row[0] for row in rows]
    results["author_without_account"] = (len(ids), ids)
    print(f"\nauthor_without_account: {len(ids)} account(s) -> id: {ids}")

# Problem 2: reply to a missing tweet
    # The table is joined to itself: r = the reply, p = its parent.
    # Only replies count (reply_to filled in), and their parent is not found.
    rows = conn.execute(
        """SELECT r.tweet_id
           FROM tweets r
           LEFT JOIN tweets p ON r.reply_to = p.tweet_id
           WHERE r.reply_to IS NOT NULL
             AND p.tweet_id IS NULL"""
    ).fetchall()
    ids = [row[0] for row in rows]
    results["reply_to_missing_tweet"] = (len(ids), ids)
    print(f"\nreply_to_missing_tweet: {len(ids)} tweet(s) -> id: {ids}")

    # Problem 3: reply before its parent
    # Normal JOIN: only replies whose parent exists (missing parents = problem 2).
    # Dates are text "YYYY-MM-DD HH:MM:SS", so < compares them in time order.
    rows = conn.execute(
        """SELECT r.tweet_id
           FROM tweets r
           JOIN tweets p ON r.reply_to = p.tweet_id
           WHERE r.created_at < p.created_at"""
    ).fetchall()
    ids = [row[0] for row in rows]
    results["reply_before_parent"] = (len(ids), ids)
    print(f"\nreply_before_parent: {len(ids)} tweet(s) -> id: {ids}")

    # Problem 4: negative likes or retweets
    # OR: one negative value is enough (T6 has negative likes, T7 negative retweets).
    rows = conn.execute(
        """SELECT tweet_id
           FROM tweets
           WHERE likes < 0 OR retweets < 0"""
    ).fetchall()
    ids = [row[0] for row in rows]
    results["negative_likes_or_retweets"] = (len(ids), ids)
    print(f"\nnegative_likes_or_retweets: {len(ids)} tweet(s) -> id: {ids}")

    # Problem 5: same hashtag twice on a tweet
    # GROUP BY puts identical (tweet, hashtag) pairs together; HAVING keeps
    # the groups seen more than once. HAVING, not WHERE: it filters after grouping.
    rows = conn.execute(
        """SELECT tweet_id, hashtag_id
           FROM contain
           GROUP BY tweet_id, hashtag_id
           HAVING COUNT(*) > 1"""
    ).fetchall()
    ids = [row[0] for row in rows]
    results["same_hashtag_twice"] = (len(ids), ids)
    print(f"\nsame_hashtag_twice: {len(ids)} tweet(s) -> id: {ids}")

    return results


if __name__ == "__main__":
    from tests.make_test_db import make_test_db
    conn = make_test_db()
    check_integrity(conn)
    conn.close()