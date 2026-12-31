# cleaning.py
# Owner: Nancy (issue #3) · Checked by: Audrey
# Brief 1.1: remove empty texts, keep one copy of exact duplicates,
#   put aside the tweets with the same tweet_id but different data, print a summary.
# Shared names: clean_data(csv_path) -> kept rows, conflicts, summary
# Data: data/Twitter_Data.csv. Open it with encoding="utf-8".

import csv

def clean_data(csv_path):
    """Clean the dataset: remove empty texts, duplicates, isolate conflicts."""

    # 1. Read the CSV
    with open(csv_path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    total = len(rows)

    # 2. Remove tweets with empty text
    rows = [r for r in rows if r["text"].strip()]
    empty_count = total - len(rows)

    # 3. Remove exact duplicates (keep one copy)
    seen = []
    unique = []
    dupe_count = 0
    for r in rows:
        vals = tuple(r.values())
        if vals in seen:
            dupe_count += 1
        else:
            seen.append(vals)
            unique.append(r)
    rows = unique

    # 4. Isolate conflicts (same tweet_id, different data)
    from collections import Counter
    id_counts = Counter(r["tweet_id"] for r in rows)
    conflict_ids = [tid for tid, count in id_counts.items() if count > 1]

    conflicts = [r for r in rows if r["tweet_id"] in conflict_ids]
    kept = [r for r in rows if r["tweet_id"] not in conflict_ids]

    # 5. Summary
    print(f"Total rows: {total}")
    print(f"Empty texts removed: {empty_count}")
    print(f"Exact duplicates removed: {dupe_count}")
    print(f"Conflicting IDs isolated: {len(conflict_ids)} IDs ({len(conflicts)} rows)")
    print(f"Rows kept: {len(kept)}")

    if conflict_ids:
        print("\nConflicts found:")
        for tid in sorted(conflict_ids):
            versions = [r for r in conflicts if r["tweet_id"] == tid]
            print(f"  {tid}:")
            for v in versions:
                print(f"    {dict(v)}")

    return kept, conflicts