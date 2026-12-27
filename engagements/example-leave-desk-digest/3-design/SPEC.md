---
candidate: Stop building the Monday digest by hand
hosting: local
date: 2027-01-13
---
# SPEC: Leave Desk Monday digest

Fictional example. The company, team and numbers are made up to test this workspace. The date above is the date of the latest evidence used.

## 1. Summary
A small Python script on the coordinator's laptop reads the JSON export of open leave cases and prints the Monday digest as plain text. The coordinator reads it, pastes it into the usual email and sends it. The script applies the counting rules that lived in coordinator A's head, so A and B get the same numbers. It uses only case number, status, hold date and due date. It never prints names, employee IDs or leave type, writes no files and sends nothing. If it meets something it can't count safely, it stops and prints no digest.

## 2. Users and jobs to be done
- **Coordinator A, most Mondays:** get correct counts without three hours of sorting and opening cases, then read them before they go out.
- **Coordinator B, when covering (2 of the last 8 Mondays):** get the same counts A would, without knowing unwritten rules.
- **Team lead and three HR directors:** read the email by 10am Monday and trust it. The one director we spoke to reads the late number and the over-14 number. They never touch the script.
- **Team lead, after launch:** owns the script. Coordinator B is the backup.

## 3. Goals, success metrics, non-goals
| Measure | Baseline | Target |
|---|---|---|
| Time spent | 3h05 for one digest (timed once); 3h00 average over the 4 Mondays A logged | Under 30 minutes a Monday |
| Volume | 1 digest a week covering about 60 open cases (58 to 63 over 5 exports) | No change: 1 digest a week, every case in the export counted |
| Error rate | 3 of the last 8 digests had a wrong count that a director noticed | 0 wrong counts in the first 8 digests |

The team agreed the time and error targets on 2027-01-13. Measure all three the way `baseline.md` describes.

**Goals**
- The same export and date always give the same digest, whoever runs it.
- No digest is better than a wrong one. From the team's 2027-01-13 answers: "I'd rather have nothing than a wrong one".

**Non-goals**
- A dashboard, a schedule, or sending the email.
- Fixing or guessing dates. The script lists the cases; a person fixes them in the case system.
- Paperwork chasing and the policy FAQ (ranks 2 and 3 in the build order).

**Limit on the error target.** At least 2 of the 3 wrong digests came from on-hold cases counted as late, which the script prevents. The cause of the third isn't known, so we can't claim the script prevents it.

## 4. Core flows
**1. Make the Monday digest.** The coordinator exports open cases as JSON, then runs `python digest.py <export file>`.
- Prints the digest in the format below, dated today, and exits 0.
- Counts follow the rules in section 5 and pass every test in section 14.
- Opening on-hold cases one by one is no longer needed. The team confirmed the hold date column can be trusted (A checked 12, all matched).

```
Leave Desk digest, as of Monday 2027-01-11

- Cases in the export: 14 (7 open, 5 on hold, 2 pending review)
- Late: 6 (3 are 1-7 days late, 2 are 8-14, 1 is more than 14)
- On hold more than 14 days: 1 (T10)
- Missing a due date: 2 (T12, T13)
- On hold with no hold date: 1 (T11)

Counted by digest.py 1.0
```

This is the exact output for test cases T1 to T14. To keep the wording simple in code, the late line always reads `N are 1-7 days late, N are 8-14, N are more than 14`, except that a count of 1 uses "is". A line with a zero count still prints, without brackets, for example `- Missing a due date: 0`.

**2. Read and send.** The coordinator reads the digest, pastes it into the email and sends it by 10am. The script has no way to send.
- The text pastes as is, with nothing to reformat or remove.
- After sending, the coordinator deletes the raw export, as A does now.

**3. Redo a past Monday.** `python digest.py <export file> --date 2027-01-04`
- Ages are counted to that date, and the first line shows it.
- The file must be the export from that Monday. The date changes how days are counted, not which cases are in the file or their status. The script can't detect the wrong file, so `--help` and the README say this. Because A deletes the export after sending, a redo works only while that Monday's file still exists.

**4. Stop instead of guessing.** On any problem in section 6, the script prints one clear message to stderr, prints nothing to stdout, and exits 1.
- The message names the case number and the field, never the bad value, because the value could be personal data.
- The coordinator fixes the case in the case system, exports again and reruns.

