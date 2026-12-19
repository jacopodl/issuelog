# <Project name>: issue tracker

Bugs, defects and known issues of <Project name>, tracked component by
component. Each finding has a stable ID, a severity and a status
(OPEN · PARTIAL · FIXED · WONTFIX), and runnable proofs of concept live in
[`poc/`](poc/).

> **Read [GUIDE.md](GUIDE.md) before filing or changing anything.** It defines
> the format, the testing method and the rules for working with several agents.
> Tools: `python tools/il.py --help` (Python 3.8+, any OS). After a rebuild,
> `python tools/il.py run` checks that fixed bugs stay fixed, and
> `python tools/il.py check` that this tracker is consistent.

<!-- issuelog:example:begin -->
> **About issuelog.** This is a template for a Markdown issue tracker that
> agents and humans share: copy it into your project (as `issues/`, for
> example), then follow [GUIDE.md](GUIDE.md) §0. It comes with Python tools
> (standard library only) that check the format, run the proofs of concept,
> coordinate several agents and generate a static status site and a badge.
> Everything in this note goes away with `init`.
>
> **This tracker still holds the guided example** (`wordcount.md`,
> `example_project/`, `poc/wordcount/`). Read it to see the format, then
> remove it for good with `python tools/il.py init --name "<your project>"`
> before filing real issues.
<!-- issuelog:example:end -->

## Index

<!--
Generated: do not edit the table by hand. 'python tools/il.py index'
rebuilds it from the component files (GUIDE.md §9), and the commands that
add components or findings run it for you.
-->

| File | Component | Findings (open/total) |
|---|---|---|
| [wordcount.md](wordcount.md) | `example_project/wordcount.py` (guided example, deleted by `il.py init`) (prefix `WC`) | 1/3 (+1 WONTFIX) |

## Top priorities

<!--
Critical and High findings and quick wins, one line each:
- **ID**: one-line summary
When one closes, strike it and keep it:
- ~~**ID**: summary~~ *(FIXED YYYY-MM-DD, how)*
-->

<!-- issuelog:example:begin -->
- ~~**WC-001**: `longest_word` raises `ValueError` on text without words~~ *(FIXED 2026-12-18, `max()` gets a default)*
- **WC-002**: `count_words` counts gaps as words (quick win: a one-word fix)
<!-- issuelog:example:end -->

## Review log

<!--
Append-only, oldest first:
- YYYY-MM-DD: <scope> (<tools, revision>): <what was filed, closed or found clean>
Claim a component for a long task with:
- YYYY-MM-DD: <component>: in-progress (<agent>)
and replace "in-progress" with the outcome when done.
-->

<!-- issuelog:example:begin -->
- 2026-12-18: guided example `example_project/wordcount.py` (Python 3, any OS): WC-001 filed and FIXED; WC-002 found while checking it (OPEN, fix verified by probe); WC-003 found while checking WC-002 and closed as WONTFIX (intended behavior). New PoCs `poc/wordcount/wc-001.py` (passes) and `wc-002.py` (fails until the fix lands).
<!-- issuelog:example:end -->
