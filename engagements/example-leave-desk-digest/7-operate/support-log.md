---
window: 2027-02-01 to 2027-03-08
verdict: pass
---
# Support log: Leave Desk Monday digest

Fictional example. The company, team and numbers are made up to test this workspace. Everything here comes from the support notes in `notes.md`. We didn't see the laptops, an export or a sent digest. No window length was agreed, so the window is the dates the notes cover.

**Pass.** Six digests were made and the notes report no wrong one sent. No bugs came up, so there is no `PUNCHLIST.md` and the script stays at 1.0. Three of the six Mondays had nothing to report.

**The one to act on:** on 2027-03-01 last week's export was still on a laptop. It holds names, employee IDs and leave types, and should have been deleted after sending. It also nearly became that week's digest.

## Issues
| Date | Type | What happened | Severity | Action | Status |
|---|---|---|---|---|---|
| 2027-02-08 | data | The script stopped on one case with a due date it couldn't read. It was B's first time alone | Low | Contained as the runbook says: B fixed the date in the case system, exported again and reran. B asked if that was right, and it was | closed |
| 2027-02-16 | training | Monday was a holiday, so A made the digest on Tuesday. The date on top was correct, but a director asked why it said Tuesday | Low | Answer for the director drafted in `outbox/2-lead.md`. Holiday rule added to `playbooks/monday-checks.md`, for the lead to confirm | open |
| 2027-03-01 | training | A ran the script on last week's export by mistake, and noticed because the case count matched the week before. The old export hadn't been deleted | Medium: restricted data kept too long, and a near miss. No sign it left the laptop | Contain: `outbox/1-coordinator-a.md` asks A to delete old exports and check the digest sent that day. Then the cause: two checks added to `playbooks/monday-checks.md`. Follow-up in notes.md on 2027-03-16 confirmed deletion and the correct digest | closed |
| 2027-03-01 | request | A asked if the script could say when the export was made. The export has no such field, but the file has a date | Low | Candidate 1 below. Until then, A and B check the file's date by eye | open |
| Not dated | request | The benefits lead asked the team lead for a copy | Low | Candidate 2 below. `outbox/2-lead.md` asks the lead not to pass it on yet | open |

## Patterns
- **Nothing has come back twice yet.** Bad dates and holidays will, and both now have written steps.
- **Using the wrong file is the main risk left.** The script can't tell an old export from a new one, which was a known limit at release. A caught it because the counts matched. If they had differed by a few cases, that check would have missed it. Deleting each export after sending removes most of the risk.
- **Stopping works.** The one bad date led to a fixed case, not a wrong digest.

**Left over from deployment.** The support notes don't say whether these were done:
- the line A added to the README on the team drive was sent to Nick
- the lead's login can export open cases
- someone other than Nick can change the code

The runbook is also still out of date in the three places `verification.md` lists, and says nothing about holidays. Changing it needs Nick's approval.

## New candidates
For stage 2 to score. Neither has been promised to anyone.

1. **Show the export file's date with the digest.** Asked for by A. The file's date can change when a file is copied or saved again, so it's a hint, not proof of when the export was made. First see whether the two new checks are enough.
2. **A Monday digest for the benefits desk.** Asked for by the benefits lead, who already confirmed sending a Monday count email. We don't know if "a copy" means the script or the email. If it's the script, we'd need their statuses, counting rules, field names and data sensitivity. The security agreement and the rules in version 1.0 were made for the Leave Desk only.