## 5. Data model
Nothing is stored. One case, in memory, while the script runs:

| Field | JSON key (assumed, see section 12) | Sensitivity | Use |
|---|---|---|---|
| Case number | `case_number` | internal | Printed where the digest lists a case |
| Status | `status` | internal | Counted |
| Hold date | `hold_date` | internal | Days on hold |
| Due date | `due_date` | internal | Days late |
| Opened date, coordinator | not read | confidential | None |
| Employee name, employee ID, leave type | not read | restricted | None. The script picks the four fields above by name and drops the rest as soon as the file is parsed |

The four key names, the date format (`%Y-%m-%d`) and the three statuses are constants at the top of `digest.py`.

**Counting rules.** "Days" are calendar days up to the digest date.

| Rule | Source |
|---|---|
| Every case counts once under its status: `open`, `on hold` or `pending review`. Ignore letter case and outer spaces | Statuses confirmed 2027-01-11 |
| Late = status is `open` or `pending review`, and the due date is before the digest date. Due today is not late | Confirmed 2027-01-05 and 2027-01-13 |
| Late groups: 1-7 days, 8-14, more than 14 | Confirmed 2027-01-11. Calendar days is our reading, see D-008 |
| `on hold` is never late, even past its due date | Confirmed 2027-01-05 |
| On hold more than 14 days gets its own line, counted from the hold date. Exactly 14 is not shown, 15 is | Confirmed 2027-01-11 |
| `on hold` with no hold date: counted as on hold and listed | Confirmed 2027-01-11 |
| No due date, any status: counted under its status, never late, and listed | Confirmed 2027-01-13 |
| A hold date on a case that isn't on hold is ignored | Follows from the rules above |

**Retention.** The script keeps nothing. The raw export stays the coordinator's to delete after sending. The sent email is kept as it is today.

## 6. Integrations
| What | Direction | Auth | Failure behavior |
|---|---|---|---|
| Case system | In, by a JSON file a coordinator exports by hand | The coordinator's own login. The script has none | See below |
| Email | Out, by copy and paste | The coordinator's own mailbox | Not the script's concern |

