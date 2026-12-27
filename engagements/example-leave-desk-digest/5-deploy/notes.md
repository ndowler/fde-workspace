FICTIONAL. Notes for the release.

- 2027-01-15: coordinator A read out the field names in the JSON export. they match what digest.py expects, the cases are a plain list, dates look like 2027-01-11
- laptops: A has Python 3.11, B has 3.10
- first rollout: A runs it next to the hand count for two Mondays (2027-01-18 and 2027-01-25), then switches. B from February
- release means the lead copies the folder to the team drive, A and B copy it to their laptops
- lead owns it, B is backup

After approval:

- 2027-01-18: live. lead copied the folder to the team drive, A copied it to the laptop, ran the 25 tests there, all passed. B did the same on 2027-01-19 (Python 3.10), all passed
- 2027-01-18 side by side: script 61 cases, hand count the same on every line. output pasted into the email with nothing to change
- A ran it on a file with a broken date on purpose. stopped, named the case, no digest
- 2027-01-25 side by side: one difference. hand count had missed a case, script was right. A and lead checked it
- fallback tried once by B on 2027-01-19: counted by hand from the export with the README steps, worked, but B had to ask A how to open the JSON in a sheet. A added a line to the README on the team drive
- lead will ask Nick when the code itself needs a change. agreed with Nick. if A and B are both out the lead makes it by hand
- hand count start times agreed: 7am A, 6am B
