#!/usr/bin/env python3
"""
log_parser.py

A simple command-line tool that reads a security event log (plain text,
comma-separated) and extracts structured fields into a clean CSV file.

Author: Shawal Shamraiz
THE ARZENS - Beginner Track, Assignment 2, Task 2

Usage:
    python log_parser.py <input_log_file> [-o OUTPUT_CSV] [--dry-run]

Examples:
    python log_parser.py sample_logs.txt
    python log_parser.py sample_logs.txt -o output_parsed.csv
    python log_parser.py sample_logs.txt --dry-run
"""

import argparse
import csv
import os
import sys
from datetime import datetime

# Expected raw log line format:
#   <timestamp>,<source_ip>,<event_type>,<status>
# Example:
#   2026-07-15T10:23:45Z,192.168.1.100,LOGIN,SUCCESS

EXPECTED_FIELD_COUNT = 4
TIMESTAMP_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
CSV_HEADERS = ["timestamp", "source_ip", "event_type", "status"]


def parse_line(raw_line):
    """
    Takes one raw log line and pulls out the 4 fields we care about.
    Returns a dict if the line looks good, or None if something about
    it is off (wrong number of fields, empty field, bad timestamp, etc).
    """
    line = raw_line.strip()
    if not line:
        return None

    parts = line.split(",")
    if len(parts) != EXPECTED_FIELD_COUNT:
        # Wrong number of fields - line doesn't match the expected format
        return None

    raw_timestamp, source_ip, event_type, status = [p.strip() for p in parts]

    # If any field ended up empty after stripping, treat it as malformed
    if not raw_timestamp or not source_ip or not event_type or not status:
        return None

    # Normalize the timestamp to ISO 8601. If it doesn't match the
    # expected format, the line is malformed and gets skipped.
    try:
        parsed_time = datetime.strptime(raw_timestamp, TIMESTAMP_FORMAT)
    except ValueError:
        return None

    normalized_timestamp = parsed_time.isoformat() + "Z"

    return {
        "timestamp": normalized_timestamp,
        "source_ip": source_ip,
        "event_type": event_type,
        "status": status,
    }


def process_log_file(input_path):
    """
    Reads the input file line by line and parses each one.
    Returns (records, total_lines, skipped_count) where records is the
    list of successfully parsed lines and skipped_count is how many
    lines didn't parse.
    """
    records = []
    total_lines = 0
    skipped_count = 0

    with open(input_path, "r", encoding="utf-8") as log_file:
        for raw_line in log_file:
            if raw_line.strip() == "":
                # Blank lines are ignored entirely, not counted as skipped
                continue

            total_lines += 1
            parsed = parse_line(raw_line)

            if parsed is None:
                skipped_count += 1
            else:
                records.append(parsed)

    return records, total_lines, skipped_count


def write_csv(records, output_path):
    """Write the parsed records to a CSV file, including headers."""
    with open(output_path, "w", newline="", encoding="utf-8") as out_file:
        writer = csv.DictWriter(out_file, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for record in records:
            writer.writerow(record)


def main():
    parser = argparse.ArgumentParser(
        description="Parse a security log file and extract fields into a CSV file."
    )
    parser.add_argument(
        "input_file",
        help="Path to the input log file to parse"
    )
    parser.add_argument(
        "-o", "--output",
        default="output_parsed.csv",
        help="Path to the output CSV file (default: output_parsed.csv)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would happen without writing any output file"
    )
    args = parser.parse_args()

    # make sure the file actually exists before we try to open it
    if not os.path.isfile(args.input_file):
        print(f"Error: input file '{args.input_file}' was not found.")
        sys.exit(1)

    try:
        records, total_lines, skipped_count = process_log_file(args.input_file)
    except PermissionError:
        print(f"Error: permission denied while reading '{args.input_file}'.")
        sys.exit(1)
    except OSError as err:
        print(f"Error: could not read '{args.input_file}' ({err}).")
        sys.exit(1)

    successful_count = len(records)

    # empty file isn't really an error, just nothing to do
    if total_lines == 0:
        print("Input file is empty. Nothing to process.")
        if args.dry_run:
            print("(dry run - no output file would be created)")
        return

    # dry run just reports what would happen, doesn't touch the filesystem
    if args.dry_run:
        print("--- DRY RUN (no files were written) ---")
        print(f"Input file:              {args.input_file}")
        print(f"Would write output to:   {args.output}")
        print(f"Total lines processed:   {total_lines}")
        print(f"Would extract:           {successful_count}")
        print(f"Would skip (malformed):  {skipped_count}")
        return

    try:
        write_csv(records, args.output)
    except PermissionError:
        print(f"Error: permission denied while writing to '{args.output}'.")
        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: the folder for '{args.output}' doesn't exist.")
        sys.exit(1)
    except OSError as err:
        print(f"Error: could not write to '{args.output}' ({err}).")
        sys.exit(1)

    print("--- Log Parsing Summary ---")
    print(f"Total lines processed:   {total_lines}")
    print(f"Successful extractions:  {successful_count}")
    print(f"Skipped (malformed):     {skipped_count}")
    print(f"Output written to:       {args.output}")


if __name__ == "__main__":
    main()
