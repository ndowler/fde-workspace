"""Print the Leave Desk Monday digest from a JSON export of open cases.

Reads one file, prints text, writes nothing, sends nothing. Needs Python 3.8 or newer.
"""
import argparse
import json
import sys
from datetime import date, datetime

VERSION = "1.0"

# Field names and date format in the export. Assumed: check with coordinator A before first use.
CASE_NUMBER = "case_number"
STATUS = "status"
HOLD_DATE = "hold_date"
DUE_DATE = "due_date"
DATE_FORMAT = "%Y-%m-%d"

# Write statuses in lower case. The export's own capitals don't matter.
OPEN = "open"
ON_HOLD = "on hold"
PENDING_REVIEW = "pending review"
LONG_HOLD_DAYS = 14

FIELDS = (CASE_NUMBER, STATUS, HOLD_DATE, DUE_DATE)
STATUSES = (OPEN, ON_HOLD, PENDING_REVIEW)


def stop(problem):
    """Exit 1 with a message and no digest. Never put a value from the file in it, except a case number."""
    sys.exit(f"No digest made. {problem}")


def read_cases(path):
    """Keep only the four fields the digest needs. Names, IDs and leave type are dropped here."""
    try:
        with open(path, encoding="utf-8-sig") as f:  # utf-8-sig: some Windows exports start with a byte order mark
            rows = json.load(f)
    except OSError:
        stop("Can't open the export file. Check its name and folder.")
    except (ValueError, RecursionError):
        stop("The export file isn't readable JSON. Export it again as JSON.")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        stop("The export file isn't a plain list of cases.")
    if not rows:
        stop("The export file has no cases in it.")
    for field in FIELDS:
        if not any(field in row for row in rows):
            stop(f"No case in the export has a {field} field. It may have been renamed.")
    return [{field: row.get(field) for field in FIELDS} for row in rows]


def text(value):
    return "" if value is None else str(value).strip()


def read_date(case, field):
    value = text(case[field])
    try:
        return datetime.strptime(value, DATE_FORMAT).date() if value else None
    except ValueError:
        stop(f"Case {text(case[CASE_NUMBER])}: the {field} is filled in but can't be read as a date.")


def make_digest(cases, today):
    seen, statuses, days_late, long_holds, no_due, no_hold = set(), [], [], [], [], []
    for position, case in enumerate(cases, 1):
        number, status = text(case[CASE_NUMBER]), text(case[STATUS]).lower()
        if not number or not isinstance(case[CASE_NUMBER], (str, int)):
            stop(f"The case at position {position} in the file has no usable {CASE_NUMBER}.")
        if number in seen:
            stop(f"Case {number}: this {CASE_NUMBER} is in the export more than once.")
        seen.add(number)
        if status not in STATUSES:
            stop(f"Case {number}: the {STATUS} isn't one of: {', '.join(STATUSES)}.")
        hold, due = read_date(case, HOLD_DATE), read_date(case, DUE_DATE)
        statuses.append(status)
        if due is None:
            no_due.append(number)
        elif status != ON_HOLD and due < today:
            days_late.append((today - due).days)
        if status == ON_HOLD:
            if hold is None:
                no_hold.append(number)
            elif hold > today:
                stop(f"Case {number}: the {HOLD_DATE} is after the digest date, {today}.")
            elif (today - hold).days > LONG_HOLD_DAYS:
                long_holds.append(number)

    def line(label, count, detail):
        return f"- {label}: {count}" + (f" ({detail})" if count else "")

    def are(count):
        return f"{count} {'is' if count == 1 else 'are'}"

    week = sum(d <= 7 for d in days_late)
    over = sum(d > 14 for d in days_late)
    late = f"{are(week)} 1-7 days late, {are(len(days_late) - week - over)} 8-14, {are(over)} more than 14"
    return "\n".join([
        f"Leave Desk digest, as of {today:%A %Y-%m-%d}",
        "",
        line("Cases in the export", len(cases), ", ".join(f"{statuses.count(s)} {s}" for s in STATUSES)),
        line("Late", len(days_late), late),
        line(f"On hold more than {LONG_HOLD_DAYS} days", len(long_holds), ", ".join(long_holds)),
        line("Missing a due date", len(no_due), ", ".join(no_due)),
        line("On hold with no hold date", len(no_hold), ", ".join(no_hold)),
        "",
        f"Counted by digest.py {VERSION}",
    ])


def day(value):
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError("use a real date written like 2027-01-04")


def main():
    parser = argparse.ArgumentParser(description="Print the Leave Desk Monday digest from a JSON export of open cases.")
    parser.add_argument("export", help="the JSON file exported from the case system")
    parser.add_argument("--date", type=day, default=date.today(), metavar="YYYY-MM-DD",
                        help="redo a past Monday. The file must be the export from that Monday: the date changes how "
                             "days are counted, not which cases are in the file, and the script can't tell if the "
                             "file is the wrong one. Default: today")
    args = parser.parse_args()
    sys.stdout.reconfigure(errors="backslashreplace")  # an odd character must not cause a traceback
    print(make_digest(read_cases(args.export), args.date))


if __name__ == "__main__":
    main()
