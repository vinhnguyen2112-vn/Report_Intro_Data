# Appendix

## A. Team assignments and arXiv ID ranges

Each member was assigned a range of 5,000 base arXiv IDs. The ranges include both endpoints.

| Team member | Milestone 1 assignment documented in the report | Assigned range | Papers |
| --- | --- | --- | ---: |
| Huỳnh Thị Yến Vy | Source download and file extraction | `2511.11709`–`2511.16708` | 5,000 |
| Nguyễn Vĩnh Nguyên | Assigned arXiv ID range | `2601.18156`–`2601.23155` | 5,000 |
| Nguyễn Trần Trọng Nhân | Semantic Scholar reference crawling | `2608.09007`–`2608.14006` | 5,000 |
| Trương Phan Minh Hằng | Entry discovery, metadata collection, and version tracking | `2609.12834`–`2609.17833` | 5,000 |
| **Total** | | | **20,000** |

The discovery export contains **20,000 distinct papers and 28,300 version IDs**. A paper with both `v1` and `v2` counts once in the paper total and twice in the version total. [Discovery export](../../data/milestone1/entry_discovery/discovered_papers_with_revised_dates.json)

## B. Where the M1 pipeline writes its files

The tree below shows the default paths in `Project_IntroData`. In the paper folder name, `2511.12027` becomes `2511-12027`. The JSON files keep the arXiv ID with the dot.

```text
data/
  input/milestone1/
    papers_index.json
  milestone1/
    discovery/
      discovered_papers_with_revised_dates.json
    papers/
      2511-12027/
        metadata.json
        references.json
        v1/
          <retained TeX and bibliography files>
    meta/
      download/
        download_status.json
        download_summary.json
      references/
        crawl_log.jsonl
        references_run_<run-id>.json
      benchmarks/
        m1_benchmark_<run-id>.json
```

The report repository stores copies of selected results under `Report_Intro_Data/data/milestone1/`. The pipeline generates `papers_index.json` during Entry Discovery. The saved discovery export can be used to rebuild it. [Pipeline Implementation](../implementation/implementation.ipynb)

## C. How to read the output files

| File or folder | Unit | What it contains |
| --- | --- | --- |
| `papers_index.json` | Paper | Maps a base arXiv ID to the version IDs that the download and reference stages use. |
| `metadata.json` | Paper | Title, authors, abstract, submission and revision dates, and version list from arXiv. |
| `v1/`, `v2/`, etc. | Version | Source files retained for that version. File names depend on the original archive. |
| `references.json` | Citing paper | One outgoing reference list from Semantic Scholar, with the version IDs recorded in `applies_to_versions`. |
| `download_status.json` | Paper and version | Download outcome, source type, retained file counts, and byte totals. |
| `download_summary.json` | Run | Aggregated download outcomes and storage figures. |

For paper `2511.12027`, Semantic Scholar reported `s2_reference_count = 74` and the crawler saved `n_refs = 74`. Of those saved references, `n_refs_with_arxiv = 63` had a known arXiv ID. The field `ref_submission_date` stores Semantic Scholar's `publicationDate` for a cited work.

## D. Counting rules

- **Source availability.** A version can count as successful if it retains usable TeX or BibTeX. For example, a version with a usable `.bib` and no `.tex` can still qualify. The downloader records source type separately to distinguish PDF-only responses from cases such as HTTP 404.
- **Reference coverage.** Count lookup outcomes by citing paper. Count references and arXiv ID coverage by the individual entries in `references.json`.
- **Storage.** The downloader tracks downloaded bytes, uncompressed bytes, and retained bytes. Report the denominator when quoting a storage-saving percentage. The benchmark separately records sampled resource use and final dataset size. [Data Statistics](../analysis/data_statistics.ipynb) · [Performance Benchmarking](../analysis/performance.ipynb)

## E. Evidence files in the report repository

| Evidence | What it supports |
| --- | --- |
| [Entry Discovery summary](../../data/milestone1/entry_discovery/smart_summary.json) | Assigned IDs, completed papers, and revision-date collection. |
| [Download summary](../../data/milestone1/downloader/download_summary.json) | Aggregate download outcomes and storage metrics. |
| [Reference crawl report](../../data/milestone1/references/reference_crawl.json) | Lookup coverage, counts of saved references, request statistics, and crawl warnings. |
| [M1 benchmark report](../../data/milestone1/benchmark/m1_benchmark.json) | Pipeline wall time, memory samples, and disk measurements. |

The report copy named `download_status .json` is truncated and fails JSON parsing. The download summary supports aggregate counts. A valid `download_status.json` from the corresponding run is needed to verify individual version outcomes.

## F. Service documentation

- [arXiv API User's Manual](https://info.arxiv.org/help/api/user-manual.html)
- [Semantic Scholar Academic Graph API](https://api.semanticscholar.org/api-docs/)
