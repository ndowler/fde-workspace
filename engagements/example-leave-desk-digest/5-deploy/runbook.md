---
owner: Leave Desk team lead
backup: Coordinator B
---
# Runbook: Leave Desk Monday digest

Fictional example. For someone who has never seen this tool.

A small Python script, `digest.py`, reads one export of open leave cases and prints five lines of counts. A coordinator pastes them into an email to the team lead and three HR directors, due by 10am every Monday. It runs on the coordinator's laptop. There is no server, login, schedule or log. It saves nothing and sends nothing.

**The export holds names, employee IDs and leave types.** Never copy it to the team drive, into the script's folder, or into a message or ticket. When asking for help, send only the script's message.

**In a hurry?** If a digest looks wrong, don't send it. No digest is better than a wrong one. Go to "Contain".

## Run it
Do this first thing on Monday. The hand count takes about 3 hours, so a problem found at 9am can't be fixed by counting.

1. Export all open cases from the case system as JSON, today. You need your own case system login.
2. Open a terminal in the `leave-desk-digest` folder on your laptop and run this, with quotes around the file name if it has spaces:
   ```
   python digest.py <export file>
   ```
3. Read the digest and do the checks in "Detect".
4. Paste it into the email and send it by 10am.
5. Delete the export.

No folder on your laptop? Copy it from the team drive, then run `python --version` (3.8 or newer) and `python -m unittest test_digest` inside it. The tests must end with `OK`.

The README in the folder has the counting rules, and how to redo a past Monday with `--date`.

## Detect
Nothing sends an alert. The person reading the digest is the check.

**Before sending**
- The first line shows today's date.
- The number of cases looks right. It was 58 to 63 over the last five exports measured. If it is far off, or you aren't sure the file is today's, export again.
- "More than 14" days late hasn't jumped. A mistyped year in a due date lands there with no warning.
- The last line shows the version you expect, `Counted by digest.py 1.0`.

**It has failed when** you see `No digest made.` and a reason, or any text that starts with `Traceback`.

**After sending:** a director or coordinator questions a number. The lead also checks the first 8 digests for wrong counts.

## Diagnose
Read the message first. It shows one problem at a time, so another may follow.

| You see | Likely cause | Go to |
|---|---|---|
| `Case ...: the due_date` or `the hold_date is filled in but can't be read as a date` | A typo in that case. A bad hold date stops the script even if the case isn't on hold. If it happens for case after case, the export's date format changed | Contain. Format change: Fix |
| `the hold_date is after the digest date` | A typo in that case, or a wrong `--date` | Contain |
| `this case_number is in the export more than once` | A duplicate in the case system or the export | Contain |
| `The case at position ... has no usable case_number` | A blank case number. Count down the export to that position | Contain |
| `the status isn't one of: open, on hold, pending review` | A typo, or the case system has a new status | Typo: Contain. New status: Fix |
| `No case in the export has a ... field` | The case system renamed or dropped a column | Fix |
| `isn't a plain list of cases` | The wrong file, or the export layout changed | Export again. Same result: Fix |
| `Can't open the export file`, `isn't readable JSON`, `has no cases in it` | Wrong file name or folder, wrong export format, or an empty export | Export again as JSON |
| `use a real date written like 2027-01-04` | A mistyped `--date` | Run it again |
| `python` isn't recognized, or can't open `digest.py` | Python is missing, or the terminal is in the wrong folder | Check the folder, then `python --version` |
| `Traceback` | A bug, or a damaged copy | Copy the folder again from the team drive. Same result: Fix |

**A number looks wrong but there is no message**
1. Was the export made today, with all open cases?
2. Check the case against the rules in the README. The usual surprises: due today is not late, on hold is never late, days are calendar days, and exactly 14 days on hold is not shown.
3. Run `python -m unittest test_digest` in the folder. If it fails, the copy is damaged or was edited. Copy it again.
4. If the tests pass and the rules don't explain the number, treat it as a bug: Contain, then Fix.

