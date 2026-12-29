# database.py
# Owner: Nancy (issues #5, #6 and #7) · Checked by: Audrey
# Brief 2.1: create twitter.db from tables.sql, with PRAGMA foreign_keys = ON.
# Brief 2.3: import the cleaned rows with executemany(), whatever the CSV order
#   (287 replies come before their parent in the CSV).
# Shared names: create_database(db_path) -> conn, import_data(conn, rows)
# Uses: clean_data (cleaning.py), extract_tags (extraction.py)
