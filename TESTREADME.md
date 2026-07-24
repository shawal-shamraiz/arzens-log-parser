# TESTREADME.md

Test suite for `log_parser.py` — THE ARZENS Beginner Track, Assignment 2, Task 3.

## How to run

```bash
python test_parser.py
```
or, if pytest is installed:
```bash
pytest test_parser.py -v
```

Both commands run the same 9 tests. `test_parser.py` must be in the same
folder as `log_parser.py` and the `test_sample_logs/` folder.

## What each test verifies

| # | Test name | Verifies |
|---|---|---|
| 1 | `test_valid_input_parses_correctly` | A correctly formatted log file is parsed with 0 skipped lines, and every field (timestamp, source_ip, event_type, status) matches the expected value exactly. |
| 2 | `test_missing_fields_are_skipped_not_crashed` | Lines with the wrong number of comma-separated fields are counted as skipped, the script doesn't crash, and the one valid line in the file still gets through. |
| 3 | `test_malformed_timestamps_are_skipped` | Lines with a timestamp that doesn't match the expected format are skipped, with an accurate skip count, while a valid line in the same file is still extracted. |
| 4 | `test_empty_file_produces_zero_and_zero` | Calling the parser function directly on a 0-byte file returns 0 processed, 0 skipped, and an empty record list (no crash on the "no lines to loop over" edge case). |
| 5 | `test_empty_file_prints_helpful_message` | Running the empty file through the actual command-line script prints a message containing "empty" and exits with code 0 (not treated as an error). |
| 6 | `test_duplicates_are_preserved_not_deduplicated` | Two identical log lines are both kept in the parsed records and both written to the output CSV — the parser does not silently deduplicate. |
| 7 | `test_unsafe_output_path_raises_instead_of_silently_failing` | Calling `write_csv()` directly with a path in a folder that doesn't exist raises an `OSError` rather than failing silently or writing a partial file. |
| 8 | `test_unsafe_output_path_via_cli_gives_helpful_error` | Running the actual script with a broken output path exits with a non-zero code and prints a message containing "error", instead of an unhandled traceback. |
| 9 | `test_dry_run_creates_no_output_file` | Running the script with `--dry-run` prints the "DRY RUN" summary and exits code 0, but does **not** create the output file on disk. |

## Design notes

- Tests 1, 2, 3, 4, and 6 (first case) call `log_parser.process_log_file()`
  and `log_parser.write_csv()` directly. This is faster and lets us check
  exact returned data, not just printed text.
- Tests 5, 6 (second case), and 9 run `log_parser.py` as a real subprocess,
  because they're checking behavior that only exists when the script runs
  as a program from the command line — the console message and the exit
  code.
- `setUp`/`tearDown` create and remove a fresh temporary folder for every
  test, so output files from one test can never affect another test, and
  nothing gets left behind on disk after the suite finishes.
- Test input files live in `test_sample_logs/` instead of being generated
  inline in the test code, so the exact bad data being tested against is
  easy to open and inspect on its own.
