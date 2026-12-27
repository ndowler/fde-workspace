# Leave Desk Monday digest

Counts the open leave cases in one export and prints the Monday digest for you to paste into the usual email. It runs on your laptop, saves nothing and sends nothing. It never shows names, employee IDs or leave type.

## Every Monday
1. Export all open cases from the case system as JSON.
2. Open a terminal in this folder and run the line below, with your file in place of `<export file>`. Put quotes around the file name if it has spaces.
   ```
   python digest.py <export file>
   ```
3. Read the digest. Check that the date on the first line is right and that the number of cases looks right.
4. Paste it into the email and send it by 10am. There is nothing to reformat or remove.
5. Delete the export. Never keep a copy in this folder.

## Redo a past Monday
```
python digest.py <export file> --date 2027-01-04
```
Use the export from that same Monday. The date changes how days are counted, not which cases are in the file, and the script can't tell if you give it the wrong file. If that export is already deleted, the digest can't be redone.

Check the date on the first line. A mistyped date that is still a real date gives wrong late counts with no warning.

## How cases are counted
Days are calendar days, up to the date on the first line.

- Every case counts once, as `open`, `on hold` or `pending review`.
- **Late:** `open` or `pending review`, with a due date before the digest date. Due today is not late. Groups are 1-7 days, 8-14, and more than 14.
- **On hold is never late**, even past its due date.
- **On hold more than 14 days** gets its own line, counted from the hold date. 14 days is not shown, 15 is.
- **On hold with no hold date:** counted as on hold, and listed so someone can fix it.
- **No due date, any status:** counted under its status, never late, and listed so someone can fix it. Never guess the date.
- A hold date on a case that isn't on hold is ignored.

## When it stops
If something can't be counted safely, you get one message and no digest. It shows one problem at a time, so another may follow.

| The message says | What to do |
|---|---|
| A case number and a field | Fix that case in the case system, export again and rerun |
| A case position with no usable case number | Find that case by counting down the export, fix it in the case system, export again and rerun |
| Can't open the file, not readable JSON, not a plain list, or no cases | Check the file name, then export again as JSON |
| No case has a field, or a status that is real but new | Don't edit the export. Tell the team lead: the script needs a change |

**Not fixed in time for 10am?** Tell the team lead and count by hand. Remove the name, employee ID and leave type columns first, then apply the rules above and write the same five lines.

## Before first use
- Ask coordinator A for the export's field names, its date format, and whether the cases are one plain list. The script assumes `case_number`, `status`, `hold_date`, `due_date` and dates like 2027-01-11. If the names or date format differ, change them at the top of `digest.py`. If the layout differs, the code must change.
- Run `python --version` on both laptops. It must be 3.8 or newer.
- On one Monday, coordinator A makes the digest by hand and with the script, and explains every difference before the script's version is used. Coordinator B runs it once too.

## Changing it
The team lead owns the script and approves any rule change; coordinator B is the backup. Change the rule, its test, this page and the version number together. Run `python -m unittest test_digest`, and copy the folder to both laptops only if it passes. Keep the previous folder, so you can go back to it.
