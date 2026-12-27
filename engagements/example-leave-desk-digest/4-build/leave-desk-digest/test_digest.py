"""Tests for digest.py. Every case here is made up. Never put a real export in this folder."""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

from digest import CASE_NUMBER, DATE_FORMAT, DUE_DATE, HOLD_DATE, STATUS, STATUSES

HERE = Path(__file__).resolve().parent
MONDAY = ("--date", "2027-01-11")
PRIVATE = ("Quillon Madeup", "EMP-90210", "parental leave")


def case(number, status, hold=None, due=None):
    """One made-up case, using the field names and date format digest.py expects."""
    def shown(day):
        return date.fromisoformat(day).strftime(DATE_FORMAT) if day else ""
    return {CASE_NUMBER: number, STATUS: status, HOLD_DATE: shown(hold), DUE_DATE: shown(due),
            "employee_name": PRIVATE[0], "employee_id": PRIVATE[1], "leave_type": PRIVATE[2]}


T = [
    case("T1", "open", due="2027-01-11"),
    case("T2", "open", due="2027-01-10"),
    case("T3", "open", due="2027-01-04"),
    case("T4", "open", due="2027-01-03"),
    case("T5", "open", due="2026-12-28"),
    case("T6", "open", due="2026-12-27"),
    case("T7", "pending review", due="2027-01-10"),
    case("T8", "on hold", hold="2027-01-04", due="2026-12-27"),
    case("T9", "on hold", hold="2026-12-28", due="2027-02-01"),
    case("T10", "on hold", hold="2026-12-27", due="2027-02-01"),
    case("T11", "on hold", due="2027-02-01"),
    case("T12", "on hold", hold="2027-01-04"),
    case("T13", "open"),
    case("T14", "pending review", hold="2026-12-01", due="2027-02-01"),
]

# Copied from SPEC section 4.
EXPECTED = """\
Leave Desk digest, as of Monday 2027-01-11

- Cases in the export: 14 (7 open, 5 on hold, 2 pending review)
- Late: 6 (3 are 1-7 days late, 2 are 8-14, 1 is more than 14)
- On hold more than 14 days: 1 (T10)
- Missing a due date: 2 (T12, T13)
- On hold with no hold date: 1 (T11)

Counted by digest.py 1.0
"""


class DigestTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.export = self.folder / "export.json"

    def run_digest(self, cases, *args):
        """Run the script as a coordinator would, from the folder that holds the export."""
        self.export.write_text(json.dumps(cases), encoding="utf-8")
        return self.run_file(*args)

    def run_file(self, *args):
        return subprocess.run([sys.executable, str(HERE / "digest.py"), self.export.name, *args],
                              cwd=self.folder, capture_output=True, text=True)

    def assertPrivate(self, result):
        for value in PRIVATE:
            self.assertNotIn(value, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)


class Counting(DigestTest):
    def test_t1_to_t14_match_the_spec(self):
        result = self.run_digest(T, *MONDAY)
        self.assertEqual((result.stdout, result.stderr, result.returncode), (EXPECTED, "", 0))

    def test_zero_lines_have_no_brackets(self):
        result = self.run_digest([T[0]], *MONDAY)
        for line in ("- Late: 0\n", "- On hold more than 14 days: 0\n", "- Missing a due date: 0\n",
                     "- On hold with no hold date: 0\n"):
            self.assertIn(line, result.stdout)

    def test_status_ignores_case_and_outer_spaces(self):
        changed = [dict(c, **{STATUS: f" {c[STATUS].upper()} "}) for c in T]
        self.assertEqual(self.run_digest(changed, *MONDAY).stdout, EXPECTED)

    def test_blank_null_and_absent_dates_are_missing(self):
        absent = case("A3", "on hold")
        del absent[HOLD_DATE], absent[DUE_DATE]
        cases = [dict(case("A1", "on hold"), **{HOLD_DATE: None, DUE_DATE: None}),
                 dict(case("A2", "on hold"), **{HOLD_DATE: " ", DUE_DATE: " "}), absent]
        result = self.run_digest(cases, *MONDAY)
        self.assertIn("- Missing a due date: 3 (A1, A2, A3)\n- On hold with no hold date: 3 (A1, A2, A3)\n",
                      result.stdout)

    def test_byte_order_mark_is_read(self):
        self.export.write_text(json.dumps(T), encoding="utf-8-sig")
        self.assertEqual(self.run_file(*MONDAY).stdout, EXPECTED)

    def test_d1_past_date(self):
        result = self.run_digest([T[1]], "--date", "2027-01-10")
        self.assertTrue(result.stdout.startswith("Leave Desk digest, as of Sunday 2027-01-10\n"))
        self.assertIn("- Late: 0\n", result.stdout)

    def test_d2_no_date_means_today(self):
        before = date.today()
        first_line = self.run_digest([T[0]]).stdout.splitlines()[0]
        self.assertIn(first_line, {f"Leave Desk digest, as of {d:%A %Y-%m-%d}" for d in (before, date.today())})


