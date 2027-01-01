-- tables.sql
-- Owners: Nancy and Audrey, together on Wed 30 Dec (issues #2 and #6) · Checked by: each other
-- Brief 2.1 and 2.2: the CREATE TABLE statements from our E/R model (team doc, section 6),
--   with the primary keys, foreign keys and the two constraints:
--   a tweet cannot reply to itself, a hashtag cannot be linked twice to the same tweet.
-- Also the reply_log (section 5) and reply_sentiment (section 7) tables.

PRAGMA foreign_keys = ON;

CREATE TABLE users (
    username TEXT PRIMARY KEY
);

CREATE TABLE tweets (
    tweet_id   TEXT PRIMARY KEY,
    username   TEXT NOT NULL,
    created_at TEXT NOT NULL,
    text       TEXT NOT NULL,
    likes      INTEGER DEFAULT 0,
    retweets   INTEGER DEFAULT 0,
    reply_to   TEXT,
    FOREIGN KEY (username) REFERENCES users(username),
    FOREIGN KEY (reply_to) REFERENCES tweets(tweet_id),
    CHECK (reply_to != tweet_id)
);

CREATE TABLE hashtags (
    hashtag_id INTEGER PRIMARY KEY AUTOINCREMENT,
    tag        TEXT NOT NULL UNIQUE
);

CREATE TABLE tweet_hashtags (
    tweet_id   TEXT NOT NULL,
    hashtag_id INTEGER NOT NULL,
    PRIMARY KEY (tweet_id, hashtag_id),
    FOREIGN KEY (tweet_id)   REFERENCES tweets(tweet_id),
    FOREIGN KEY (hashtag_id) REFERENCES hashtags(hashtag_id)
);

CREATE TABLE mentions (
    tweet_id TEXT NOT NULL,
    username TEXT NOT NULL,
    PRIMARY KEY (tweet_id, username),
    FOREIGN KEY (tweet_id) REFERENCES tweets(tweet_id),
    FOREIGN KEY (username) REFERENCES users(username)
);
