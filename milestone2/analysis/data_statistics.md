# Data Statistics

Use one selected export set to compute the figures. Keep the denominator in the caption for each plot.

| Figure | Measure | Evidence and denominator |
| --- | --- | --- |
| Parser outcomes | Versions by `ok`, `partial`, `empty` and `failed` | Status counts divided by the total versions scanned by the parser. |
| Reference coverage | Papers with and without extracted references | `reference_statistics.json`, divided by `papers_total`. |
| References before and after deduplication | Entry counts and reduction percentage | Same-run reference statistics. Divide the difference by pre-dedup entries. |
| Reference field coverage | Title, authors, year and DOI availability | Count non-empty fields in `bibtex.jsonl` and divide by exported entries. Use diagnostic rules or sample reviews to assess correctness. |
| Full-text deduplication | Nodes before and after, overall and for multi-version papers | `dedup_summary.json`. Label the population for each comparison. |

## Checks before writing results

- Reconcile paper status totals, version status totals and raw-minus-retained counts independently.
- Compare M1 and M2 version inventories by paper ID and version when diagnosing a difference in corpus coverage.
- Compare the `bibtex.jsonl` row count with the reference export summary. If the combined pipeline summary reports a different total, trace the difference before quoting either as the final count.
- Read large JSONL files line by line for counts and use a small sample in the report. [Input Artifacts](../supporting/input_artifacts.md)
