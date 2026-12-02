# Structure Parsing

Use `src/parsing/runner.py`, `gather.py` and `outline.py` to explain how the parser starts from a paper-version folder, selects the main TeX document and gathers files included by it. Then explain how it builds the outline from the gathered source.

## Example to include

Choose a version with separate files for its sections. Show the original file tree, a short excerpt with an include command, the corresponding part of `merged.tex`, and the section hierarchy in `outline.json`. Explain one diagnostic on a real paper with a missing include or an ambiguous root if the logs provide one.

## Evidence to collect

- M1 source files for the example.
- `parsed_structure/<paper>/vN/{merged.tex,outline.json}` for the same version.
- `parse_status_counts` from `dedup_summary.json` and relevant entries in `m2_logs/parse_errors.jsonl`.
- Standalone parser telemetry, if it was collected separately. State its scope before using its counts.

Use versions as the denominator for parser outcomes. Report `ok`, `partial`, `empty` and `failed` as separate categories. [Data Statistics](../analysis/data_statistics.md)
