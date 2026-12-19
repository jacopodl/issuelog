# wordcount: bug report

**Component:** `example_project/wordcount.py` (guided example, deleted by `il.py init`) · **ID prefix:** `WC`
**PoCs:** [`poc/wordcount/`](poc/wordcount/) · **Last reviewed:** 2026-12-18
**Status:** OPEN · PARTIAL · FIXED · WONTFIX, see [GUIDE.md](GUIDE.md).

---

## WC-003: Hyphenated words count as one word
**Severity:** Info · **Status:** WONTFIX (2026-12-18) · **Location:** `example_project/wordcount.py:13` (`count_words`)
**Found:** 2026-12-17 · example revision · any OS, Python 3.8+ · **Reproducibility:** always
**Related:** found while checking WC-002

**Intended behavior.** The maintainer's answer: "A hyphenated compound such as
*well-known* is one word in the texts we count. Splitting it would make the
counts disagree with every word processor." No change, and no PoC: a PoC
would only pin the current behavior, which is not a defect.

<details><summary>Original report</summary>

`count_words("a well-known fact")` returns 3, treating `well-known` as one
word. Some style guides count it as two.

</details>

---

## WC-002: `count_words` counts the gaps between repeated spaces as words
**Severity:** Medium (silent wrong result) · **Status:** OPEN · **Location:** `example_project/wordcount.py:13` (`count_words`)
**Found:** 2026-12-16 · example revision · any OS, Python 3.8+ · **Reproducibility:** always
**Related:** found while checking WC-001

`count_words` splits its text on a single space. `str.split(" ")` returns an
empty string between two consecutive spaces and at each end of a text that
starts or ends with a space, and every empty string is counted as a word:

```python
return len(text.split(" "))
```

So `count_words("")` is 1, `count_words("a  b")` is 3 and
`count_words(" a b ")` is 4. Any text with irregular spacing, which is most
text pasted from elsewhere, is overcounted.

**PoC:** [`poc/wordcount/wc-002.py`](poc/wordcount/wc-002.py): the empty
text, a double space, leading and trailing spaces, and a control
(confirmed live: 3 of 4 checks fail).

**Fix:** split on runs of whitespace with `text.split()` (no argument), which
drops empty strings. Verified by probe (local copy, then reverted): the PoC
passes 4/4.

---

## WC-001: `longest_word` raises `ValueError` on text without words
**Severity:** High (crash) · **Status:** FIXED (2026-12-18) · **Location:** `example_project/wordcount.py:22` (`longest_word`)
**Found:** 2026-12-15 · example revision · any OS, Python 3.8+ · **Reproducibility:** always

**Fix verified (confirmed live).** `max()` now receives `default=""`, so a
text without words returns the empty string instead of raising:

```python
return max(text.split(), key=len, default="")
```

[`poc/wordcount/wc-001.py`](poc/wordcount/wc-001.py) passes 4/4: the empty
text and a text of spaces return `""`, the two controls are unchanged.

<details><summary>Original report</summary>

**Severity:** High (crash) · **Status:** OPEN · **Location:** `example_project/wordcount.py:22` (`longest_word`)

`longest_word("")` raises `ValueError: max() arg is an empty sequence`, and so
does any text made only of whitespace: `max()` gets an empty list from
`text.split()`.

**PoC:** `longest_word("")` (confirmed live: `ValueError`).

**Fix:** pass `default=""` to `max()`.

</details>

---
