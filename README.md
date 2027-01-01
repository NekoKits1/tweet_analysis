# Tweet Analysis — Python for Databases

EFREI I2 NEW 2026/2027 · Pair project (Nancy & Audrey) · Python + SQLite
**Submission: Thu 7 Jan 2027** on Moodle (one ZIP). **Defense:** date to confirm with the teacher.

A computing club wants to know: do the hashtags that get the most reactions (likes + retweets) also get the most discussion (replies)? We clean 2,021 tweets, load them into a SQLite database (`twitter.db`), rebuild the conversations, measure each hashtag, add a sentiment analysis of the replies and an interactive dashboard, then recommend one hashtag for each of the club's two goals.

> This README is for the team: how the repo works and the names we all use.
> The full explanation of every task, with what the notebook must show, is in our Google Doc (team plan).

> ⚠️ **Shared names — read section 4 before writing any code.**
> Our files call each other's functions and query the same tables. Use **exactly** the table, column and function names of section 4: don't rename, don't change a format, don't add your own version. Need a change? Tell the other person first, then update section 4 and the team doc in the same pull request.

---

## 1. Install and run

> Nancy completes this section at the end (issue #19): the brief asks for the dependencies and how to install and run the project.

```bash
pip install -r requirements.txt      # to be written (sentiment and dashboard libraries)
```

Run everything from the repo root.

---

## 2. Team

Each section of the brief is built by one of us and checked by the other. When the brief asks for a test, **the checker writes it**: that is how we both understand the whole project.

| Task (brief) | File | Done by | Checked by | Issue |
|---|---|---|---|---|
| E/R model and tables (2.1) | `tables.sql` | Nancy and Audrey | Each other | #2 |
| 1.1 Cleaning | `cleaning.py` | Nancy | Audrey | #3 |
| 1.2 Hashtags and mentions | `extraction.py` | Audrey | Nancy | #4 |
| 2.1 Create twitter.db | `database.py` | Nancy | Audrey | #5 |
| 2.2 Constraints | `tables.sql` | Nancy | Audrey, who writes `tests/test_constraints.py` | #6 |
| 2.3 Import with executemany | `database.py` | Nancy | Audrey | #7 |
| 2.4 check_integrity | `integrity.py` | Audrey | Nancy, who writes `tests/make_test_db.py` | #8 |
| 3.1 get_tweet, search, top_authors | `queries.py` | Nancy | Audrey, who writes `tests/test_search.py` (3.2) | #9 |
| 3.3 Index and EXPLAIN QUERY PLAN | `queries.py` | Nancy | Audrey | #10 |
| 4 Conversations | `conversations.py` | Audrey | Nancy | #11 |
| 5 move_reply, log table, transaction | `transactions.py` | Audrey | Nancy, who writes `tests/test_move_reply.py` (5.4) | #12 |
| 6.1 to 6.3 Measures and rankings | `engagement.py` | Nancy | Audrey | #13 |
| 6.4 Before and after the move | `engagement.py` | Nancy | Audrey | #14 |
| 7.1 Sentiment | `sentiment.py` | Audrey | Nancy, who writes `tests/hand_labels.csv` | #15 |
| 7.2 Dashboard | `dashboard.py` | Audrey | Nancy | #16 |
| 7.3 Interpretation and recommendations | report | Nancy and Audrey | Each other | #17 |
| Notebook | `analysis.ipynb` | Nancy | Audrey | #18 |
| README | `README.md` | Nancy | Audrey | #19 |
| PDF report and ZIP | `report.pdf` | Audrey | Nancy | #20 |

---

## 3. How the repo is organised

```
tweet_analysis/
├── data/Twitter_Data.csv  → the tweets given by the teacher (never modify)
├── tables.sql             → CREATE TABLE statements from our E/R model, with the constraints (together)
├── cleaning.py            → 1.1 clean the CSV, isolate conflicts, summary (Nancy)
├── extraction.py          → 1.2 hashtags and mentions of a tweet (Audrey)
├── database.py            → 2.1 create twitter.db, 2.3 import with executemany (Nancy)
├── integrity.py           → 2.4 check_integrity (Audrey)
├── queries.py             → 3.1 get_tweet, search, top_authors, 3.3 index (Nancy)
├── conversations.py       → 4 recursive queries: original tweet, statistics, most active (Audrey)
├── transactions.py        → 5 move_reply, reply_log, one transaction (Audrey)
├── engagement.py          → 6 average reactions, discussion rate, DENSE_RANK (Nancy)
├── sentiment.py           → 7.1 sentiment of the replies (Audrey)
├── dashboard.py           → 7.2 dashboard with a date filter (Audrey)
├── analysis.ipynb         → calls every function and shows every result (Nancy, at the end)
├── tests/                 → mini test data, expected answers, and the tests the brief asks for
└── .github/               → CI and pull request template
```

Each file starts with a short comment: who codes it, its issue, who checks it, and the functions to write with their shared names. The code is ours to write.

**Databases:** `twitter.db` is created by `database.py` and goes in the ZIP **as it was before section 5**. Section 5 works on a copy (`twitter_s5.db`), the integrity test on `test_integrity.db`. All `.db` files are ignored by Git; we add `twitter.db` to the ZIP at the end.

---

## 4. Shared names (everyone uses exactly these)

### Tables (from our E/R model, team doc section 6 — decided together on Wed 30 Dec)

| Table | Columns | Keys and rules |
|---|---|---|
| `users` | `username` | PK `username` |
| `tweets` | `tweet_id`, `username`, `created_at`, `text`, `likes`, `retweets`, `reply_to` | PK `tweet_id`; FK `username` → users; FK `reply_to` → tweets; CHECK `reply_to <> tweet_id` |
| `hashtags` | `hashtag_id`, `tag` | PK `hashtag_id`; `tag` UNIQUE, lowercase |
| `contain` | `tweet_id`, `hashtag_id` | PK (`tweet_id`, `hashtag_id`) |
| `mention` | `tweet_id`, `username` | PK (`tweet_id`, `username`); FKs to tweets and users |
| `reply_log` (section 5) | `log_id`, `tweet_id`, `old_parent`, `new_parent`, `changed_at` | PK `log_id` |
| `reply_sentiment` (section 7) | `tweet_id`, `score`, `label` | PK + FK `tweet_id`; label: positive, negative, neutral |

`created_at` is text `"YYYY-MM-DD HH:MM:SS"`, as in the CSV, so it sorts correctly. An original tweet has `reply_to` = `NULL`.

### From the E/R model to the tables

The E/R model is in [`docs/er_model.png`](docs/er_model.png). Each association becomes:

| Association | Cardinalities | In the tables |
|---|---|---|
| **create** | Tweets 1,1 / Users 1,n | column `username` in `tweets` (FK, NOT NULL) |
| **reply** | Tweets 0,1 / Tweets 0,n | column `reply_to` in `tweets` (FK to `tweets`, can be NULL) + CHECK "not itself" |
| **mention** | Tweets 0,n / Users 0,n | table `mention`, key = the pair |
| **contain** | Tweets 0,n / Hashtags 1,n | table `contain`, key = the pair |

MLD (primary key in **bold**, `#` = foreign key):

- users (**username**)
- tweets (**tweet_id**, created_at, text, retweets, likes, #reply_to, #username)
- hashtags (**hashtag_id**, tag)
- contain (**#tweet_id**, **#hashtag_id**)
- mention (**#tweet_id**, **#username**)

### Functions

| Function | Returns | File |
|---|---|---|
| `clean_data(csv_path)` | kept rows, conflicts, summary | `cleaning.py` |
| `extract_tags(text)` | `(hashtags, mentions)`, lowercase, no duplicates | `extraction.py` |
| `create_database(db_path)` | connection, foreign keys ON | `database.py` |
| `import_data(conn, rows)` | nothing (fills the tables) | `database.py` |
| `check_integrity(conn)` | `{problem: (count, [tweet_ids])}` | `integrity.py` |
| `get_tweet(conn, tweet_id)` | `(text, username, reply_to)` or `None` | `queries.py` |
| `search(conn, tag, start, end)` | tweets with the tag, newest first, fetched 50 at a time | `queries.py` |
| `top_authors(conn, n)` | `[(username, number of original tweets)]` | `queries.py` |
| `create_search_index(conn)` | nothing (creates the index) | `queries.py` |
| `original_tweet(conn)` | `{tweet_id: original tweet_id}` | `conversations.py` |
| `conversation_stats(conn)` | `{original: (direct, total, distinct users, max depth)}` | `conversations.py` |
| `most_active(conn)` | `(most replies, longest chain)` | `conversations.py` |
| `affected_tweets(conn, tweet_id)` | the tweet and all its replies | `transactions.py` |
| `move_reply(conn, tweet_id, new_parent)` | done or refused, with a message | `transactions.py` |
| `average_reactions(conn)` | ranking rows (rank, hashtag, tweets, value) | `engagement.py` |
| `discussion_rate(conn)` | ranking rows (rank, hashtag, tweets, replied by another user, rate) | `engagement.py` |
| `label_replies(conn)` | nothing (fills `reply_sentiment`) | `sentiment.py` |
| `compare_hand_labels(conn, labels_path)` | agreement on the 20 hand labels | `sentiment.py` |

---

## 5. Who waits for whom

| Who | Does what | Waits for | Deadline |
|---|---|---|---|
| Nancy and Audrey | Draw the E/R model, write `tables.sql` | Nothing | Wed 30 Dec |
| Nancy | 2.3 Import | Audrey's `extract_tags` (1.2) | Wed 30 Dec |
| Audrey | 2.2 Constraint tests | Nancy's tables with the constraints | Thu 31 Dec |
| Audrey | 2.4, 4 and 5 on the real data | Nancy's real `twitter.db` (2.3) | Sat 2 Jan |
| Nancy | Test database for 2.4 | Audrey's `check_integrity` | Sat 2 Jan |
| Nancy | 6.2 Discussion rate | Audrey's recursive queries (4) | Sat 2 Jan |
| Audrey | 3.2 Search tests | Nancy's `search` (3.1) | Sun 3 Jan |
| Nancy | 5.4 Tests and 6.4 | Audrey's `move_reply` and log table | Mon 4 Jan |
| Audrey | 7.2 Dashboard | Nancy's rankings (6.3) | Mon 4 Jan |
| Audrey | 7.1 Reliability check | Nancy's 20 hand labels | Tue 5 Jan |
| Nancy | Notebook | Every file merged | Tue 5 Jan |
| Audrey | PDF report | Every report section written | Wed 6 Jan |

Until what you wait for is merged, use the mini data (section 8).

---

## 6. Writing rules

| What | Rule | Example |
|---|---|---|
| Functions and variables | `snake_case`, in English, clear names | `conversation_stats`, `new_parent` |
| Functions | start with a verb, take `conn` as first argument when they use the database | `move_reply(conn, tweet_id, new_parent)` |
| Each function | one-line docstring saying what it does | `"""Return the original tweet of every tweet."""` |
| SQL values | always `?` parameters, never string formatting | `cur.execute("SELECT * FROM tweets WHERE tweet_id = ?", (tweet_id,))` |
| Foreign keys | `PRAGMA foreign_keys = ON` right after each connection | |
| Changes | `conn.commit()` after INSERT / UPDATE / DELETE, `conn.rollback()` on error | |
| Results | print what was found, how many, and a clear message when nothing is found or something is refused (like Lab 1) | `print(len(rows), "tweets found")` |
| Files | always `encoding="utf-8"` | `open(path, encoding="utf-8")` |

---

## 7. How we work with Git

- `main` always works and is protected: code arrives only through a **pull request approved by the other member**, with the CI passing.
- One short branch per task, from the latest `main`, named `firstname/task`: `nancy/cleaning`, `audrey/threads`. Deleted after merge.
- Commit messages: `type(file): what changed` — `feat(queries): add search`, `fix(integrity): count replies before parent`, `test: search with 50 results`.
- Never commit a `.db` file or a notebook full of half-run cells: the notebook is assembled at the end (#18).

**For each task**

1. Take your issue on the board, move it to *In progress*.
2. `git checkout main && git pull`, then `git checkout -b firstname/task`.
3. Code in your own file. Check your results on the mini data (section 8).
4. `git push -u origin firstname/task`, open a pull request with `Closes #n`, add the other member as reviewer.
5. The checker goes through the checklist of the pull request (and of the team doc, section 8), makes sure she can explain the code, approves and merges.

**CI (GitHub Actions)** runs on every pull request: it checks that every `.py` file compiles. If it is red, the pull request can't be merged.

---

## 8. Tests

### `tests/mini_data.sql`: 14 hand-made tweets with known answers

Load it after `tables.sql`, in a separate database (never in `twitter.db`):

```python
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON")
conn.executescript(open("tables.sql", encoding="utf-8").read())
conn.executescript(open("tests/mini_data.sql", encoding="utf-8").read())
```

It holds 4 users and 4 original tweets: a **wide** conversation (M01, the most replies), a **deep** one (M07, the longest chain), one where only the author replies (M12) and one with no reply (M14). The tree is drawn at the top of the file.

### `tests/mini_expected.py`: the expected answers, ready to import

Only values, no code: the original tweet of each tweet, the statistics of each conversation, the move of section 5 (M09 under M02) and the three refused moves, both hashtag measures, and 0 integrity problems.

```python
from tests.mini_expected import EXPECTED_STATS
print(conversation_stats(conn) == EXPECTED_STATS)   # must print True
```

⚠️ Never edit a value to make a test pass: if your result differs, the bug is in the code.

### The tests the brief asks for (written by the checker)

| File | Brief | Written by |
|---|---|---|
| `tests/test_constraints.py` | 2.2 bad inserts refused | Audrey |
| `tests/make_test_db.py` | 2.4 test database with planted problems | Nancy |
| `tests/test_search.py` | 3.2 search with 0, 50, more than 50 matches | Audrey |
| `tests/test_move_reply.py` | 5.4 commit, rollback, repeated move | Nancy |
| `tests/hand_labels.csv` | 7.1 20 replies labelled by hand | Nancy |
| `tests/test_pipeline.py` | whole chain on the real CSV (sections 1, 2, 3, 6), run with `python -m tests.test_pipeline` | Nancy |

### Real data

2,021 rows → 5 empty texts and 10 duplicate rows removed, 3 conflicting IDs (T2001, T2002, T2003) isolated. 120 users, 11 hashtags. 287 replies come before their parent in the CSV.
