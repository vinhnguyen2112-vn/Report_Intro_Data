# Input Artifacts for the Report

## Pipeline inputs

| Input | Use |
| --- | --- |
| `data/output/papers/<paper>/vN/` in the source repository, or the folder passed to `--papers-dir` | Original TeX, BibTeX and compiled bibliographies. Choose small examples for the report. |
| M1 discovery export and `papers_index.json` | Compare the assigned publication and version inventory to what M2 processed. |

## Evidence to collect from a selected M2 run

| Where the pipeline writes it | What the report needs |
| --- | --- |
| `data/output/parsed_structure/<paper>/vN/` | `outline.json` and `merged.tex` for at least one traceable example. |
| `data/output/cleaned_structure/<paper>/vN/` | `cleaned_nodes.json` for the same version. |
| `data/output/reference_output/` or `--reference-output` | `reference_statistics.json`, counts or a sample from `bibtex.jsonl`, plus example `references.bib` and `cite_map.json`. |
| Sibling directory with suffix `_reports` | `reference_processing_summary.json` and diagnostics such as `reference_field_errors.jsonl`. |
| `data/output/dedup_fulltext/` | `dedup_summary.json` and samples or aggregates from `elements.jsonl`, `hierarchy.jsonl` and `coverage.jsonl`. |
| `data/output/benchmark/` and `data/output/m2_logs/` | The relevant `m2_benchmark_*.json` sessions and `*_errors.jsonl` files. |

Place selected copies and small samples in `Report_Intro_Data/data/milestone2/`. Record the run timestamp, source revision, input path, worker count, filter options and resume state with the selected copies. Keep the full exports in the data workspace and point report readers to the corresponding summaries or samples.

## Current evidence and open checks

- The book has an earlier [reference statistics snapshot](../evidence/reference_statistics.json) dated **2026-12-02 06:14 +07:00**. It reports **28,300 versions** and **854,489 entries after deduplication**.
- The later workspace export in `reference_output/reference_statistics.json` reports **28,196 versions** and **855,980 entries after deduplication**. The assembled `dedup_summary.json` reports **855,981** unique reference entries. Reconcile that one-entry gap before selecting a unified reference count for the report.
- The combined pipeline summary and the two benchmark sessions are available in the source workspace. Record which session produced each reported measure. [Performance Benchmarking](../analysis/performance.md)
