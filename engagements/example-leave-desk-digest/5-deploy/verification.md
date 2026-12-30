---
release: dd95ffd10ba7accf1507c3ab1e628c1c4b089595510b41e1f73f37a9ca2befc6
verdict: pass
checked_on: 2027-01-25
---
# Verification: Leave Desk Monday digest

Fictional example. The date above is the date of the latest evidence used.

Version 1.0 has been live since 2027-01-18 and passes. It gave the right numbers on both side-by-side Mondays, so A can switch to it on 2027-02-01 as planned.

**Where the evidence comes from.** The live results are what the team reported in `notes.md`. We didn't see the laptops, an export or a digest ourselves.

## Live checks
| Acceptance criterion | Result | Evidence |
|---|---|---|
| All test cases in SPEC section 14 pass (T1 to T14, S1 to S10, P1 to P3, D1, D2) | Pass on both laptops | All 25 tests passed on A's laptop on 2027-01-18 and on B's (Python 3.10) on 2027-01-19 |
| Field names, date format and layout match the real export | Pass | A read them out on 2027-01-15. The script then read real exports on 2027-01-18 and 2027-01-25 without a change |
| Python 3.8 or newer on both laptops | Pass | A has 3.11, B has 3.10 |
| Counts are right on a real export, and A has explained every difference from the hand count | Pass | 2027-01-18: 61 cases, same as the hand count on every line. 2027-01-25: one difference. The hand count had missed a case and the script was right, checked by A and the lead |
| Late groups use calendar days, which was our reading (D-008) | Pass | The late line, including its three groups, matched the hand count on 2027-01-18 |
| Stops with no digest when a date can't be read, and names the case | Pass | A tried a file with a broken date on purpose. It stopped, named the case and printed no digest |
| The other stops (S1 and S4 to S10) | Pass in tests only | Not tried by hand on a laptop |
| Pastes into the email with nothing to change | Pass | A did this on 2027-01-18 |
| Names, employee IDs and leave type are never shown, and no file is written | Pass in tests only | Tests P1 to P3 passed on both laptops. Nobody reported checking this on a real export |
| B runs the script once on an export (SPEC section 10) | **Not confirmed** | The notes say B ran the tests and tried the hand count. They don't mention B making a digest with the script |
| Under 30 minutes a Monday | Not measured yet | No times were logged on the two Mondays. Stage 8 measures it |
| 0 wrong counts in the first 8 digests | Not measured yet | The count starts when the script's digest is the one sent, planned for 2027-02-01 |

## Rollback test
- **From 1.0 to the hand count: tested once, works with help.** There is no earlier version, so the hand count is the rollback. B counted by hand from an export on 2027-01-19 with the README steps. It worked, but B had to ask A how to open the JSON file in a sheet. A then added a line about it to the README on the team drive. Nobody has tried it with the new line and no help.
- **From a later version to an earlier one: not tested.** There is no second version yet. Test it when 1.1 is released, before anyone relies on 1.1.

## Still open
None of these makes the live version wrong, so they don't change the verdict.

| What | Why it matters | Who | By |
|---|---|---|---|
| B makes one digest with the script | B covers some Mondays and starts in February | B, with A | Before B covers a Monday |
| The README on the team drive differs from the one in the build folder | A's new line is only on the team drive. The next release would lose it, and the laptop copies may not have it | Lead sends the line to Nick. A and B copy the README again | Before 2027-02-01 |
| The approved `runbook.md` is out of date in three places, listed below | Someone new would follow the old answer | Nick decides on an update, because any edit needs a new approval | Before B covers a Monday |
| Nick is the only person who can change the code | If he is away when the export changes, the desk counts by hand until he is back: about 3 hours each Monday for A, "closer to 4" for B | Nick and the lead: name a second person, or accept the risk | Before the first code change |
| The lead makes the digest by hand if A and B are both out | Agreed, but not recorded as tried. The lead needs a case system login that can export | Lead | Before A and B are next both out |

**Use these answers instead of the runbook until it is updated:**
1. **Code changes** ("Fix" and "Gaps to close"): the lead asks Nick. The runbook says nobody is named.
2. **A and B both out** ("Gaps to close"): the lead makes the digest by hand. The runbook says nobody is set up.
3. **Counting by hand** ("Contain"): the runbook doesn't say how to open the JSON file in a sheet. A's line in the README on the team drive does.

The runbook's start times for the hand count, 7am for A and 6am for B, are now agreed with the team.
