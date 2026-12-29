# queries.py
# Owner: Nancy (issues #9 and #10) · Checked by: Audrey (tests/test_search.py)
# Brief 3.1: cursors and ? parameters; use fetchone(), fetchmany() and fetchall().
# Brief 3.3: composite index for search(), EXPLAIN QUERY PLAN before and after.
# Shared names: get_tweet(conn, tweet_id) -> (text, username, reply_to) or None
#   search(conn, tag, start, end) -> tweets newest first, fetched in batches of 50
#   top_authors(conn, n) -> [(username, number of original tweets)]
#   create_search_index(conn)
