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

Place the files for the same crawl under `data/milestone1/` before building or rerunning the notebooks.

| Directory | Files |
| --- | --- |
| `entry_discovery/` | `discovered_papers_with_revised_dates.json`, `smart_summary.json` |
| `downloader/` | `download_summary.json` |
| `references/` | `reference_crawl.json` and optional `crawl_log.jsonl` |
| `benchmark/` | `m1_benchmark.json` |

The Git repository ignores `data/`. Supply these files separately in a new checkout or CI build. The reference chapter uses aggregate statistics when the batch checkpoint log is unavailable.

After changing the inputs, rerun the analysis notebooks so their saved outputs reflect the new data before rebuilding the book. The build uses the saved artifacts and does not run the M1 crawler.

## Milestone 2

The report outline and the list of required inputs are in [Milestone 2](milestone2/index.md). Use the selected run's summaries and small examples to complete the report.
