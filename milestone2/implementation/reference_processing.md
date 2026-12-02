# Reference Extraction and Deduplication

Use `src/reference_pipeline/main.py`, `extraction/` and `processing/reference_deduplicator.py` to describe the reference workflow. It reads references from the parsed TeX and available bibliography sources in the original paper folders. Show how entries are normalized, how citations are used when selecting entries from large BibTeX files, and how duplicate entries are combined within a citing paper across versions.

## Examples to include

- A structured `.bib` entry and the corresponding row in `bibtex.jsonl`.
- A manual or compiled bibliography entry from `.tex` or `.bbl`. Show which fields the parser recovered and which were missing or ambiguous.
- A duplicated reference across versions. Show the final bibliography key and its mapping in `cite_map.json` if a key changed.

## Evidence to collect

Use the chosen `reference_statistics.json` together with the `bibtex.jsonl`, per-paper `references.bib` and `cite_map.json`, and the diagnostics produced by that run. The source `.tex`, `.bib` or `.bbl` makes the examples traceable. [Input Artifacts](../supporting/input_artifacts.md)

Keep three counts separate in the report. Papers with at least one extracted entry are a paper-level count. Versions with no references are a version-level count. Missing-field or suspicious-field diagnostics count occurrences of a rule. [Data Statistics](../analysis/data_statistics.md)
