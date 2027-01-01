# tests/test_pipeline.py
# Owner: Nancy · Whole-chain check on the real CSV: cleaning -> create twitter.db -> import
#   -> queries (section 3) -> engagement (section 6), printing every result.
# Run from the repo root:  python -m tests.test_pipeline
# "ALL TESTS PASSED" at the end means every step ran without an error.

"""Quick pipeline test: clean → create DB → import → queries → engagement."""
import os
from cleaning import clean_data
from database import create_database, import_data
from queries import get_tweet, search, top_authors, create_search_index
from engagement import average_reactions, discussion_rate, ranked_by_reactions, ranked_by_discussion

DB = "twitter.db"
CSV = "data/Twitter_Data.csv"

if os.path.exists(DB):
    os.remove(DB)

print("=" * 60)
print("STEP 1: CLEANING")
print("=" * 60)
kept, conflicts = clean_data(CSV)

print(f"\n{'=' * 60}")
print("STEP 2: CREATE DATABASE")
print("=" * 60)
conn = create_database(DB)

print(f"\n{'=' * 60}")
print("STEP 3: IMPORT DATA")
print("=" * 60)
import_data(conn, kept)

print(f"\n{'=' * 60}")
print("STEP 4: QUERIES")
print("=" * 60)
print("\n--- get_tweet (T0001) ---")
get_tweet(conn, "T0001")

print("\n--- get_tweet (non-existent) ---")
get_tweet(conn, "FAKE")

print("\n--- search #python 2026-01 to 2026-12 ---")
results = search(conn, "python", "2026-01-01", "2026-12-31")

print("\n--- top 5 authors ---")
top_authors(conn, 5)

print("\n--- create_search_index ---")
create_search_index(conn)

print(f"\n{'=' * 60}")
print("STEP 5: ENGAGEMENT")
print("=" * 60)
print("\n--- average_reactions ---")
average_reactions(conn)

print("\n--- discussion_rate ---")
discussion_rate(conn)

print("\n--- ranked_by_reactions ---")
ranked_by_reactions(conn)

print("\n--- ranked_by_discussion ---")
ranked_by_discussion(conn)

conn.close()
print(f"\n{'=' * 60}")
print("ALL TESTS PASSED")
print("=" * 60)