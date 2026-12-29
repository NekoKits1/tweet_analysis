# tests/make_test_db.py
# Owner: Nancy (issue #8, test of check_integrity) · Checked by: Audrey
# Brief 2.4: build test_integrity.db with planted problems, one or more of each kind.
# Create it WITHOUT the hashtag constraint and with foreign keys OFF,
#   otherwise SQLite refuses the planted problems (team doc, section 5).
