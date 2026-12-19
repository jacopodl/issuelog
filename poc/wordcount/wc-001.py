# PoC WC-001: longest_word() returns "" for text without words.
# max() of an empty sequence used to raise ValueError. Fixed; this PoC must
# keep passing.
# EXPECT: contains: ALL TESTS PASSED

import sys
from pathlib import Path

# The code under test lives in example_project/, two levels up from this
# file (poc/wordcount/ -> tracker). Put it on the import path.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "example_project"))

from wordcount import longest_word  # noqa: E402

fails = 0


def check(name, got, expected):
    global fails
    if got == expected:
        print("OK   ", name)
    else:
        print("FAIL ", name, "-- got:", repr(got), "expected:", repr(expected))
        fails += 1


check("empty text", longest_word(""), "")
check("only spaces", longest_word("   "), "")
check("control: one word", longest_word("issuelog"), "issuelog")
check("control: first of the longest", longest_word("ab cd e"), "ab")

print("ALL TESTS PASSED" if fails == 0 else f"{fails} TEST(S) FAILED")
