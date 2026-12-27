---
date: 2027-03-16
---
# Harvest: Leave Desk Monday digest

Fictional example. The company, team and numbers are made up to test this workspace. The date above is the date of the latest evidence used.

**In short:** two pieces go to the library and three results go to evidence. Two stage rule changes are proposed for Nick. There is no case study, because the results aren't real.

## After-action review
- **Supposed to happen:** Coordinators A and B make the Monday digest in under 30 minutes instead of about 3 hours. No wrong counts in the first 8 digests. The lead wanted it before the end of January 2027.
- **What happened:**
  - Version 1.0 went live on 2027-01-18. Directors got the script's digest from 2027-02-01.
  - A averages 20 minutes over 6 digests. B's one digest took 48. Two of the 7 digests took more than 30 minutes.
  - No director has noticed a wrong count in 7 digests. The 8th is due 2027-03-22, so the error target isn't decided yet.
  - On 2027-03-01 A ran the previous week's export by mistake and noticed before sending. That export holds names, employee IDs and leave types, and should have been deleted a week earlier.
- **Why the gap:**
  - **Both slow Mondays needed a second run.** One had a bad date in a case, and stopping there is what the script is meant to do. The other was the old file.
  - **We knew the script couldn't spot an old file, and gave no check that would.** The spec, build log and release notes all say so. The runbook says to export "today" and to check that the first line shows today's date. The script prints today's date whatever file it reads, so that check passes with an old one.
  - **Deleting the export depends on someone remembering.** The step was written down and was still missed once.
  - **The runbook has been wrong in three places since January.** Going live answered questions it still shows as open, such as who changes the code. The corrections went into `verification.md`, which someone in a hurry won't open.
- **What changes next time:**
  - A limit the tool can't detect gets a step in the runbook that would catch it (proposed below).
  - The runbook is corrected before the deploy stage closes (proposed below).
  - Time the side-by-side Mondays. Nobody did, so we can't tell the script's saving from the up to 40 minutes A could have saved just by no longer opening on-hold cases.
  - Ask about holidays when mapping weekly work. Nobody did, and a director asked why one digest was dated Tuesday.

**What to repeat:** asking what the dashboard was for. The ask was "we need a dashboard", and a script for the email they already send was enough.

## Pieces
| Piece | Reusable or team-only | Why |
|---|---|---|
| Reading a restricted export safely: keep only named fields, stop without showing values, test for leaks (parts of `digest.py` and `test_digest.py`) | Reusable, `kind: code`, `proven_by: 1` | Nothing in it depends on leave cases. The benefits and onboarding leads both said they send a Monday count email |
| Side-by-side check before a script replaces a hand count | Reusable, `kind: pattern`, `proven_by: 1` | It tested our calendar-day reading on real cases, and found a case the hand count had missed |
| Counting rules, statuses, late groups and the digest's wording | Team-only | They are the Leave Desk's own rules. Onboarding has no hold status. The spec listed grouping by days late as reusable, but it is three lines of code and the groups are A's |
| `digest.py` as a whole, and its README | Team-only | The rules above run all through it, and the security agreement covers this desk only |
| Runbook | Team-only | It is built around this script's messages, and three answers in it are out of date |
| `playbooks/monday-checks.md` | Team-only | The lead hasn't confirmed the holiday rule, and nobody has reported using it. Its old-file checks go into the first library entry as a warning |
| `playbooks/first-digest-with-a.md` | Team-only | The notes don't say the session took place, so there is nothing to show it works |
| Enablement plan and messages | Team-only | Written for these people and dates |

**For the librarian: reading a restricted export safely**
- **Copy from `digest.py`:** `stop`, `read_cases`, `text`, `read_date`, the checks at the top of the loop in `make_digest` (case number, duplicate, status), and the `sys.stdout.reconfigure` line in `main`. Replace the Leave Desk field names and statuses with placeholders.
- **Copy from `test_digest.py`:** the made-up private values, `assertPrivate`, P1 to P3, the stop tests, and the byte order mark and unprintable case number tests.
- **Include the last line of the digest,** `Counted by digest.py 1.0`. It shows in the sent email whether the script was used, and which version, without a log.
- **Watch out for:**
  - Each new team needs its own security review and its own counting rules. An approved message in `7-operate/outbox/2-lead.md` asks the lead not to pass this script to the benefits lead yet.
  - It can't tell an old export from a new one. Delete old exports and check the file's date before each run.
  - A date with a mistyped year, such as 0227, is accepted with no warning.
  - Case numbers are printed as they are. A name typed in that field would show.
  - It shows one problem at a time, so several bad cases mean several reruns.

**For the librarian: side-by-side check**
- **How:** the person who knows the rules counts by hand and runs the script on the same export. They compare every line and explain every difference before deleting the export, because it can't be repeated afterwards. The hand count is what gets sent until the script passes. Here that took two Mondays.
- **Watch out for:** when the counts differ, don't assume the hand count is right. Time both counts, which we didn't do. If an export should have been deleted, don't keep it to repeat the check.

## Evidence
All three come from `context/8-measure/impact.md`. The metric names are the provisional ones in `evidence/success-metrics.md`. Each title must say the example is fictional.

| Metric | Result | Caveats to keep with it |
|---|---|---|
| time-returned | Coordinator A's Monday digest went from 3h00 on average (4 logged Mondays) to 20 minutes (6 digests) | 2 of all 7 digests took more than 30 minutes. Up to 40 of the 160 minutes saved didn't need a script. Looking up missing due dates may have moved outside the timed part. The times are the team's own. It hasn't paid back its hours: 16 saved, at least 21 spent. Nobody measured whether A has more time for cases, so don't claim it |
| quality | Wrong counts a director noticed: 3 of the last 8 digests before, 0 of 7 since | **Interim.** The target covers 8 digests, and the 8th is due 2027-03-22. B also got the written rules in January, which might have fixed most of it alone. A had at most 1 wrong in 6 before, so 6 clean ones prove little. It counts only errors a director notices |
| adoption | Both people who make the digest use the script, for 7 of 7 digests since 2027-02-01 | Two people, and B has made one digest. The other coordinators don't make it |

**Not evidence**
- **reuse:** one team uses it. The benefits lead asking for a copy is interest, not use.
- **enablement:** A and B can run it, but as far as the notes say, only Nick can change it.
- **A yearly saving:** `impact.md` doesn't give one, and six digests are too few to project from.

## Proposed stage rule changes
Both go in `stages/5-deploy/CLAUDE.md`, under "Rules", after the line that starts "The runbook must work for someone who has never seen the tool". Nothing has been changed. Nick accepts or rejects each one.

**1. Known limits become steps**

> - For each known limit the tool can't detect itself, such as an old input file, put a step in the runbook's "Run it" that would catch it. A check that passes whatever the input is doesn't count.

*Would have changed:* 2027-03-01. Checking the file's date before the run would probably have caught the old export. That Monday took 31 minutes, with two runs.

**2. The runbook is right before the stage closes**

> - If going live changes an answer in `runbook.md`, correct it there and ask Nick to approve it again before this stage closes. Listing the correction in `verification.md` isn't enough.

*Would have changed:* the three out-of-date answers would have been fixed in January. The support log says they were still there after the first six weeks.

## Case study angle
None. The team and its numbers are made up, so presenting this as a result would be false. It can serve as a sample of the method if it is clearly labelled fictional. For a real engagement with the same shape, the angle would be: a team asks for a dashboard, and what helps is a small script for an email they already send, plus a rule that only one person knew. The honest part would be the most useful: some of the saving came from dropping a habit, not from the script.
