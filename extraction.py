# extraction.py
# Owner: Audrey (issue #4) · Checked by: Nancy
# Brief 1.2: from one tweet text, the list of hashtags and the list of mentions,
#   lowercase, without duplicates. The text itself is not changed.
# Shared names: extract_tags(text) -> (hashtags, mentions)
#   e.g. "Hi @Nancy #AI #ai" -> (["ai"], ["nancy"])

import re


def extract_tags(text):
    """Extract hashtags and mentions from tweet text, lowercase, no duplicates."""
    hashtags = sorted(set(re.findall(r"#(\w+)", text.lower())))
    mentions = sorted(set(re.findall(r"@(\w+)", text.lower())))
    return hashtags, mentions