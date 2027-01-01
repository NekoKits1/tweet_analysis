# queries.py
# Owner: Nancy (issues #9 and #10) · Checked by: Audrey (tests/test_search.py)
# Brief 3.1: cursors and ? parameters; use fetchone(), fetchmany() and fetchall().
# Brief 3.3: composite index for search(), EXPLAIN QUERY PLAN before and after.
# Shared names: get_tweet(conn, tweet_id) -> (text, username, reply_to) or None
#   search(conn, tag, start, end) -> tweets newest first, fetched in batches of 50
#   top_authors(conn, n) -> [(username, number of original tweets)]
#   create_search_index(conn)

import sqlite3

def get_tweet(conn, tweet_id):
    """Return text, author and parent tweet ID, or None if not found."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT text, username, reply_to FROM tweets WHERE tweet_id = ?",
        (tweet_id,)
    )
    result = cursor.fetchone()

    if result is None:
        print(f"No tweet found with ID {tweet_id}")
        return None

    text, author, parent = result
    print(f"Tweet {tweet_id}:")
    print(f"  Author: {author}")
    print(f"  Text:   {text}")
    print(f"  Reply to: {parent if parent else '(original tweet)'}")
    return result


def search(conn, tag, start, end):
    """Search tweets by hashtag within a date range (inclusive), in batches of 50."""
    cursor = conn.cursor()
    cursor.execute(
        """SELECT t.tweet_id, t.username, t.created_at, t.text
           FROM tweets t
           JOIN contain c ON t.tweet_id = c.tweet_id
           JOIN hashtags h ON c.hashtag_id = h.hashtag_id
           WHERE h.tag = ?
             AND t.created_at >= ?
             AND t.created_at < date(?, '+1 day')
           ORDER BY t.created_at DESC""",
        (tag.lower(), start, end)
    )

    all_results = []
    batch_num = 0
    while True:
        batch = cursor.fetchmany(50)
        if not batch:
            break
        batch_num += 1
        all_results.extend(batch)
        print(f"Batch {batch_num}: {len(batch)} tweets")

    print(f"\nTotal: {len(all_results)} tweets for #{tag} between {start} and {end}")
    if not all_results:
        print("No tweets found.")
    return all_results


def top_authors(conn, n):
    """Return top n users by number of original tweets."""
    cursor = conn.cursor()
    cursor.execute(
        """SELECT username, COUNT(*) as tweet_count
           FROM tweets
           WHERE reply_to IS NULL
           GROUP BY username
           ORDER BY tweet_count DESC
           LIMIT ?""",
        (n,)
    )
    results = cursor.fetchall()

    print(f"Top {n} authors (original tweets):")
    for rank, (user, count) in enumerate(results, 1):
        print(f"  {rank}. {user}: {count} tweets")
    return results


def create_search_index(conn):
    """Create a composite index to optimise search()."""

    print("EXPLAIN before index:")
    plan_before = conn.execute(
        """EXPLAIN QUERY PLAN
           SELECT t.tweet_id, t.username, t.created_at, t.text FROM tweets t
           JOIN contain c ON t.tweet_id = c.tweet_id
           JOIN hashtags h ON c.hashtag_id = h.hashtag_id
           WHERE h.tag = 'python'
             AND t.created_at >= '2026-03-01'
             AND t.created_at < date('2026-03-31', '+1 day')
           ORDER BY t.created_at DESC"""
    ).fetchall()
    for row in plan_before:
        print(f"  {row}")

    # Composite index on contain(hashtag_id, tweet_id).
    # Column 1, hashtag_id: search() looks a hashtag up by equality (tag -> hashtag_id),
    #   so it goes first: SQLite jumps straight to the rows of that one hashtag.
    # Column 2, tweet_id: the join key to tweets. With it in the index, SQLite gets
    #   the tweet IDs from the index alone (COVERING INDEX), without reading contain.
    # The primary key (tweet_id, hashtag_id) has the wrong order for this: it starts
    #   with tweet_id, so it cannot find "all tweets of one hashtag".
    # Before: SCAN t                                     -> reads all 2,000 tweets
    # After:  SEARCH c USING COVERING INDEX idx_contain_hashtag_tweet (hashtag_id=?)
    #         SEARCH t USING INDEX sqlite_autoindex_tweets_1 (tweet_id=?)
    #                                                    -> reads only that hashtag's tweets
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_contain_hashtag_tweet "
        "ON contain(hashtag_id, tweet_id)"
    )

    print("\nEXPLAIN after index:")
    plan_after = conn.execute(
        """EXPLAIN QUERY PLAN
           SELECT t.tweet_id, t.username, t.created_at, t.text FROM tweets t
           JOIN contain c ON t.tweet_id = c.tweet_id
           JOIN hashtags h ON c.hashtag_id = h.hashtag_id
           WHERE h.tag = 'python'
             AND t.created_at >= '2026-03-01'
             AND t.created_at < date('2026-03-31', '+1 day')
           ORDER BY t.created_at DESC"""
    ).fetchall()
    for row in plan_after:
        print(f"  {row}")

    conn.commit()
    print("\nIndex created.")