The script stops, as in flow 4, when:
- the file is missing, isn't JSON, isn't a list of cases, or has no cases in it
- one of the four expected fields is absent from every case (the message names it, so a renamed column can't pass as 60 blank dates). A field that is there but blank counts as present
- a case has no case number (the message gives its position in the file), or a case number appears twice
- a status isn't one of the three known ones
- a hold date or due date is filled in but can't be read
- an on-hold case has a hold date after the digest date

A blank, null or absent hold date or due date on a single case is a missing date, not a failure.

## 7. Architecture
```mermaid
flowchart LR
    CS[Case system] -->|coordinator exports JSON by hand| F[Export file on laptop]
    F --> S[digest.py: keep 4 fields, check, count]
    S -->|plain text| P[Coordinator reads it]
    S -->|problem: message, no digest| X[Fix the case, export again]
    P -->|paste and send| E[Email to lead and 3 directors]
```

One folder, three files:
- `digest.py`: the script
- `test_digest.py`: the test cases in section 14, with made-up data written in the file
- `README.md`: how to run it, the counting rules in plain words, and what to do when it stops

## 8. Stack
- Python, standard library only (D-002). No packages, so there is nothing to install.
- Runs on the laptop, no server (D-003). No database or saved files (D-004).
- JSON file in, printed text out (D-005).
- No AI model (D-012). The rules are fixed, so a model would add risk and nothing else.

## 9. Security and access
- **Who sees what.** Only coordinators, who already have the export, run the script. The lead and directors see only the email: counts and case numbers.
- **Privacy.** Names, employee IDs and leave type never reach the screen, a message or a file. Errors never show a Python traceback or a value from the file.
- **No network and no files written.** The script opens one file, for reading.
- **Audit trail.** The sent email records who sent it and when, the digest date and the script version. No separate log is kept (D-010).
- **Human approval.** Nothing goes out until a coordinator has read it and sent it.
- **Escalation.** If a stop can't be cleared in time for 10am, the coordinator tells the lead and counts by hand using the rules in the README. The lead decides any new rule.
- **Security review.** The security contact agreed on 2027-01-12: local only, no files with record data. See D-003 for what that agreement does and doesn't cover.

## 10. Hosting, CI/CD and ops
- **Hosting.** `local`: the laptop of a coordinator who already has the data.
- **Release.** Run `python -m unittest test_digest`. If it passes, copy the folder to A's and B's laptops. There is no pipeline, because there is no server.
- **First use.** On one Monday, A makes the digest by hand and with the script, and explains every difference before the script's version is used. B should also run it once, since B covers.
- **Rollback.** Keep the previous folder and go back to it. Failing that, count by hand with the written rules.
- **Changes.** The lead owns the script and approves any rule change. Each change updates the rule, its test, the README and the version number together.
- **Monitoring.** None is needed for a script that a person runs and reads. The lead checks the first 8 digests for wrong counts, as in the baseline.

## 11. MVP vs. later
**MVP:** everything above.

**Later, only if asked:** the benefits and onboarding desks; CSV input; reading straight from the case system, if IT ever allows a login.

## 12. Open questions
None blocks approval or the build. Both must be answered before first use.

| Question | Owner | Blocks |
|---|---|---|
| What are the exact JSON field names and date format in the export? Nobody has given them. The spec assumes the names in section 5 and dates like 2027-01-11. A can read out the field names without sharing any case. If they differ, change the constants. If the guess is wrong, the script stops and doesn't miscount | Coordinator A | First use |
| Which Python version is on A's and B's laptops? The script avoids anything newer than 3.8 | Coordinators A and B | First use |

## 13. Reusable vs. team-only
The library is empty, so nothing was reused.

- **Reusable:** keeping only named fields, stopping without showing values, grouping by days late, and the privacy tests. The benefits and onboarding leads both said they send a Monday count email too.
- **Team-only:** the field names, the three statuses, the 14-day hold line and the rule that a hold is never late. Onboarding has no hold status.

Build it for the Leave Desk only. Keeping the team-only values as constants is enough; no settings file until a second desk asks.

## 14. Test cases
Digest date 2027-01-11 for all. Every case in the tests is made up. **Pass mark: all of them.** There is no model, so there is no partial score.

**Counted together as one export (expected output in section 4)**

| Case | Status | Hold date | Due date | Expected |
|---|---|---|---|---|
| T1 | open | | 2027-01-11 | Due today: not late |
| T2 | open | | 2027-01-10 | 1 day: in 1-7 |
| T3 | open | | 2027-01-04 | 7 days: in 1-7 |
| T4 | open | | 2027-01-03 | 8 days: in 8-14 |
| T5 | open | | 2026-12-28 | 14 days: in 8-14 |
| T6 | open | | 2026-12-27 | 15 days: in more than 14 |
| T7 | pending review | | 2027-01-10 | Late, in 1-7, same as open |
| T8 | on hold | 2027-01-04 | 2026-12-27 | Past due but on hold: not late |
| T9 | on hold | 2026-12-28 | 2027-02-01 | 14 days on hold: not in the over-14 line |
| T10 | on hold | 2026-12-27 | 2027-02-01 | 15 days on hold: in the over-14 line |
| T11 | on hold | | 2027-02-01 | Counted as on hold, listed as having no hold date |
| T12 | on hold | 2027-01-04 | | Counted as on hold and listed as missing a due date |
| T13 | open | | | Not late, listed as missing a due date |
| T14 | pending review | 2026-12-01 | 2027-02-01 | Old hold date ignored: in no late or over-14 line |

**Must stop: exit 1, nothing on stdout, message names the case number where there is one**

| Test | Export has |
|---|---|
| S1 | A status of `escalated` |
| S2 | A due date of `13/45/2027` |
| S3 | A hold date that can't be read |
| S4 | An on-hold case with a hold date of 2027-01-12 |
| S5 | The same case number twice |
| S6 | A case with no case number |
| S7 | No `due_date` field on any case |
| S8 | An empty list |
| S9 | A file that isn't JSON |
| S10 | No file at that path |

**Privacy and dates**

| Test | Expected |
|---|---|
| P1 | T1 to T14 each carry a made-up name, employee ID and leave type. None appears in stdout or stderr |
| P2 | S1 to S3 with a made-up name as the bad value: the name doesn't appear in stdout or stderr, and there is no traceback |
| P3 | The folder holding the export has the same files, with the same contents, after a run |
| D1 | T2 alone with `--date 2027-01-10`: not late, and the first line reads `Sunday 2027-01-10` |
| D2 | No `--date`: the first line shows today's date |
