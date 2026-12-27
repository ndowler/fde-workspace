"""Tests for count_export.py. Every record here is made up. Never put a real export in this folder."""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

from count_export import DATE_FORMAT, DUE_DATE, FIELDS, NAME, RECORD_ID, STATUS, STATUSES, VERSION

HERE = Path(__file__).resolve().parent
PRIVATE = ("Quillon Madeup", "EMP-90210", "made-up private reason")


def record(number, status=STATUSES[0], due="2027-01-11"):
    """One made-up record. REPLACE the last three field names with the export's own private ones."""
    return {RECORD_ID: number, STATUS: status,
            DUE_DATE: date.fromisoformat(due).strftime(DATE_FORMAT) if due else "",
            "employee_name": PRIVATE[0], "employee_id": PRIVATE[1], "reason": PRIVATE[2]}


GOOD = [record("R1"), record("R2", STATUSES[1]), record("R3", due=None)]
# REPLACE with the exact output the team approved.
EXPECTED = f"""\
- Records in the export: 3 (2 {STATUSES[0]}, 1 {STATUSES[1]})
- Missing a due date: 1 (R3)

Counted by {NAME} {VERSION}
"""


class ExportTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.export = self.folder / "export.json"

    def run_counts(self, records):
        self.export.write_text(json.dumps(records), encoding="utf-8")
        return self.run_file()

    def run_file(self):
        """Run the script as the team would, from the folder that holds the export."""
        return subprocess.run([sys.executable, str(HERE / NAME), self.export.name],
                              cwd=self.folder, capture_output=True, text=True)

    def assertPrivate(self, result):
        for value in PRIVATE:
            self.assertNotIn(value, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def assertStops(self, result, *mentions):
        self.assertEqual((result.returncode, result.stdout), (1, ""))
        for mention in mentions:
            self.assertIn(mention, result.stderr)
        self.assertPrivate(result)


class Privacy(ExportTest):
    def test_p1_counts_are_right_and_no_private_field_is_printed(self):
        result = self.run_counts(GOOD)
        self.assertEqual((result.stdout, result.stderr, result.returncode), (EXPECTED, "", 0))
        self.assertPrivate(result)

    def test_p2_bad_value_is_never_shown(self):
        for field in (STATUS, DUE_DATE):
            with self.subTest(field=field):
                self.assertStops(self.run_counts([dict(record("X1"), **{field: PRIVATE[0]})]), "X1", field)

    def test_p3_no_file_is_written(self):
        self.export.write_text(json.dumps(GOOD), encoding="utf-8")
        before = {p.name: p.read_bytes() for p in self.folder.iterdir()}
        self.assertEqual(self.run_file().returncode, 0)
        self.assertEqual({p.name: p.read_bytes() for p in self.folder.iterdir()}, before)


class Reading(ExportTest):
    def test_byte_order_mark_is_read(self):
        self.export.write_text(json.dumps(GOOD), encoding="utf-8-sig")
        self.assertEqual(self.run_file().stdout, EXPECTED)

    def test_unprintable_record_id_gives_no_traceback(self):
        result = self.run_counts([record("R\ud800", due=None)])
        self.assertEqual(result.returncode, 0)
        self.assertPrivate(result)


class Stopping(ExportTest):
    def test_unknown_status(self):
        self.assertStops(self.run_counts([GOOD[0], record("X1", "not a status")]), "X1", STATUS)

    def test_unreadable_date(self):
        self.assertStops(self.run_counts([GOOD[0], dict(record("X2"), **{DUE_DATE: "13/45/2027"})]), "X2", DUE_DATE)

    def test_repeated_record_id(self):
        self.assertStops(self.run_counts([record("X3"), record("X3")]), "X3", RECORD_ID)

    def test_no_record_id(self):
        for number in ("", " ", None, {"employee_name": PRIVATE[0]}):
            with self.subTest(number=number):
                self.assertStops(self.run_counts([GOOD[0], record(number)]), "position 2", RECORD_ID)

    def test_field_absent_from_every_record(self):
        for field in FIELDS:
            with self.subTest(field=field):
                self.assertStops(self.run_counts([{k: v for k, v in r.items() if k != field} for r in GOOD]), field)

    def test_no_records(self):
        self.assertStops(self.run_counts([]), "no records")

    def test_not_json(self):
        for content in (f"{PRIVATE[0]},open".encode(), b"\xff\xfe\x00", b"", b"[" * 100000):
            with self.subTest(content=content[:10]):
                self.export.write_bytes(content)
                self.assertStops(self.run_file(), "JSON")

    def test_not_a_list_of_records(self):
        for content in ({"records": GOOD}, [GOOD[0], PRIVATE[0]], PRIVATE[0], None):
            with self.subTest(content=type(content)):
                self.assertStops(self.run_counts(content), "list of records")

    def test_no_file(self):
        self.assertStops(self.run_file(), "open the export file")


if __name__ == "__main__":
    unittest.main()
