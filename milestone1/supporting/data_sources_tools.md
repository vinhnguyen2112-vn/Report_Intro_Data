# Data Sources & Tools

## 1. Collection scope

Milestone 1 starts with **20,000 assigned arXiv IDs**, organised into four ranges of 5,000 IDs in `src/m1/entry_discovery/team_ranges.json`. Entry Discovery uses these IDs to retrieve paper metadata and version information. Each **base arXiv ID** identifies one paper. A suffix such as `v2` identifies a specific version of that paper. The downloader works with version IDs, while the reference crawler works with base IDs. [Assigned ID ranges](appendix.md)

## 2. Data sources

| Source | Data collected | Use in the project |
| --- | --- | --- |
| **arXiv metadata API** | Paper title, authors, abstract, submission date, and version information | Build the paper index and identify which versions to download. |
| **arXiv versioned source downloads** | LaTeX and bibliography files available for each version | Provide the inputs for document parsing and reference extraction in M2. |
| **Semantic Scholar Academic Graph API** | Outgoing references and metadata for cited works | Provide candidate references for matching against the BibTeX entries extracted in M2. |

## 2.1. arXiv metadata and revision dates

Entry discovery sends batches òf known  IDs the `id_list` parameter of the arXiv API at `https://export.arxiv.org/api/query`. The API returns Atom XML. The crawler reads the initial submission date from the paper entry and queries the exact version IDs for revision dates from `v2` onwards. It saves paper-level metadata in `metadata.json` and prepares `papers_index.json` to pass paper IDs and version IDs to the next steps. [arXiv API User's Manual](https://info.arxiv.org/help/api/user-manual.html)

## 2.2. arXiv source documents

The dowloader requests each version from `https://export.arxiv.org/src/<version_id>` and can use `e-print` on retries. It inspects the returned file or archive and saves usable `.tex` and `.bib` files. It also keeps a usable `.bbl` when the archive contains TeX and has neither a retained `.bib` nor an active inline `\bibitem`. PDF-only responses and HTTP 404 outcomes are tracked separately.  [Download Fulltext](../implementation/download_fulltext.md) · [arXiv programmatic access](https://info.arxiv.org/help/bulk_data.html)

## 2.3. Semantic Scholar reference metadata

The crawler retrieves reference metadata for each paper using the Semantic Scholar Academic Graph API. It submits base paper IDs as `ARXIV:<id>` to `POST/graph/v1/paper/batch`. To check whether the returned reference list may be incomplete, the crawler compares their length with the `referenceCount` field. When additional checking is needed, it can request pages from `GET /graph/v1/paper/{paper_id}/references`. It saves one `references.json` per citing paper. The file records the versions associated with that lookup. [Semantic Scholar Academic Graph API](https://api.semanticscholar.org/api-docs/)

Each saved reference can include its title, authors, publication year or date, venue, and identifiers. The crawler gets the cited arXiv ID from `externalIds.Arxiv` or, when available, from a DOI in the format `10.48550/arXiv.<id>`. References can still be stored with an empty arXiv ID. The project field `ref_submission_date` comes from Semantic Scholar's `publicationDate`. [Reference Crawl](../implementation/references_crawler.ipynb)

## 3. Tools used

| Tool | Role in M1 |
| --- | --- |
| `urllib.request` | Send batched metadata and version queries to the arXiv API |
| `xml.etree.ElementTree` | Parse Atom XML into paper metadata and revision dates |
| `requests` | Download source files and send requests to Semantic Scholar |    
| `tarfile`, `zipfile`, `zlib` | Read TAR and ZIP archives and decompress gzip payloads. |
| `json` and `pathlib` | Store crawl records and organise per-paper and per-version files. |
| `hashlib` | Check that saved discovery checkpoints match the input ID list. |
| `psutil` | Sample memory use during benchmarking. |
| Jupyter notebooks | Present the pipeline, data statistics, and performance analysis in the report. |

The crawlers pace requests and retry temporary failures. Saved crawl records and checkpoints allow interrupted runs to resume. The Semantic Scholar API key, when available, is read from the environment, for example through `S2_API_KEY`. [Pipeline Implementation](../implementation/implementation.ipynb) · [Performance Benchmarking](../analysis/performance.ipynb)

## 1. Entry Discovery
- **Source:** arXiv API (`https://export.arxiv.org/api/query`)
- Retrieves paper metadata and revision dates using known arXiv IDs.
- Uses sequential requests, rate limiting, retries, and checkpoints.

## 2. Full-Text Source Download
- **Source:** arXiv source endpoint (`https://export.arxiv.org/src/{id}v{n}`)
- Downloads source files for each arXiv version.
- Keeps `.tex` and `.bib` files and retains `.bbl` when it is the only bibliography source in a TeX archive.
- Handles PDF-only submissions and single-file sources.

## 3. Semantic Scholar Reference Crawl
- **Source:** Semantic Scholar Graph API
- Retrieves reference metadata and takes the arXiv ID from `externalIds.ArXiv` or an arXiv DOI when available.
- Applies rate limiting and retries.

## 4. Library Summary

| Library / Tool | Purpose |
|---|---|
| `urllib.request` | Query arXiv for metadata and revision dates |
| `requests` | Download arXiv sources and query Semantic Scholar |
| `xml.etree.ElementTree` | Parse arXiv API responses |
| `json`, `hashlib`, `pathlib` | Store metadata and manage checkpoints |
| `tarfile`, `zipfile`, `zlib` | Read TAR, ZIP and gzip source payloads |
| Semantic Scholar Graph API | Retrieve reference metadata |

The crawlers pace requests and retry temporary failures. Saved crawl records and checkpoints allow interrupted runs to resume. The Semantic Scholar API key, when available, is read from the environment, for example through `S2_API_KEY`. [Pipeline Implementation](../implementation/implementation.ipynb) · [Performance Benchmarking](../analysis/performance.ipynb)