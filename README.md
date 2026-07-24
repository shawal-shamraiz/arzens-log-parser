# log_parser.py

A small command-line tool for THE ARZENS Beginner Track — Assignment 2, Task 2.
It reads a plain-text security log, pulls out four fields from each line
(timestamp, source IP, event type, status), and writes them out to a clean
CSV file.

## What it does

- Reads a log file where each line looks like:
  ```
  2026-07-15T10:23:45Z,192.168.1.100,LOGIN,SUCCESS
  ```
- Extracts `timestamp`, `source_ip`, `event_type`, `status` from each line.
- Normalizes every timestamp to ISO 8601 format.
- Skips any line that's malformed (wrong number of fields, empty fields,
  or a timestamp that can't be parsed) instead of crashing, and keeps a
  count of how many lines were skipped.
- Writes the successfully parsed lines to a CSV file with headers.
- Prints a short summary to the console when it's done.

## Requirements

Python 3.7+. No external libraries needed — everything used
(`argparse`, `csv`, `datetime`, `os`, `sys`) is part of the standard library.

## Usage

Basic run (writes to `output_parsed.csv` by default):
```bash
python log_parser.py sample_logs.txt
```

Choose a custom output file:
```bash
python log_parser.py sample_logs.txt -o my_output.csv
```

Dry run — see what would happen without writing anything:
```bash
python log_parser.py sample_logs.txt --dry-run
```

## Example output

Running `python log_parser.py sample_logs.txt` on the included sample file
prints:
```
--- Log Parsing Summary ---
Total lines processed:   12
Successful extractions:  10
Skipped (malformed):     2
Output written to:       output_parsed.csv
```

`sample_logs.txt` intentionally includes two bad lines (one missing fields,
one with an invalid timestamp) and one duplicate entry, to show that the
parser skips malformed lines without crashing and keeps duplicates instead
of silently removing them. `output_parsed.csv` in this folder is the actual
result of that run.

## Error handling

The script won't crash on:
- A missing input file (prints an error, exits with code 1)
- A completely empty input file (prints a message, exits cleanly)
- Malformed log lines (skipped and counted, rest of the file still processed)
- An output path whose folder doesn't exist (prints an error, exits with code 1)
- Permission errors on either the input or output file (prints an error, exits with code 1)

## Files in this submission

| File | Purpose |
|---|---|
| `log_parser.py` | Main script |
| `sample_logs.txt` | 12 sample log lines (10 valid, 2 malformed, 1 duplicate) |
| `output_parsed.csv` | Actual output from running the script on the sample above |
| `README.md` | This file |
