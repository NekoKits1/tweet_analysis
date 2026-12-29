# tests/mini_expected.py
# The expected answers for tests/mini_data.sql, computed by hand.
# Only values, no code: compare your function's result with these.
#   from tests.mini_expected import EXPECTED_STATS
#   print(conversation_stats(conn) == EXPECTED_STATS)
# Never change a value to make a test pass: if your result differs, the bug is in the code.

# Section 4.1: the original tweet of every tweet
EXPECTED_ORIGINAL = {
    "M01": "M01", "M02": "M01", "M03": "M01", "M04": "M01", "M05": "M01", "M06": "M01",
    "M07": "M07", "M08": "M07", "M09": "M07", "M10": "M07", "M11": "M07",
    "M12": "M12", "M13": "M12",
    "M14": "M14",
}

# Section 4.2: for each original tweet
# (direct replies, direct + indirect replies, distinct users including the author, maximum depth)
EXPECTED_STATS = {
    "M01": (4, 5, 4, 2),
    "M07": (1, 4, 3, 4),
    "M12": (1, 1, 1, 1),
    "M14": (0, 0, 1, 0),
}

# Section 4.3 and 4.4: the most replies is not the deepest
EXPECTED_MOST_REPLIES = "M01"
EXPECTED_DEEPEST = "M07"

# Section 5: move M09 (with its replies M10 and M11) from under M08 to under M02
MOVE_TWEET = "M09"
MOVE_NEW_PARENT = "M02"
EXPECTED_AFFECTED = ["M09", "M10", "M11"]
EXPECTED_STATS_AFTER_MOVE = {
    "M01": (4, 8, 4, 4),
    "M07": (1, 1, 2, 1),
    "M12": (1, 1, 1, 1),
    "M14": (0, 0, 1, 0),
}
# move_reply must refuse these three:
REFUSED_MISSING_PARENT = ("M09", "M99")   # M99 does not exist
REFUSED_SELF = ("M09", "M09")             # a tweet cannot reply to itself
REFUSED_CIRCULAR = ("M09", "M11")         # M11 is under M09: it would make a loop

# Section 6: only original tweets, a hashtag counted once per tweet (#AI #ai = 1)
# The #cloud in the reply M03 must NOT be counted.
# (hashtag, number of original tweets, average likes + retweets)
EXPECTED_AVERAGE_REACTIONS = [("ai", 1, 12.0), ("cloud", 2, 7.0), ("python", 2, 5.0)]
# (hashtag, number of original tweets, tweets with a reply from another user, rate in %)
EXPECTED_DISCUSSION_RATE = [("ai", 1, 1, 100.0), ("cloud", 2, 1, 50.0), ("python", 2, 0, 0.0)]
# After the move of section 5: both lists stay the same.
# M07 (#cloud) still has M08 by u3, and the reactions of original tweets do not change.

# Section 2.4: the mini data is clean, check_integrity must find 0 of each problem
EXPECTED_INTEGRITY_COUNTS = {
    "author_without_account": 0,
    "reply_to_missing_tweet": 0,
    "reply_before_parent": 0,
    "negative_likes_or_retweets": 0,
    "same_hashtag_twice": 0,
}
