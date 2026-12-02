# Data Sources & Tools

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
