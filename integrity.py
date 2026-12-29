# integrity.py
# Owner: Audrey (issue #8) · Checked by: Nancy (tests/make_test_db.py)
# Brief 2.4: SQL queries that find, for each problem, the count and the tweet IDs:
#   author without account, reply to a missing tweet, reply before its parent,
#   negative likes or retweets, same hashtag twice on a tweet.
# Shared names: check_integrity(conn) -> dict {problem: (count, [tweet_ids])}
#   problem keys: see EXPECTED_INTEGRITY_COUNTS in tests/mini_expected.py
