---
repo: leave-desk-digest/
commit: in this folder
verify: python -m unittest test_digest (run inside leave-desk-digest/)
verdict: pass
---
# Build log: Leave Desk Monday digest

Fictional example. All test data is made up. Built here without the factory, one punchlist item at a time, in order.

## Built
| Item | Result | Notes |
|---|---|---|
| p01 Print the correct digest | done | `digest.py`. The output for T1 to T14 matches SPEC section 4 exactly. P1, P3, D1 and D2 pass, and `python digest.py --help` exits 0. The tests and the script were written together, so these tests were never seen failing |
| p02 Stop with a clear message and no digest | done | S1 to S10 and P2. The tests were written first and seen failing, then passed. One extra test was already passing: it checks that a future hold date is ignored on a case that isn't on hold. So was the one for a mistyped `--date` |
| p03 README for a covering coordinator | done | `README.md`. Its test was seen failing first. Nobody from the team has tried to follow it |

**Points from "Worth knowing" in the design review**

| Point | What was done |
|---|---|
| 1. Security agreed to terms, not to this design | Nothing to build. The script stays inside those terms: it opens one file for reading, writes none and has no network code |
| 2. The export's layout could differ | The script stops if the file isn't a plain list of cases (tested). The README says to ask coordinator A about the layout |
| 3. Byte order mark | Files with one are read normally (tested) |
| 4. Changing the constants could break the tests | Test data is made from the constants. All 25 tests also passed on a copy with a renamed due date field and dates like 01/11/2027 |
| 5. A mistyped `--date` | A date that isn't real prints an error and no digest (tested). The README says to check the date on the first line, because a wrong but real date gives no warning |

## Verify output
Run on 2026-12-27 with Python 3.11.7. Exit code 0.
```
.........................
----------------------------------------------------------------------
Ran 25 tests in 3.416s

OK
```
The same 25 tests passed on Python 3.8.20, the oldest version the spec allows for.

## Different from the spec
No change to scope, counting rules or a `DECISIONS.md` entry. The factory's `.loop/artifacts/` proof files don't exist, because the factory wasn't used; the output above is the proof.

The spec didn't cover these, so the builder chose. Nobody has approved them separately:
- An unreadable `--date` exits 2, not 1, with Python's usual usage message. Nothing is printed to stdout.
- If an export has several problems, the message names only the first. The coordinator may need more than one round of fixing and exporting.
- A case number that isn't text or a whole number stops the script, so nothing unexpected is printed in its place.
- Case numbers are listed in the order they appear in the export.

## Known limits
- **Never run on a real export.** The field names, date format and plain-list layout are assumed. Coordinator A must confirm them before first use. If the names or layout are wrong, the script stops. A wrong date format also stops it, unless a date can be read both ways, such as day and month swapped.
- **Python on A's and B's laptops is not confirmed.** It must be 3.8 or newer.
- **The script trusts the export.** It can't tell if the file is old or incomplete, or if a readable date is wrong. The coordinator's read before sending is the check.
- **A case number is printed as it is.** If someone typed a name in that field, the name would appear in the digest.
- **The time and error targets are not measured yet.** That needs real Mondays.
