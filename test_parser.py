"""
test_parser.py

Unit tests for log_parser.py

Author: Shawal Shamraiz
THE ARZENS - Beginner Track, Assignment 2, Task 3

How to run:
    python test_parser.py
    (or, if you have pytest installed)
    pytest test_parser.py

Two testing styles are used here on purpose:
  - Scenarios 1, 2, 3, 5 test the parsing functions directly, by importing
    log_parser as a module and calling process_log_file()/write_csv().
    This is faster and lets us check the exact data returned.
  - Scenarios 4 and 6, and the dry-run test, also run the script as a
    real subprocess (like a user would from the terminal), because part
    of what we're checking is the console message and exit code, which
    only exist when the script is actually run as a program.

NOTE: this file expects log_parser.py to sit in the same folder and be
named exactly "log_parser.py". If you rename it for submission (e.g. to
match the ArzensIntern_Shawal_log_parser.py convention), update the
import statement below and the SCRIPT_PATH constant to match.
"""

import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import log_parser  # the module under test

TEST_LOGS_DIR = os.path.join(os.path.dirname(__file__), "test_sample_logs")
SCRIPT_PATH = os.path.join(os.path.dirname(__file__), "log_parser.py")


class LogParserTests(unittest.TestCase):

    def setUp(self):
        # Fresh temp folder per test, so output files from one test never
        # leak into or get confused with another test.
        self.temp_dir = tempfile.mkdtemp(prefix="log_parser_tests_")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    # ---------- Scenario 1: Valid input ----------
    def test_valid_input_parses_correctly(self):
        input_path = os.path.join(TEST_LOGS_DIR, "valid_input.txt")
        records, total, skipped = log_parser.process_log_file(input_path)

        self.assertEqual(total, 3)
        self.assertEqual(skipped, 0)
        self.assertEqual(len(records), 3)

        first = records[0]
        self.assertEqual(first["timestamp"], "2026-07-15T10:23:45Z")
        self.assertEqual(first["source_ip"], "192.168.1.100")
        self.assertEqual(first["event_type"], "LOGIN")
        self.assertEqual(first["status"], "SUCCESS")

    # ---------- Scenario 2: Missing fields ----------
    def test_missing_fields_are_skipped_not_crashed(self):
        input_path = os.path.join(TEST_LOGS_DIR, "missing_fields.txt")

        try:
            records, total, skipped = log_parser.process_log_file(input_path)
        except Exception as err:
            self.fail(f"process_log_file crashed on malformed input: {err}")

        # 4 lines total: 1 valid, 3 with the wrong number of fields
        self.assertEqual(total, 4)
        self.assertEqual(skipped, 3)
        self.assertEqual(len(records), 1)

    # ---------- Scenario 3: Malformed timestamps ----------
    def test_malformed_timestamps_are_skipped(self):
        input_path = os.path.join(TEST_LOGS_DIR, "malformed_timestamps.txt")
        records, total, skipped = log_parser.process_log_file(input_path)

        # 4 lines total: 3 with bad/unparseable timestamps, 1 valid
        self.assertEqual(total, 4)
        self.assertEqual(skipped, 3)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["source_ip"], "192.168.1.100")

    # ---------- Scenario 4: Empty file ----------
    def test_empty_file_produces_zero_and_zero(self):
        input_path = os.path.join(TEST_LOGS_DIR, "empty_file.txt")
        records, total, skipped = log_parser.process_log_file(input_path)

        self.assertEqual(total, 0)
        self.assertEqual(skipped, 0)
        self.assertEqual(records, [])

    def test_empty_file_prints_helpful_message(self):
        input_path = os.path.join(TEST_LOGS_DIR, "empty_file.txt")
        result = subprocess.run(
            [sys.executable, SCRIPT_PATH, input_path],
            capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("empty", result.stdout.lower())

    # ---------- Scenario 5: Duplicate records ----------
    def test_duplicates_are_preserved_not_deduplicated(self):
        input_path = os.path.join(TEST_LOGS_DIR, "duplicate_records.txt")
        records, total, skipped = log_parser.process_log_file(input_path)

        self.assertEqual(total, 3)
        self.assertEqual(skipped, 0)
        self.assertEqual(len(records), 3)  # NOT collapsed down to 2

        output_csv = os.path.join(self.temp_dir, "dup_output.csv")
        log_parser.write_csv(records, output_csv)

        with open(output_csv, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))

        data_rows = rows[1:]  # drop the header row
        self.assertEqual(len(data_rows), 3)
        self.assertEqual(data_rows[0], data_rows[1])  # the duplicate pair

    # ---------- Scenario 6: Unsafe output path ----------
    def test_unsafe_output_path_raises_instead_of_silently_failing(self):
        bad_output_path = "/this/path/does/not/exist/output.csv"
        records = [{
            "timestamp": "2026-07-15T10:23:45Z",
            "source_ip": "192.168.1.100",
            "event_type": "LOGIN",
            "status": "SUCCESS",
        }]

        with self.assertRaises(OSError):
            log_parser.write_csv(records, bad_output_path)

    def test_unsafe_output_path_via_cli_gives_helpful_error(self):
        input_path = os.path.join(TEST_LOGS_DIR, "valid_input.txt")
        bad_output_path = "/this/path/does/not/exist/output.csv"

        result = subprocess.run(
            [sys.executable, SCRIPT_PATH, input_path, "-o", bad_output_path],
            capture_output=True, text=True
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("error", result.stdout.lower())

    # ---------- Dry-run behavior ----------
    def test_dry_run_creates_no_output_file(self):
        input_path = os.path.join(TEST_LOGS_DIR, "valid_input.txt")
        output_path = os.path.join(self.temp_dir, "should_not_exist.csv")

        result = subprocess.run(
            [sys.executable, SCRIPT_PATH, input_path,
             "-o", output_path, "--dry-run"],
            capture_output=True, text=True
        )

        self.assertEqual(result.returncode, 0)
        self.assertIn("DRY RUN", result.stdout)
        self.assertFalse(os.path.exists(output_path))


if __name__ == "__main__":
    unittest.main()
