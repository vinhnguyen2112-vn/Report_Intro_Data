# Milestone 1 — Data Crawling

Milestone 1 builds a corpus from **20,000 assigned arXiv papers**. The pipeline discovers each paper and its versions, downloads the available source files, and collects outgoing references from Semantic Scholar. The corpus supports source parsing in Milestone 2 and reference matching in Milestone 3.

## Report guide

| Section | What it covers |
| --- | --- |
| [Data Sources and Tools](supporting/data_sources_tools.md) | The services and Python libraries used for the crawl. |
| [Pipeline Implementation](implementation/implementation.ipynb) | How discovery, source downloads, and reference crawling pass data between stages. |
| [Entry Discovery](implementation/entry_discovery.ipynb) | ID ranges, batched metadata requests, revision dates, and checkpoints. |
| [Download Fulltext](implementation/download_fulltext.md) | Version downloads, source filtering, checkpoints and evidence needed for a detailed audit. |
| [Semantic Scholar Reference Crawl](implementation/references_crawler.ipynb) | How reference lists are checked, stored, and analyzed. |
| [Data Statistics](analysis/data_statistics.ipynb) | Paper and version counts, retained files, storage, and reference coverage. |
| [Performance Benchmarking](analysis/performance.ipynb) | Wall time, sampled RAM and disk use, and measurement limits. |
| [Discussion and Conclusion](analysis/discussion.ipynb) | Crawl results, challenges, and lessons for the next milestone. |
| [Appendix](supporting/appendix.md) | Team assignments, arXiv ID ranges, and the corpus layout. |
