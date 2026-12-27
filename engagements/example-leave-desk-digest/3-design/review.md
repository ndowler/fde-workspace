---
verdict: pass
reviewed: 8474a48387ccea2c
---
# Review

## What I checked
I read `SPEC.md`, `DECISIONS.md`, `PUNCHLIST.md` and `notes.md` in this folder, everything in `context/`, `policies/sensitivity.md`, and the stage 3 and 4 rules.

- **Right problem.** The spec builds the approved rank 1 candidate. The approval in `approvals.md` still matches the current build order (`44ecc88be1fa7da2`). It covers both pains: the 3 hours, and the unwritten on-hold rule.
- **Counting rules.** Every rule in SPEC section 5 traces to a dated team answer, except calendar days for lateness, which D-008 labels as our reading. All four unsettled cases in the pain map now have an answer from 2027-01-13.
- **Sample output.** I recomputed T1 to T14 from the section 14 dates with a throwaway script. It matches section 4: 14 cases (7, 5, 2), 6 late (3, 2, 1), T10 over 14 days on hold, T12 and T13 with no due date, T11 with no hold date. The weekdays are right too.
- **Targets.** All three reuse the baseline measures and match `baseline.md`. The time and error targets were agreed on 2027-01-13. The spec says plainly that the cause of the third wrong digest is unknown.
- **Hosting.** `local` is allowed for restricted data, and the design meets the policy's definition: it runs for someone who already has the data, sends nothing and writes no record-level data. The security review is recorded in D-003.
- **Failure and privacy.** Bad input stops the script with no digest. Messages leave out bad values, and tests P1 to P3 check for leaks and written files.
- **One-way doors.** D-002 to D-006 are marked as proposed. None is presented as Nick's decision.
- **Punchlist.** Each item has one outcome, a full scope, its order and a command to prove it. A fresh agent could build all three without asking.
- **Workspace check.** `python fde.py check` listed only the missing `review.md`.

No product code exists yet, so nothing in the design has been run.

## Must fix
None

## Worth knowing
1. **Security agreed to terms, not to this design (D-003).** The agreement of 2027-01-12 came before the spec. Approving the spec accepts it as the review the policy requires. Nick should make that choice knowingly.
2. **The real export could differ by more than field names (SPEC section 12).** The open question covers names and date format only. If the cases sit inside an outer object instead of a plain list, changing the constants won't help and the code must change. The script would stop, not miscount. Ask A about the overall layout in the same conversation.
3. **A byte order mark would stop every run (SPEC section 6).** Some Windows exports start a file with one. On this machine Python rejected such a file as invalid JSON until it was opened as `utf-8-sig`. The spec doesn't name an encoding. The builder should open the file that way, which also reads ordinary UTF-8.
4. **Changing the constants could break the tests (SPEC sections 5, 10 and 12).** If the tests type the assumed field names and date format by hand, correcting them later fails the release check. The builder should make the test data from the constants in `digest.py`.
5. **A mistyped `--date` isn't covered (SPEC section 4, flow 3).** The spec doesn't say what an unreadable date does, and a valid but wrong date changes the late counts. The date on the first line is the only guard, so the README should tell the coordinator to check it.
