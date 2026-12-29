# conversations.py
# Owner: Audrey (issue #11) · Checked by: Nancy
# Brief 4: recursive SQL queries (WITH RECURSIVE) on reply_to.
# Shared names: original_tweet(conn) -> {tweet_id: original tweet_id}
#   conversation_stats(conn) -> {original: (direct, total, distinct users, max depth)}
#   most_active(conn) -> (original with most replies, original with longest chain)
# Expected answers on the mini data: tests/mini_expected.py
