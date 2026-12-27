# B's first digest, with A alongside

Fictional example. Thursday 2027-02-04, afternoon. For coordinator B, who types. Coordinator A watches and only helps when B is stuck.

This is practice. **Nothing gets emailed today.** The export holds names, employee IDs and leave types, so it stays on your laptop and you delete it at the end.

**Before you start:** copy the README from the team drive again. A added a line to it about opening the export in a sheet.

## 1. Make the digest
1. Export all open cases from the case system as JSON.
2. Open a terminal in the `leave-desk-digest` folder and run `python digest.py <export file>`. Put quotes around the file name if it has spaces.
3. Read it as if it were going to the directors:
   - The first line shows today's date.
   - The number of cases looks right. Recent exports had 58 to 63.
   - "More than 14" days late isn't oddly high. A mistyped year lands there with no warning.
   - The last line says `Counted by digest.py 1.0`.
4. Pick one on-hold case that is past its due date, if there is one. Tell A why it isn't counted as late.

If the script stops on a real case, good: that is step 2 for free. Fix the case, export again and rerun.

## 2. See it stop
Run it again with a date that doesn't exist: `python digest.py <export file> --date 2027-02-30`. You should get a message about the date and no digest.

On a real Monday, a stop usually names a case and a field. Fix that case in the case system, export again and rerun. Never edit the export and never guess a date.

## 3. Try the fallback without help
Open the export in a sheet using only the README. Remove the name, employee ID and leave type columns before anything else. You don't need to count.

If you get stuck, tell A which words were missing. A fixes the README on the team drive and tells the lead, who sends the new wording to Nick.

## 4. Clean up
Delete the sheet and the export.

## Done when
- [ ] B made a digest without A typing anything
- [ ] B saw the script stop, and can say what to do next
- [ ] B opened the export in a sheet from the README alone
- [ ] The sheet and the export are deleted
- [ ] A told the lead that B is ready to cover, or what is still missing

## When you cover a Monday
Start first thing. Send by 10am, then delete the export.

| If | Then |
|---|---|
| You have a question | Ask A |
| It still isn't working at 6am, or you haven't been able to start by then | Tell the lead and start counting by hand. It has taken you "closer to 4" hours |
| It is already too late to count by 10am | The lead decides whether the directors get a late digest or none |
| The script itself needs a change | Tell the lead, who asks Nick |
| You and A are both out | The lead makes it by hand |