## Contain
**Not sent yet**
1. Don't send the digest.
2. If the message names a case, fix it in the case system, export again and rerun. Never edit the export and never guess a date.
3. **If it still isn't working at 7am, tell the lead and start counting by hand.** If B is counting, start at 6am. These times come from how long a hand count has taken: about 3 hours for A, "closer to 4" for B. If it is already later than that, the lead decides whether the directors get a late digest or none, and tells them before 10am.

**Counting by hand**
1. Open the export in a sheet. Remove the name, employee ID and leave type columns before anything else.
2. Apply the rules in the README and write the same five lines. Leave out the `Counted by digest.py` line, so everyone can tell it was a hand count.
3. Trust the hold date column. There is no need to open on-hold cases one by one. That took about 40 minutes of the old 3 hours.
4. Delete the sheet and the export after sending.

**Already sent and wrong**
1. Tell the lead. The lead decides on a correction and sends it.
2. If that Monday's export still exists, keep it on the laptop only until the cause is found, then delete it. If it is gone, that digest can't be rerun. Look at the cases in the case system instead.
3. Count by hand until the cause is known.

**Personal data got out,** for example a name in a case number field that was then emailed, or an export on the team drive: tell the lead and the security contact straight away. Remove the file from the team drive.

## Fix
**A bad case** is fixed in the case system by a coordinator. The script doesn't change.

**The script needs a change** when a field, status, date format or rule changed, or there is a bug. The lead approves it first. **Nobody has been named who can edit the code,** so agree on that person before it is needed. Until the fix is released, count by hand.

1. Copy the current folder on the team drive and give the copy the new version number, for example `leave-desk-digest-1.1`. Never edit the old one.
2. Make the change:
   - *Renamed field or new date format:* change the constant at the top of `digest.py`. The tests follow it.
   - *New status:* the lead decides first whether it can be late. A status added to `STATUSES` counts as late when past due, like `open`. Add it to the README too, and to the expected text in `test_digest.py`, or the tests fail.
   - *Rule change or bug:* add a test that fails first, then change the code and the README.
3. Raise `VERSION` in `digest.py`, and the version in the expected text in `test_digest.py`.
4. Run `python -m unittest test_digest`. Go on only if it ends with `OK`. Use made-up data only.
5. The lead puts the new folder on the team drive and leaves the old one there.
6. A and B copy it to their laptops, keep their old folder, and run the tests again.
7. On the next Monday, compare it with a hand count before using its numbers, if a rule changed.

**First release (1.0):** the lead copies the approved folder to the team drive as `leave-desk-digest-1.0`, then step 6.

**Never** make the script save, send or schedule anything without a new security review (D-003).

## Roll back
**From 1.0:** there is no earlier version. Stop using the script and count by hand, as in "Contain". Nothing needs undoing, because the script stores nothing.

**From any later version:**
1. The lead tells A and B to stop using the new version.
2. On each laptop, open a terminal in the previous version's folder. If it is gone, copy it from the team drive.
3. Run `python -m unittest test_digest`. It must end with `OK`.
4. Run the digest from that folder on today's export. Check that the last line shows the old version number.
5. If the old version stops because the case system changed, count by hand.
6. The lead marks the bad folder on the team drive, for example `leave-desk-digest-1.1-DO-NOT-USE`.

Not tested. Going back a version can only be tested once a second version exists. The hand count fallback should be tried by B before B covers a Monday.

## Escalate
Contact details aren't kept here. These are roles.

| When | Who |
|---|---|
| Not working at 7am, a wrong digest was sent, or a rule is unclear | Team lead |
| The lead is out | Coordinator B, as backup owner |
| A question about how cases are counted | Coordinator A |
| Can't log in or export, or the export changed | IT, for the case system |
| Personal data got out, or someone wants the script to save or send something | Team lead and the security contact |

**Gaps to close**
- **A and B both out:** nobody else is set up to run it. Another coordinator can copy the folder from the team drive and follow "Run it", but no one has tried. Otherwise the lead tells the directors there is no digest.
- **The lead and A both out:** B makes the digest and decides alone. The lead should say in advance whether B may send a late digest or none.
- **Code changes:** no named person, as above.
