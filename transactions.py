# transactions.py
# Owner: Audrey (issue #12) · Checked by: Nancy (tests/test_move_reply.py)
# Brief 5: move T0089 from T0064 to T0440 with its replies, in ONE transaction
#   (update + log line, commit or rollback). Refuse: missing parent, self, loop.
# Shared names: affected_tweets(conn, tweet_id), move_reply(conn, tweet_id, new_parent)
#   log table: reply_log (tables.sql)
# Work on a COPY of twitter.db (twitter_s5.db), never on twitter.db itself.
