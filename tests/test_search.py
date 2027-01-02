# tests/test_search.py
# Owner: Audrey (issue #9, test of search) · Checked by: Nancy
# Brief 3.2: three cases: no match, exactly 50 matches, more than 50 matches.
# Check: every tweet once, newest first. Print the number of batches and tweets.


from database import create_database
from queries import search


def add_tweets(conn, tag, hashtag_id, how_many):
    """Insert how_many tweets by u1 carrying the hashtag tag, one minute apart."""
    conn.execute("INSERT INTO hashtags (hashtag_id, tag) VALUES (?, ?)", (hashtag_id, tag))
    tweets = []
    links = []
    for i in range(how_many):
        tweet_id = f"{tag}-{i:03d}"
        created_at = f"2026-03-10 {i // 60:02d}:{i % 60:02d}:00"
        tweets.append((tweet_id, "u1", created_at, f"Tweet {i} #{tag}", 0, 0))
        links.append((tweet_id, hashtag_id))
    conn.executemany("INSERT INTO tweets (tweet_id, username, created_at, text, likes, retweets) "
                     "VALUES (?, ?, ?, ?, ?, ?)", tweets)
    conn.executemany("INSERT INTO contain (tweet_id, hashtag_id) VALUES (?, ?)", links)


def check_case(conn, title, tag, expected):
    """Run search() for one case, then check the count, duplicates and order."""
    print(f"\n{title}")
    results = search(conn, tag, "2026-03-01", "2026-03-31")

    dates = [row[2] for row in results]
    ids = [row[0] for row in results]
    right_count = len(results) == expected
    each_once = len(ids) == len(set(ids))
    newest_first = dates == sorted(dates, reverse=True)

    print(f"  Expected : {expected} tweets")
    print(f"  Count    : {'OK' if right_count else 'WRONG'} ({len(results)} returned)")
    print(f"  Each once: {'OK' if each_once else 'WRONG'}")
    print(f"  Order    : {'OK' if newest_first else 'WRONG'} (newest first)")
    return right_count and each_once and newest_first


def test_search():
    """3.2: search() with 0, exactly 50 and more than 50 matching tweets."""
    conn = create_database(":memory:")

    # Our own starting data: one user, 50 tweets with #fifty, 120 with #many, none with #nothing
    conn.execute("INSERT INTO users (username) VALUES ('u1')")
    add_tweets(conn, "fifty", 1, 50)
    add_tweets(conn, "many", 2, 120)
    print("Starting data: 50 tweets with #fifty, 120 tweets with #many, 0 with #nothing")

    ok1 = check_case(conn, "Test 1 - no match (#nothing)", "nothing", 0)
    ok2 = check_case(conn, "Test 2 - exactly 50 matches (#fifty)", "fifty", 50)
    ok3 = check_case(conn, "Test 3 - more than 50 matches (#many)", "many", 120)

    conn.close()
    results = [ok1, ok2, ok3]
    print(f"\nSummary: {sum(results)}/{len(results)} tests passed")


if __name__ == "__main__":
    test_search()