class Privacy(DigestTest):
    def test_p1_no_private_field_is_printed(self):
        result = self.run_digest(T, *MONDAY)
        self.assertEqual(result.returncode, 0)
        self.assertPrivate(result)

    def test_p3_no_file_is_written(self):
        self.export.write_text(json.dumps(T), encoding="utf-8")
        before = {p.name: p.read_bytes() for p in self.folder.iterdir()}
        self.assertEqual(self.run_file(*MONDAY).returncode, 0)
        self.assertEqual({p.name: p.read_bytes() for p in self.folder.iterdir()}, before)


class Stopping(DigestTest):
    def assertStops(self, result, *mentions):
        self.assertEqual((result.returncode, result.stdout), (1, ""))
        for mention in mentions:
            self.assertIn(mention, result.stderr)
        self.assertPrivate(result)

    def stops(self, cases, *mentions):
        self.assertStops(self.run_digest(cases, *MONDAY), *mentions)

    def test_s1_unknown_status(self):
        self.stops([T[0], case("X1", "escalated")], "X1", STATUS)

    def test_s2_unreadable_due_date(self):
        self.stops([T[0], dict(case("X2", "open"), **{DUE_DATE: "13/45/2027"})], "X2", DUE_DATE)

    def test_s3_unreadable_hold_date(self):
        self.stops([T[0], dict(case("X3", "on hold"), **{HOLD_DATE: "soon"})], "X3", HOLD_DATE)

    def test_s4_hold_date_after_digest_date(self):
        self.stops([T[0], case("X4", "on hold", hold="2027-01-12")], "X4", HOLD_DATE)

    def test_s4_only_applies_to_cases_on_hold(self):
        self.assertEqual(self.run_digest([case("X4", "open", hold="2027-01-12")], *MONDAY).returncode, 0)

    def test_s5_repeated_case_number(self):
        self.stops([T[0], case("X5", "open"), case("X5", "on hold")], "X5", CASE_NUMBER)

    def test_s6_no_case_number(self):
        for number in ("", " ", None, {"employee_name": PRIVATE[0]}):
            with self.subTest(number=number):
                self.stops([T[0], case(number, "open")], "position 2", CASE_NUMBER)

    def test_s7_field_absent_from_every_case(self):
        for field in (CASE_NUMBER, STATUS, HOLD_DATE, DUE_DATE):
            with self.subTest(field=field):
                self.stops([{k: v for k, v in c.items() if k != field} for c in T], field)

    def test_s8_no_cases(self):
        self.stops([], "no cases")

    def test_s9_not_json(self):
        for content in (f"{PRIVATE[0]},open".encode(), b"\xff\xfe\x00", b"", b"[" * 100000):
            with self.subTest(content=content[:10]):
                self.export.write_bytes(content)
                self.assertStops(self.run_file(*MONDAY), "JSON")

    def test_s9_not_a_list_of_cases(self):
        for content in ({"cases": T}, [T[0], PRIVATE[0]], PRIVATE[0], None):
            with self.subTest(content=type(content)):
                self.stops(content, "list of cases")

    def test_s10_no_file(self):
        self.assertStops(self.run_file(*MONDAY), "open the export file")

    def test_p2_bad_value_is_never_shown(self):
        for field in (STATUS, DUE_DATE, HOLD_DATE):
            with self.subTest(field=field):
                self.stops([dict(case("X6", "on hold"), **{field: PRIVATE[0]})], "X6", field)

    def test_unprintable_case_number_gives_no_traceback(self):
        result = self.run_digest([case("T\ud800", "open")], *MONDAY)
        self.assertEqual(result.returncode, 0)
        self.assertPrivate(result)

    def test_unreadable_date_option_prints_no_digest(self):
        result = self.run_digest(T, "--date", "2027-13-01")
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertPrivate(result)


class Readme(unittest.TestCase):
    def test_readme_has_both_commands_and_all_statuses(self):
        readme = (HERE / "README.md").read_text(encoding="utf-8")
        for needed in ("python digest.py <export file>\n", "python digest.py <export file> --date 2027-01-04\n",
                       *(f"`{status}`" for status in STATUSES)):
            self.assertIn(needed, readme)


if __name__ == "__main__":
    unittest.main()
