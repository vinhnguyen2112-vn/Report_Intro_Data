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

Each range includes both endpoints. The discovery export contains 20,000 base arXiv IDs and 28,300 version IDs. The download summary records 28,300 versions. [Data Statistics](../analysis/data_statistics.ipynb)

## C. Corpus layout and data fields

Each paper folder uses a hyphen in place of the dot in its arXiv ID. The metadata retains the canonical ID. Source paths inside a version directory depend on the supplied archive.

```text
data/
  input/
    papers_index.json
  output/
    discovery/
      discovered_papers_with_revised_dates.json
    papers/
      2511-11709/
        metadata.json
        references.json
        v1/
          <retained source files>
    papers_download_meta/
      download_status.json
      download_summary.json
    papers_references_meta/
      crawl_log.jsonl
      references_run_<run-id>.json
    benchmark/
      m1_benchmark_<run-id>.json
```

| Artifact | Record key | Contents |
| --- | --- | --- |
| `papers_index.json` | Base arXiv ID | Version labels used by the download and reference modules. |
| `metadata.json` | Base arXiv ID | Title, authors, abstract, dates, and discovered versions. |
| Version directory | Base arXiv ID and version label | Retained TeX, BibTeX, and compiled bibliography files. |
| `references.json` | Base arXiv ID | Outgoing reference list from Semantic Scholar, linked to the paper's versions. |
| `download_status.json` | Base arXiv ID and version label | Download outcome, source type, file counts, and byte totals. |

## D. Counting rules

- **Source availability.** A successful version has at least one usable TeX or BibTeX file. A paper with only a usable BibTeX source can therefore count as having source.
- **Reference coverage.** Paper outcomes use one lookup per base arXiv ID. Reference-entry coverage uses each saved reference item as the unit.
- **Storage.** Source-file savings compare retained bytes with the downloader's pre-filter size. The benchmark samples disk use for `data/` and sums the observed paper folders for the final corpus size.

See [Data Statistics](../analysis/data_statistics.ipynb) for current counts and [Discussion and Conclusion](../analysis/discussion.ipynb) for exceptions.

## E. Measurement files

The report keeps copies of the discovery, download, reference, and benchmark artifacts under `data/milestone1/`. The integrated pipeline is launched from the source repository. [Pipeline Implementation](../implementation/implementation.ipynb) and [Performance Benchmarking](../analysis/performance.ipynb)

## F. Reference documentation

- [arXiv API User's Manual](https://info.arxiv.org/help/api/user-manual.html)
- [Semantic Scholar Academic Graph API](https://api.semanticscholar.org/api-docs/)
