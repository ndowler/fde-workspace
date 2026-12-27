---
title: Count a restricted export without showing private data (from a fictional example)
summary: Starter script and tests for when a team counts records by hand from an export that also holds names or other private fields
kind: code
from: example-leave-desk-digest
proven_by: 1
---
# Count a restricted export without showing private data (from a fictional example)

The one engagement behind `proven_by: 1` is made up, so no real team has used this yet. The code is real and its tests pass on made-up data.

## Use it when
- A team exports records by hand and sends counts from them, and the export holds names, IDs or other private fields it can't leave out.
- The script can run on the laptop of someone who already has the data.
- A wrong count is worse than no count.

## How
Copy the two files in [`read-restricted-export/`](read-restricted-export/). They use only the Python standard library.

1. In `count_export.py`, change everything marked `REPLACE`: field names, date format, statuses and counting rules. Get the field names by having someone with access read them out, never by being sent a file.
2. In `test_count_export.py`, change the private field names and the expected output to match. Keep the values made up.
3. Run `python -m unittest test_count_export` in that folder.

**What to keep when you change it**
- **Name the fields to keep, not the ones to remove.** A new private column is then ignored by itself.
- **Stop with no output when something can't be counted.** The message names the record and the field, never the bad value, because someone may have typed a name there.
- **Test for leaks.** Each made-up record carries private values, and `assertPrivate` checks that none reach the output or an error message.
- **End the output with the script's name and version.** The sent email then shows whether the script was used, and which version, without a log.

## Watch out for
- **Each new team needs its own security review and its own counting rules.** Don't pass one team's finished script to another.
- **It can't tell an old export from a new one.** In the example, last week's file was run by mistake because it hadn't been deleted. Delete each export after sending, and check the file's date before each run. A date the script prints itself proves nothing about the file.
- **A mistyped year is accepted.** A due date in the year 0227 is still a date, so there is no warning.
- **Record IDs are printed as they are.** A name typed in that field would show.
- **It shows one problem at a time.** Several bad records mean several reruns.
- To check it against the hand count before anyone relies on it, use [the side-by-side check](side-by-side-check.md).
