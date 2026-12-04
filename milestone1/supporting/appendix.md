# Appendix

## A. Team responsibilities

| Team member | Milestone 1 assignment |
| --- | --- |
| Trương Phan Minh Hằng | Entry discovery, metadata retrieval, and version tracking. |
| Huỳnh Thị Yến Vy | Source download and selective extraction. |
| Nguyễn Trần Trọng Nhân | Reference and citation-network crawling. |
| Nguyễn Vĩnh Nguyên | Assigned arXiv ID range listed in Section B. |

The module assignments are documented in the [Implementation notebook](../implementation/implementation.ipynb).

## B. Assigned arXiv ID ranges

| Team member | First arXiv ID | Last arXiv ID | Assigned IDs |
| --- | --- | --- | ---: |
| Huỳnh Thị Yến Vy | `2511.11709` | `2511.16708` | 5,000 |
| Nguyễn Vĩnh Nguyên | `2601.18156` | `2601.23155` | 5,000 |
| Nguyễn Trần Trọng Nhân | `2608.09007` | `2608.14006` | 5,000 |
| Trương Phan Minh Hằng | `2609.12834` | `2609.17833` | 5,000 |
| **Total** | | | **20,000** |

Each range includes both endpoints. The 29 November discovery export contains 20,000 base arXiv IDs and 28,300 version IDs. The 3 December download summary records 28,451 versions across the same 20,000 paper IDs. [Data Statistics](../analysis/data_statistics.ipynb)

## C. Corpus layout and data fields

Each paper folder uses a hyphen in place of the dot in its arXiv ID. The metadata retains the canonical ID. Source paths inside a version directory depend on the supplied archive.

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

| Artifact | Record key | Contents |
| --- | --- | --- |
| `papers_index.json` | Paper | Maps a base arXiv ID to the version IDs that the download and reference stages use. |
| `metadata.json` | Paper | Title, authors, abstract, submission and revision dates, and version list from arXiv. |
| `v1/`, `v2/`, etc. | Version | Source files retained for that version. File names depend on the original archive. |
| `references.json` | Citing paper | One outgoing reference list from Semantic Scholar, with the version IDs recorded in `applies_to_versions`. |
| `download_status.json` | Paper and version | Download outcome, source type, retained file counts, and byte totals. |
| `download_summary.json` | Run | Aggregated download outcomes and storage figures. |


## D. Counting rules

- **Source availability.** A version can count as successful if it retains usable TeX or BibTeX. For example, a version with a usable `.bib` and no `.tex` can still qualify. The downloader records source type separately to distinguish PDF-only responses from cases such as HTTP 404.
- **Reference coverage.** Count lookup outcomes by citing paper. Count references and arXiv ID coverage by the individual entries in `references.json`.
- **Storage.** The downloader tracks downloaded bytes, uncompressed bytes, and retained bytes. Report the denominator when quoting a storage-saving percentage. The benchmark separately records sampled resource use and final dataset size. [Data Statistics](../analysis/data_statistics.ipynb) · [Performance Benchmarking](../analysis/performance.ipynb)

## E. Evidence files in the report repository

| Evidence | What it supports |
| --- | --- |
| [Entry Discovery summary](../../data/milestone1/entry_discovery/smart_summary.json) | Assigned IDs, completed papers, and revision-date collection. |
| [Download summary](../../data/milestone1/downloader/download_summary.json) | Aggregate download outcomes and storage metrics. |
| [Reference crawl report](../../data/milestone1/references/references_crawl.json) | Lookup coverage, counts of saved references, request statistics, and crawl warnings. |
| [M1 benchmark report](../../data/milestone1/benchmark/m1_benchmark.json) | Pipeline wall time, memory samples, and disk measurements. |

## F. Reference documentation

- [arXiv API User's Manual](https://info.arxiv.org/help/api/user-manual.html)
- [Semantic Scholar Academic Graph API](https://api.semanticscholar.org/api-docs/)
