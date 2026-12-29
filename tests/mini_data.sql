-- tests/mini_data.sql
-- Small hand-made data with known answers (see tests/mini_expected.py).
-- Load it after tables.sql, in a separate test database, never in twitter.db:
--   conn.executescript(open("tables.sql").read())
--   conn.executescript(open("tests/mini_data.sql").read())
-- The table and column names follow section 6 of the team doc.
-- If we change a name on Wed 30 Dec, update this file in the same pull request.
--
-- The conversations (indent = reply to the line above it):
--   M01 u1 #AI #ai          (original, 10 likes, 2 retweets)
--     M02 u2 @u1                (direct)
--       M06 u2                      (indirect, depth 2)
--     M03 u3 #cloud            (direct; a hashtag in a reply must NOT count in section 6)
--     M04 u4                    (direct)
--     M05 u1                    (direct, by the author himself)
--   M07 u2 #cloud           (original, 3 likes, 1 retweet)
--     M08 u3 @u2                (direct)
--       M09 u2                      (depth 2)
--         M10 u3                        (depth 3)
--           M11 u4                          (depth 4)
--   M12 u3 #cloud #python   (original, 5 likes, 5 retweets)
--     M13 u3                    (only the author replies)
--   M14 u4 #python          (original, 0 likes, 0 retweets, no reply)

INSERT INTO users (username) VALUES ('u1'), ('u2'), ('u3'), ('u4');

INSERT INTO tweets (tweet_id, username, created_at, text, likes, retweets, reply_to) VALUES
('M01', 'u1', '2026-03-01 09:00:00', 'Starting our club AI series today! #AI #ai', 10, 2, NULL),
('M07', 'u2', '2026-03-01 10:00:00', 'Which cloud provider do you use? #cloud', 3, 1, NULL),
('M12', 'u3', '2026-03-02 09:00:00', 'Deploying Python apps to the cloud #cloud #python', 5, 5, NULL),
('M14', 'u4', '2026-03-03 09:00:00', 'My first Python script works #python', 0, 0, NULL),
('M02', 'u2', '2026-03-01 09:10:00', '@u1 great idea, count me in', 2, 0, 'M01'),
('M03', 'u3', '2026-03-01 09:20:00', 'Will you also talk about #cloud?', 1, 0, 'M01'),
('M04', 'u4', '2026-03-01 09:30:00', 'I am not convinced by this series.', 0, 0, 'M01'),
('M05', 'u1', '2026-03-01 09:40:00', 'Thanks everyone for the replies', 1, 0, 'M01'),
('M06', 'u2', '2026-03-01 09:50:00', 'See you on Monday then', 0, 0, 'M02'),
('M08', 'u3', '2026-03-01 10:10:00', '@u2 we use a small VPS', 1, 0, 'M07'),
('M09', 'u2', '2026-03-01 10:20:00', 'Is it expensive?', 0, 0, 'M08'),
('M10', 'u3', '2026-03-01 10:30:00', 'No, about five euros a month', 0, 0, 'M09'),
('M11', 'u4', '2026-03-01 10:40:00', 'That is a great price', 2, 1, 'M10'),
('M13', 'u3', '2026-03-02 09:30:00', 'Edit: the slides are online', 0, 0, 'M12');

INSERT INTO hashtags (hashtag_id, tag) VALUES (1, 'ai'), (2, 'cloud'), (3, 'python');

INSERT INTO tweet_hashtags (tweet_id, hashtag_id) VALUES
('M01', 1), ('M03', 2), ('M07', 2), ('M12', 2), ('M12', 3), ('M14', 3);

INSERT INTO mentions (tweet_id, username) VALUES ('M02', 'u1'), ('M08', 'u2');
