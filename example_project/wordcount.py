"""Guided example: a tiny module with known bugs, tracked in wordcount.md.

Deleted by 'python tools/il.py init'.
"""


def count_words(text):
    """Return the number of words in text.

    WC-002 (OPEN): splitting on a single space counts the empty strings
    between repeated spaces, so "" gives 1 and "a  b" gives 3.
    """
    return len(text.split(" "))


def longest_word(text):
    """Return the longest word of text, or "" when there is none.

    WC-001 (FIXED): max() of an empty sequence raised ValueError; the
    default="" argument handles text without words.
    """
    return max(text.split(), key=len, default="")
