---
version: 1.0
target: local (the laptops of coordinators A and B)
date: 2027-01-15
---
# Release notes: Leave Desk Monday digest 1.0

Fictional example. The company, team and numbers are made up to test this workspace. The date above is the date of the latest evidence used. Nothing has been released yet.

## What changes for the team
- **Coordinators A and B** run `python digest.py <export file>` instead of counting by hand. They still make the export, read the digest, paste it into the email, send it by 10am and delete the export.
- **The counting rules are written down**, in the README, so A and B get the same numbers. On hold is never late. On hold more than 14 days has its own line.
- **When something can't be counted safely, there is no digest.** The script names the case and the field. Someone fixes the case in the case system, exports again and reruns.
- **The lead and the three directors** still get a Monday email. It now has five fixed lines and ends with `Counted by digest.py 1.0`.
- **The team lead** owns the script. Coordinator B is the backup.

## Rollout
"Release" means the lead copies the folder to the team drive, and A and B copy it from there to their laptops. The steps are in `runbook.md`, under "Fix".

| When | Who | What is sent to directors |
|---|---|---|
| After Nick approves, before 2027-01-18 | The lead copies the folder. A and B copy it and run the tests | Nothing new |
| Monday 2027-01-18 | A counts by hand and runs the script on the same export | The hand count |
| Monday 2027-01-25 | The same again | The hand count |
| Monday 2027-02-01 | A switches, if both side-by-side Mondays passed | The script's digest |
| February | B starts, after running it once | The script's digest |

**A side-by-side Monday passes when** A has explained every difference between the two counts. Compare all five lines, including the three late groups, and do it before deleting the export: it can't be repeated afterwards.

**What would stop it.** The lead keeps the hand count going, and the switch waits, if:
- a difference can't be explained, or the script is the one that is wrong
- A's hand count groups late cases differently. Counting calendar days was our reading, not the team's words (D-008)
- the tests fail on a laptop
- the script stops on a real export for a reason that needs a code change

## Checks before release
| Check | Result |
|---|---|
| Build review | Pass, nothing to fix. It covers the current build log |
| Tests, on a fresh copy of the folder | 25 passed on Python 3.11.7, run for this release on 2026-12-27 |
| Tests on Python 3.10, B's version | **Not run.** That version isn't on this machine. The build log reports a pass on 3.8.20, and 3.11.7 passes here. B's own test run settles it |
| Field names, plain list, date format | Coordinator A read them out on 2027-01-15. They match what the script expects |
| Python on both laptops | A has 3.11, B has 3.10. The script needs 3.8 or newer |
| Tests on A's and B's laptops | **Not done.** Do it right after copying |
| A run on a real export | **Not done.** Happens on 2027-01-18, beside the hand count |
| B runs it once | **Not done.** Needed before B covers a Monday |
| B counts a small part of an export by hand | **Not done.** B may not know how to get the JSON file into a sheet, and the hand count is the fallback |
| Security | The security contact agreed to these terms on 2027-01-12: local only, no files with record data. That was before the design was written (D-003). The team drive holds the script only, never an export |

## Known limits
- **A late stop can miss 10am.** The fallback is the hand count, which takes A about 3 hours and B "closer to 4". Run the script first thing. The runbook says when to start counting.
- **Nobody is named to change the code.** The lead owns the script and approves changes, but nothing says who on the desk can edit Python. Until someone is named, any stop that needs a code change means counting by hand.
- **Version 1.0 has nothing to roll back to** except the hand count.
- **Only A and B will have it.** If both are out, nobody is set up to make the digest.
- **The script trusts the export.** It can't tell if the file is old or incomplete. A mistyped year in a due date, such as 0227, counts as more than 14 days late with no warning.
- **A wrong digest found later usually can't be rerun,** because the export is deleted after sending.
- **It shows one problem at a time.** Several bad cases mean several rounds of fixing and exporting.
- **The targets are not measured yet:** under 30 minutes a Monday, and 0 wrong counts in the first 8 digests.
