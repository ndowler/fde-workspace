"""Print counts from a JSON export that holds restricted data, without ever showing that data.

Starting point, not a finished tool: replace everything marked REPLACE with the new team's own.
Reads one file, prints text, writes nothing, sends nothing. Needs Python 3.8 or newer.
"""
import argparse
import json
import sys
from datetime import datetime

NAME = "count_export.py"  # REPLACE if you rename the script
VERSION = "1.0"

# REPLACE: field names and date format in the export. Have someone with access read them out, never send a file.
RECORD_ID = "record_id"
STATUS = "status"
DUE_DATE = "due_date"
DATE_FORMAT = "%Y-%m-%d"

# Name what to keep, not what to remove: a new sensitive column is then ignored by itself.
FIELDS = (RECORD_ID, STATUS, DUE_DATE)
STATUSES = ("open", "waiting")  # REPLACE. Lower case. The export's own capitals don't matter.


def stop(problem):
    """Exit 1 with a message and no counts. Never put a value from the file in it, except a record ID."""
    sys.exit(f"No counts made. {problem}")


def read_records(path):
    """Keep only FIELDS. Everything else in the export is dropped here."""
    try:
        with open(path, encoding="utf-8-sig") as f:  # utf-8-sig: some Windows exports start with a byte order mark
            rows = json.load(f)
    except OSError:
        stop("Can't open the export file. Check its name and folder.")
    except (ValueError, RecursionError):
        stop("The export file isn't readable JSON. Export it again as JSON.")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        stop("The export file isn't a plain list of records.")
    if not rows:
        stop("The export file has no records in it.")
    for field in FIELDS:
        if not any(field in row for row in rows):
            stop(f"No record in the export has a {field} field. It may have been renamed.")
    return [{field: row.get(field) for field in FIELDS} for row in rows]


def text(value):
    return "" if value is None else str(value).strip()


def read_date(record, field):
    value = text(record[field])
    try:
        return datetime.strptime(value, DATE_FORMAT).date() if value else None
    except ValueError:
        stop(f"Record {text(record[RECORD_ID])}: the {field} is filled in but can't be read as a date.")


def make_counts(records):
    seen, statuses, no_due = set(), [], []
    for position, record in enumerate(records, 1):
        number, status = text(record[RECORD_ID]), text(record[STATUS]).lower()
        if not number or not isinstance(record[RECORD_ID], (str, int)):
            stop(f"The record at position {position} in the file has no usable {RECORD_ID}.")
        if number in seen:
            stop(f"Record {number}: this {RECORD_ID} is in the export more than once.")
        seen.add(number)
        if status not in STATUSES:
            stop(f"Record {number}: the {STATUS} isn't one of: {', '.join(STATUSES)}.")
        # REPLACE from here: the team's own counting rules.
        statuses.append(status)
        if read_date(record, DUE_DATE) is None:
            no_due.append(number)
    return "\n".join([
        f"- Records in the export: {len(records)} ({', '.join(f'{statuses.count(s)} {s}' for s in STATUSES)})",
        f"- Missing a due date: {len(no_due)}" + (f" ({', '.join(no_due)})" if no_due else ""),
        "",
        f"Counted by {NAME} {VERSION}",  # shows in the sent email whether the script was used, without a log
    ])


def main():
    parser = argparse.ArgumentParser(description="Print counts from a JSON export.")
    parser.add_argument("export", help="the JSON file")
    args = parser.parse_args()
    sys.stdout.reconfigure(errors="backslashreplace")  # an odd character must not cause a traceback
    print(make_counts(read_records(args.export)))


if __name__ == "__main__":
    main()
