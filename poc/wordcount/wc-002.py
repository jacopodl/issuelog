# PoC WC-002: count_words() counts words, not the gaps between spaces.
# It splits on a single space, so empty strings between repeated spaces are
# counted as words. OPEN: this PoC fails until the fix lands.
# EXPECT: contains: ALL TESTS PASSED

import sys
from pathlib import Path

# The code under test lives in example_project/, two levels up from this
# file (poc/wordcount/ -> tracker). Put it on the import path.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "example_project"))

from wordcount import count_words  # noqa: E402

fails = 0


def check(name, got, expected):
    global fails
    if got == expected:
        print("OK   ", name)
    else:
        print("FAIL ", name, "-- got:", got, "expected:", expected)
        fails += 1


check("empty text has no words", count_words(""), 0)
check("repeated spaces are one gap", count_words("a  b"), 2)
check("leading and trailing spaces", count_words(" a b "), 2)
check("control: two words", count_words("a b"), 2)

print("ALL TESTS PASSED" if fails == 0 else f"{fails} TEST(S) FAILED")
