# Repository Structure

The source repository, `Project_IntroData`, keeps pipeline code in `src/` and data in `data/`. The tree below shows the main folders in the supplied project snapshot. The examples in this chapter use paths relative to the root of that repository.

## 1. Directory layout

```text
Project_IntroData/
├── data/
│   ├── input/
│   │   ├── milestone1/
│   │   └── milestone3/manual_labeling/
│   ├── milestone1/
│   │   ├── discovery/
│   │   ├── meta/
│   │   └── papers/
│   ├── milestone2/
│   │   ├── parsed_structure/
│   │   ├── cleaned_structure/
│   │   ├── reference_output/
│   │   ├── dedup_fulltext/
│   │   └── meta/
│   └── milestone3/
│       ├── cleaned/
│       ├── labels/
│       ├── features/
│       ├── models/
│       └── predictions/
└── src/
    ├── m1/                     # Entry discovery, source downloads and reference crawling
    ├── m2/                     # LaTeX parsing, normalization and deduplication
    ├── m3/                     # Cleaning, labeling, features and matching
    ├── run_m1.py
    └── run_m2.py
```

## 2. How the data moves between milestones

### Milestone 1 — Collect papers and reference metadata

| Folder | What it contains and who uses it |
| --- | --- |
| `data/input/milestone1/` | `group_ids.txt` lists the assigned arXiv IDs. `id_ownership.csv` maps IDs to team members, and `group_summary.json` summarizes the assignment. Entry Discovery generates `papers_index.json` as a handoff to the source downloader and reference crawler. |
| `data/milestone1/discovery/` | The discovery export, crawl queue and checkpoints. The export records the discovered papers and their versions. The queue and checkpoints support resuming a crawl. |
| `data/milestone1/papers/<paper>/` | Downloaded source files in version folders such as `v1/`. The Semantic Scholar crawler saves its per-paper reference metadata in `references.json`. M2 uses the source folders, and M3 cleaning uses the reference metadata. |
| `data/milestone1/meta/` | Download and crawl summaries, logs and benchmark results used to track runs and support the report. |

[Milestone 1 — Data Crawling](milestone1/index.md)

### Milestone 2 — Parse sources and consolidate versions

| Folder | What it contains and who uses it |
| --- | --- |
| `data/milestone2/parsed_structure/` | Per-version `merged.tex` and `outline.json` files. These provide the text and section structure used by the cleanup stage. |
| `data/milestone2/cleaned_structure/` | Per-version `cleaned_nodes.json` files containing normalized text, formulas and figure content for full-text deduplication. |
| `data/milestone2/reference_output/` | Bibliography results under `papers_with_ref/` and `papers_without_ref/`, the combined `bibtex.jsonl` export and `reference_statistics.json`. M3 cleaning reads the BibTeX export for matching. |
| `data/milestone2/dedup_fulltext/` | `elements.jsonl` holds deduplicated content, `hierarchy.jsonl` records links between elements and the document structure, and `coverage.jsonl` records version coverage. The pipeline uses `_spool/` to stage and resume work. |
| `data/milestone2/meta/` | Benchmarks, error logs and reference diagnostics for tracing issues to papers or versions. |

[Milestone 2 — LaTeX Parsing and Deduplication](milestone2/index.md)

### Milestone 3 — Prepare candidate pairs and match citations

| Folder | What it contains and who uses it |
| --- | --- |
| `data/input/milestone3/manual_labeling/` | The team’s review files used to create manual labels. |
| `data/milestone3/cleaned/` | `papers_clean.parquet`, `bibtex_clean.parquet` and `references_clean.parquet`. The BibTeX table contains entries extracted from source files. The reference table contains cleaned Semantic Scholar records. |
| `data/milestone3/labels/` | `manual_labels.parquet` and `auto_labels.parquet` store labels from human review and automatic rules. `publication_splits.parquet` assigns citing papers to train, validation and test sets. |
| `data/milestone3/features/run_<id>/` | A feature engineering run. It pairs BibTeX entries with candidate references from the same citing paper and calculates features such as title and author similarity. Split-specific feature tables are stored under the run’s `features/` folder. The pipeline writes `COMPLETE` after the outputs are ready. |
| `data/milestone3/models/` | The trained matcher, saved as `matcher.joblib`. |
| `data/milestone3/predictions/` | The matching results in `predictions.parquet`, along with evaluation results and exports by team member. |

## 3. Trace one paper through the pipeline

For arXiv paper `2511.11709`, start with the M1 source folder `data/milestone1/papers/2511-11709/`. To trace a specific version, open the same `vN/` folder under M2’s `parsed_structure/2511-11709/` and `cleaned_structure/2511-11709/`. To trace the extracted citations in M3, filter `bibtex_clean.parquet` and `references_clean.parquet` by the citing paper’s `arxiv_id`. On a candidate row, `citation_key` identifies the source bibliography entry and `ref_arxiv_id` identifies the proposed cited paper.

## 4. Data used in this report

The `data/` folder in `Report_Intro_Data` holds the run summaries, benchmarks, and logs used in the report. The full exports stay in the project data workspace. In the **3 December M2 run**, `elements.jsonl` occupied **2.36 GiB** and `hierarchy.jsonl` occupied **1.50 GiB**. The first file stores shared content, and the second records how that content is arranged in each paper version. [M2 benchmark](data/milestone2/benchmark/m2_benchmark.json)

The examples give a paper ID and version so readers can trace the source and its output. File paths for earlier runs follow the directory layout in use at the time.

[Project_IntroData source repository](https://github.com/bamibosua/Project_IntroData)
