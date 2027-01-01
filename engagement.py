# engagement.py
# Owner: Nancy (issues #13 and #14) · Checked by: Audrey
# Brief 6: original tweets only, a hashtag counted once per tweet.
#   6.1 average likes + retweets, 6.2 discussion rate (recursive, reply from another user),
#   6.3 DENSE_RANK() rankings, 6.4 before/after the move of section 5 for #cloud and #python.
# Shared names: average_reactions(conn), discussion_rate(conn)
# Expected answers on the mini data: tests/mini_expected.py


def average_reactions(conn):
    """6.1 — For each hashtag, average reactions (likes + retweets) per original tweet."""
    cursor = conn.cursor()
    cursor.execute(
        """SELECT h.tag,
                  COUNT(DISTINCT t.tweet_id) AS tweet_count,
                  ROUND(AVG(t.likes + t.retweets), 2) AS avg_reactions
           FROM tweets t
           JOIN tweet_hashtags th ON t.tweet_id = th.tweet_id
           JOIN hashtags h ON th.hashtag_id = h.hashtag_id
           WHERE t.reply_to IS NULL
           GROUP BY h.tag
           ORDER BY avg_reactions DESC"""
    )
    results = cursor.fetchall()

    print("Average reactions per original tweet by hashtag:")
    for tag, count, avg in results:
        print(f"  #{tag}: {avg} (from {count} original tweets)")
    return results


def discussion_rate(conn):
    """6.2 — For each hashtag, percentage of original tweets with at least one reply
    from someone other than the author."""
    cursor = conn.cursor()
    cursor.execute(
        """WITH RECURSIVE reply_chain AS (
               -- Base: direct replies
               SELECT t.tweet_id AS original_id,
                      t.username AS original_author,
                      r.tweet_id AS reply_id,
                      r.username AS reply_author
               FROM tweets t
               JOIN tweets r ON r.reply_to = t.tweet_id
               WHERE t.reply_to IS NULL

               UNION ALL

               -- Recursive: indirect replies
               SELECT rc.original_id,
                      rc.original_author,
                      r.tweet_id,
                      r.username
               FROM reply_chain rc
               JOIN tweets r ON r.reply_to = rc.reply_id
           ),
           discussed AS (
               -- Original tweets that got at least one reply from another user
               SELECT DISTINCT original_id
               FROM reply_chain
               WHERE reply_author != original_author
           )
           SELECT h.tag,
                  COUNT(DISTINCT t.tweet_id) AS total_originals,
                  COUNT(DISTINCT d.original_id) AS discussed_count,
                  ROUND(100.0 * COUNT(DISTINCT d.original_id) / COUNT(DISTINCT t.tweet_id), 2) AS rate
           FROM tweets t
           JOIN tweet_hashtags th ON t.tweet_id = th.tweet_id
           JOIN hashtags h ON th.hashtag_id = h.hashtag_id
           LEFT JOIN discussed d ON t.tweet_id = d.original_id
           WHERE t.reply_to IS NULL
           GROUP BY h.tag
           ORDER BY rate DESC"""
    )
    results = cursor.fetchall()

    print("Discussion rate by hashtag:")
    for tag, total, discussed, rate in results:
        print(f"  #{tag}: {rate}% ({discussed}/{total} tweets got a reply from another user)")
    return results


def ranked_by_reactions(conn):
    """6.3 — Rank hashtags by average reactions using DENSE_RANK."""
    cursor = conn.cursor()
    cursor.execute(
        """SELECT DENSE_RANK() OVER (ORDER BY AVG(t.likes + t.retweets) DESC) AS rank,
                  h.tag,
                  COUNT(DISTINCT t.tweet_id) AS tweet_count,
                  ROUND(AVG(t.likes + t.retweets), 2) AS avg_reactions
           FROM tweets t
           JOIN tweet_hashtags th ON t.tweet_id = th.tweet_id
           JOIN hashtags h ON th.hashtag_id = h.hashtag_id
           WHERE t.reply_to IS NULL
           GROUP BY h.tag
           ORDER BY rank"""
    )
    results = cursor.fetchall()

    print("Hashtags ranked by average reactions:")
    for rank, tag, count, avg in results:
        print(f"  {rank}. #{tag}: {avg} avg reactions ({count} original tweets)")
    return results


def ranked_by_discussion(conn):
    """6.3 — Rank hashtags by discussion rate using DENSE_RANK."""
    cursor = conn.cursor()
    cursor.execute(
        """WITH RECURSIVE reply_chain AS (
               SELECT t.tweet_id AS original_id,
                      t.username AS original_author,
                      r.tweet_id AS reply_id,
                      r.username AS reply_author
               FROM tweets t
               JOIN tweets r ON r.reply_to = t.tweet_id
               WHERE t.reply_to IS NULL

               UNION ALL

               SELECT rc.original_id,
                      rc.original_author,
                      r.tweet_id,
                      r.username
               FROM reply_chain rc
               JOIN tweets r ON r.reply_to = rc.reply_id
           ),
           discussed AS (
               SELECT DISTINCT original_id
               FROM reply_chain
               WHERE reply_author != original_author
           )
           SELECT DENSE_RANK() OVER (ORDER BY
                      100.0 * COUNT(DISTINCT d.original_id) / COUNT(DISTINCT t.tweet_id) DESC) AS rank,
                  h.tag,
                  COUNT(DISTINCT t.tweet_id) AS total_originals,
                  COUNT(DISTINCT d.original_id) AS discussed_count,
                  ROUND(100.0 * COUNT(DISTINCT d.original_id) / COUNT(DISTINCT t.tweet_id), 2) AS rate
           FROM tweets t
           JOIN tweet_hashtags th ON t.tweet_id = th.tweet_id
           JOIN hashtags h ON th.hashtag_id = h.hashtag_id
           LEFT JOIN discussed d ON t.tweet_id = d.original_id
           WHERE t.reply_to IS NULL
           GROUP BY h.tag
           ORDER BY rank"""
    )
    results = cursor.fetchall()

    print("Hashtags ranked by discussion rate:")
    for rank, tag, total, discussed, rate in results:
        print(f"  {rank}. #{tag}: {rate}% ({discussed}/{total} got replies from other users)")
    return results