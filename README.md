# arXiv Project Report

This repository contains the Jupyter Book report. The crawling and parsing pipelines live in the separate `Project_IntroData` repository.

## Build the report

From this repository root, install the report dependencies and build the book.

```powershell
python -m pip install -r requirements.txt
jupyter-book build . -W --keep-going
```

Open `_build/html/index.html` to view the result.

## Milestone 1 inputs

Place the run files under `data/milestone1/` before building or rerunning the notebooks. The attached Entry Discovery export is the 29 November metadata snapshot; the downloader, reference crawler and integrated benchmark files are from the 3 December run.

| Directory | Files |
| --- | --- |
| `entry_discovery/` | `discovered_papers_with_revised_dates.json`, `smart_summary.json` |
| `downloader/` | `download_summary.json`, `download_status.json` |
| `references/` | `references_crawl.json` and optional `crawl_log.jsonl` |
| `benchmark/` | `m1_benchmark.json` |

The Git repository ignores `data/`. These files are needed to rerun the Milestone 1 notebooks locally. The reference chapter uses aggregate statistics when the batch checkpoint log is unavailable.

After changing the inputs, rerun the Milestone 1 notebooks locally and save their tables and figures in the notebooks. GitHub Pages renders the saved outputs from a clean checkout.

## Milestone 2

The report outline and the list of required inputs are in [Milestone 2](milestone2/index.md). Use the selected run's summaries and small examples to complete the report.
