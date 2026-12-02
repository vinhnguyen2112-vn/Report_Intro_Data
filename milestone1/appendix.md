# Appendix

## A. Team responsibilities

| Team member | Milestone 1 assignment |
| --- | --- |
| Trương Phan Minh Hằng | Entry discovery, metadata retrieval, and version tracking. |
| Huỳnh Thị Yến Vy | Source download and selective extraction. |
| Nguyễn Trần Trọng Nhân | Reference and citation-network crawling. |
| Nguyễn Vĩnh Nguyên | Assigned arXiv ID range listed in Section B. |

The module assignments are documented in the [Implementation notebook](implementation.ipynb).

## B. Assigned arXiv ID ranges

| Team member | First arXiv ID | Last arXiv ID | Assigned IDs |
| --- | --- | --- | ---: |
| Huỳnh Thị Yến Vy | `2511.11709` | `2511.16708` | 5,000 |
| Nguyễn Vĩnh Nguyên | `2601.18156` | `2601.23155` | 5,000 |
| Nguyễn Trần Trọng Nhân | `2608.09007` | `2608.14006` | 5,000 |
| Trương Phan Minh Hằng | `2609.12834` | `2609.17833` | 5,000 |
| **Total** | | | **20,000** |

Each range includes both endpoints. The saved discovery log contains 20,000 unique base IDs and 27,481 version IDs. The saved download log contains 28,005 version records. Each total describes the inventory in its own log. [Entry Discovery](entry_discovery.ipynb) · [Data Statistics](data_statistics.ipynb)

## C. Corpus layout and data fields

Each paper has a metadata file and version-specific source folders. The directory name uses a hyphen where the arXiv ID uses a dot. The canonical ID remains available in the metadata. Bibliographies are exported at paper level, where entries from different versions of the same paper can be deduplicated.

```text
papers/
  2511-11709/
    metadata.json
    v1/
      main.tex
reference_output/
  2511-11709/
    references.bib
    cite_map.json
```

| Artifact | Record key | Fields or contents |
| --- | --- | --- |
| `data/milestone1/discovery_log.json` | `arxiv_id` | Title, authors, abstract, submission and revision dates, venue, latest version, version IDs, and discovery `status`. |
| `papers/<paper>/metadata.json` | `arxiv_id` | Per-paper metadata used by later stages. |
| `data/milestone1/download_status.json` | `arxiv_id`, with version records nested under `version_downloads` | Paper status and download time. Each version records its source type, status, byte counts, TeX and BibTeX file counts, and retained paths. |
| `reference_output/<paper>/references.bib` | Citing paper ID and BibTeX key | Bibliographic fields such as author, title, and year when available. |
| `reference_output/<paper>/cite_map.json` | Paper ID and original citation key | Replacement citation keys recorded during deduplication. The map is available for papers with recorded key changes. |

Join discovery and download records using the base `arxiv_id` and the version label, such as `v1`. The discovery log stores a full version ID such as `2511.11709v1`, while the download log uses `v1` as the key within that paper's `version_downloads`.

## D. Source availability and excluded records

The saved download log labels **1,562 versions** `pdf_only` and **one version** `pdf_or_other`. At paper level, `paper_status` labels **1,138 papers** `no_tex_source`. A separate check for at least one counted TeX file gives **1,139 papers** with zero TeX files, because one TAR package was marked `success` and retained only a `.bib` file.

| arXiv ID | Version | Recorded outcome |
| --- | --- | --- |
| `2511.11721` | `v1`, `v2` | Both versions are labeled `pdf_only`. |
| `2511.13245` | `v1` | The version is labeled `pdf_or_other`. |
| `2511.13179` | `v1` | TAR extraction is marked `success` and retains `v2-iqt.bib`, with zero TeX files. |

The discussion's Fulltext summary separately records **113 HTTP 404 responses** at version level. Use the source type and status from the relevant run when listing exceptions. Confirmation of a withdrawal requires paper-level evidence. [Discussion and Limitations](discussion.ipynb)

`data/milestone1/missing_arxiv_ids.csv` contains **640 paper-version pairs across 499 papers** excluded from the storage analysis preserved in `sample.ipynb`. That analysis required both size fields to be present and the uncompressed size to be positive. All 640 pairs appear in the saved download log, including 44 versions marked as successful TAR extractions. The CSV is an exclusion list for that storage analysis.

## E. Run configuration and measurement methods

Discovery used one HTTP connection, batches of up to 50 IDs for metadata and revision queries, a 3.5-second delay, and a 600-second cooldown. The Fulltext summary records Google Drive output paths under `/content/drive`. Hardware capacity and the crawler's exact Python version are unspecified in that snapshot. The report deployment workflow specifies Python 3.11 for building Jupyter Book. [Implementation notebook](implementation.ipynb)

| Metric | Measurement |
| --- | --- |
| Paper-level processing coverage | Divide processed paper records by the number of assigned IDs. |
| TeX availability | Count papers with at least one version containing TeX and divide by the number of assigned papers. State explicitly when using a status-based count instead of a file count. |
| Wall time per processed paper | Divide cumulative Fulltext wall time by the number of processed papers, including cached records. |
| Peak memory | Use the Fulltext summary's `peak_rss_mb`. Python heap measurements from `tracemalloc` refer to a different metric. |
| Storage reduction | Subtract retained source bytes from the baseline and divide by that baseline. State whether the baseline is the raw archive size or the uncompressed size. Divide byte counts by 2³⁰ to report GiB. |

## F. Reference documentation

- [arXiv API User's Manual](https://info.arxiv.org/help/api/user-manual.html)
- [Semantic Scholar Academic Graph API](https://api.semanticscholar.org/api-docs/)
- [arxiv.py Python wrapper](https://github.com/lukasschwab/arxiv.py)
