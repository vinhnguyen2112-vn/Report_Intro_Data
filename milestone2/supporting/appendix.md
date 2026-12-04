# Appendix

## A. Output layout

The default full-run outputs in the source repository are grouped under `data/milestone2/`. [Pipeline Implementation](../implementation/pipeline.ipynb)

```text
data/milestone2/
├── parsed_structure/<paper>/vN/
│   ├── merged.tex
│   └── outline.json
├── cleaned_structure/<paper>/vN/
│   └── cleaned_nodes.json
├── reference_output/
│   ├── papers_with_ref/
│   ├── papers_without_ref/
│   ├── bibtex.jsonl
│   └── reference_statistics.json
├── dedup_fulltext/
│   ├── elements.jsonl
│   ├── hierarchy.jsonl
│   ├── coverage.jsonl
│   └── dedup_summary.json
└── meta/
    ├── benchmarks/
    ├── logs/
    └── reference_reports/
```

A paper's reference folder contains its `references.bib` and `cite_map.json`. The default `meta/reference_reports/` folder holds per-paper diagnostics and field warnings. A custom reference output name can use a sibling directory with the `_reports` suffix. [Reference Processing](../implementation/reference_processing.ipynb)

## B. Record keys and counting rules

| Artifact | Record key | Use |
| --- | --- | --- |
| `outline.json`, `merged.tex` and `cleaned_nodes.json` | Paper ID and version | Follow a source version through parsing and cleanup. |
| `bibtex.jsonl` | Citing `arxiv_id` and `citation_key` | Locate an extracted reference for M3 matching. |
| `elements.jsonl` | Paper ID and `element_id` | Look up the content shared across versions of one paper. |
| `hierarchy.jsonl` | Paper ID, version, element and parent | Recover the position and relationships of elements in a version. |
| `coverage.jsonl` | Paper ID, with version outcomes in each row | Check which versions contributed elements. |
| `*_errors.jsonl` | Stage, paper ID and version when available | Trace diagnostic events to the stage and source they affect. |

One publication job can contain several versions. A reference coverage rate uses papers with reported bibliography outcomes. A reference reduction rate uses the number of parsed entries before deduplication. A full-text reduction rate uses the before-deduplication node count for the group shown. [Data Statistics](../analysis/data_statistics.ipynb)

## C. Evidence for the reported results

| Run | Evidence | What it supports |
| --- | --- | --- |
| 3 December, 23:07 UTC+7 | [M2 benchmark](../../data/milestone2/benchmark/m2_benchmark.json) | 20,000 observed jobs, stage timings, memory, and output sizes. |
| 3 December | [3 December reference statistics](../../data/milestone2/references/reference_statistics.json) and [per-paper reference summary](../../data/milestone2/references/reference_processing_summary.json) | Reference outcomes for 19,999 papers and 28,449 versions, with 857,972 retained entries. |
| 3 December | [Parser log](../../data/milestone2/parse/parse_errors.jsonl) and [cleanup log](../../data/milestone2/cleanup_error/cleanup_errors.jsonl) | Version-level parsing and cleanup diagnostics. |
| 3 December | [Reference-stage log](../../data/milestone2/references/dedup_ref_errors.jsonl) and [full-text stage log](../../data/milestone2/dedup_fulltext/dedup_fulltext_errors.jsonl) | Citation-key conflicts, the timed-out publication, and the recorded full-text diagnostics. |
| 3 December | [3 December deduplication summary](../../data/milestone2/dedup_fulltext/dedup_summary.json) | Parser outcomes, full-text node and leaf reductions, hierarchy links, and version coverage. |
| 3 December | [Paper IDs with zero references](../../data/milestone2/references/no_reference_paper_ids.json) | 1,165 citing papers that yielded zero entries across their checked versions. |
| 3 December | [Reference field diagnostics](../../data/milestone2/references/reference_field_errors.json) | 140,258 diagnostic records, including 138,603 field checks, 1,638 zero-reference version outcomes and 17 source errors. |

A historical standalone reference export generated on **2 December at 19:26 UTC+7** lists **855,980** entries, and its JSONL row count agrees. An earlier checkpointed integrated summary lists **855,981** after deduplication. Both record 1,209,312 raw entries. The one-entry difference between those historical summaries remains open.

## D. Reproducing a result

Keep the run timestamp, input path, worker count, filters, and checkpoint state with the evidence used for a table or figure. For a worked example, keep the parsing and cleanup files for the same paper version and the corresponding bibliography. Before reporting a bibliography total, compare the `bibtex.jsonl` row count to the summary for that export. [Performance Benchmarking](../analysis/performance.md) · [Validation and Discussion](../analysis/discussion.ipynb)
