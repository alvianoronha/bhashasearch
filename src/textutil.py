# textutil.py
# Shared text helpers: turn a sentence into a list of words.

import re
import sys
import unicodedata

# Letters/digits plus the Devanagari and Kannada ranges, so that vowel signs
# stay inside the word. The danda marks (U+0964, U+0965) are left out.
TOKEN_RE = re.compile(r"[\w\u0900-\u0963\u0966-\u097F\u0C80-\u0CFF]+")


def tokenize(text):
    text = unicodedata.normalize("NFC", text).lower()
    # sys.intern makes repeated words share one copy, which saves memory
    return [sys.intern(t) for t in TOKEN_RE.findall(text)]