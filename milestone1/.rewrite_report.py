import json
from pathlib import Path


def write(name, content):
    Path(name).write_text(content.strip() + '\n', encoding='utf-8')


sections = [r'''
# Entry Discovery

Entry Discovery collects metadata and revision dates for the assigned arXiv IDs. `run_entry_discovery.py` prepares the worklist, runs `smart_discovery.py`, validates the result, and exports metadata for the source and reference crawlers.

## 1. Assigned IDs and Batch Queries

`prepare_group.py` reads `team_ranges.json`, expands each inclusive range using `generate_ids()`, and merges the results with `make_worklist()`. It removes duplicates while retaining ownership information.

| Member | Assigned range | IDs |
|---|---|---:|
| Minh Hằng | `2609.12834`–`2609.17833` | 5,000 |
| Trọng Nhân | `2608.9007`–`2608.14006` | 5,000 |
| Vinh Nguyên | `2601.18156`–`2601.23155` | 5,000 |
| Yến Vy | `2511.11709`–`2511.16708` | 5,000 |

The generated files are `data/input/group_ids.txt`, `id_ownership.csv`, and `group_summary.json`. Numeric suffixes are padded to the wider endpoint, so Trọng Nhân's range starts at `2608.09007` in the worklist.

### Why batch size 50?

The crawler sends up to 50 IDs in one arXiv API request through `id_list`. For 20,000 IDs:

$$N_{\text{metadata}}=\left\lceil\frac{20{,}000}{50}\right\rceil=400.$$

Batches of 20 would require 1,000 initial requests. Choosing 50 reduces that count by 60%, saving repeated HTTP overhead and pacing waits. Fifty is the maximum accepted by this crawler; it is an implementation choice, not a measured universal optimum. Retries and revision queries add requests beyond the initial 400.

| Setting | Entry workflow configuration |
|---|---|
| Metadata batch size | 50 for a new run; reuse the saved manifest value when resuming |
| Revision batch size | 50 |
| Request spacing | At least 3.5 seconds between request starts |
| Concurrent HTTP requests | 1 |
| Request timeout | 40 seconds |
| Initial fallback cooldown | 120 seconds |

These are the settings used by `run_entry_discovery.py`. Calling `smart_discovery.py` directly has different defaults: batches of 20 and an eight-second delay.
''', r'''
## 2. Metadata and Version Discovery

The crawler reads `group_ids.txt`, reuses valid metadata checkpoints, and requests only missing IDs from `https://export.arxiv.org/api/query`. `parse_metadata()` parses the Atom XML response using `xml.etree.ElementTree`.

The latest entry ID includes a version suffix. For example, `2511.11735v3` gives `latest_version = 3` and the list `2511.11735v1`, `2511.11735v2`, `2511.11735v3`.

Revision discovery runs after the metadata phase:

1. Reuse `latest_updated` as the date of the latest version when `latest_version >= 2`.
2. Collect uncached intermediate version IDs across all papers.
3. Group IDs by version number, then query each group in batches of up to 50. This avoids placing multiple versions of the same paper in one request and reduces small, fragmented requests.
4. Read each returned entry's `updated` date and save it in `revised_dates_cache.json`.

`attach_revised_dates()` returns dates ordered from `v2` to `vN`. A paper with only `v1` receives `[]`; if any required date is missing, the field is `null`.

| Metadata field | Meaning |
|---|---|
| `arxiv_id`, `title`, `authors`, `abstract` | Paper identity and descriptive metadata |
| `submission_date` | Initial submission date from `published` |
| `latest_updated` | Latest version's `updated` date |
| `latest_version`, `versions` | Latest version number and full version-ID list |
| `revised_dates` | Ordered revision dates, `[]`, or `null` |
| `venue` | `journal_ref`, or `null` when absent |
| `status` | `found` for successfully parsed paper metadata |
''', r'''
## 3. HTTP 429 and Retry Handling

On HTTP 429, `ArxivClient.fetch()` raises `RateLimitError`. The crawler keeps the task pending and retries the same batch after cooldown.

- **Valid `Retry-After`:** Accept seconds or an HTTP date and wait at least that duration and the configured base request delay. The 1,800-second fallback cap does not shorten a valid server-requested wait.
- **Missing or invalid header:** Wait 120, 240, 480 seconds, and so on for consecutive 429 responses, capped at 1,800 seconds. A successful request resets the consecutive-429 counter.
- **Adaptive pacing:** After each 429, increase spacing by a factor of 1.5, with a minimum of five seconds and a cap of 30 seconds. After 20 consecutive successes, reduce increased spacing by 10%, down to the configured base delay.
- **Restart recovery:** Save the deadline, consecutive-429 count, and increased spacing in `rate_limit_until_utc.json`. A restart resumes the remaining cooldown.

By default, 429 retries continue after waiting. `--no-wait-cooldown` exits instead; `--max-consecutive-429` sets an optional stopping threshold. When the pipeline supplies `SharedCooldown`, metadata and source clients share the cooldown deadline.

Network failures and HTTP 5xx use a separate policy: two HTTP-client retries with waits of two and four seconds, while request pacing still applies. Other HTTP 4xx responses stop the crawler with `permanent_http_error`. Unresolved tasks remain available for recovery rounds; the default stops after five consecutive rounds without progress.

Missing IDs in an API response remain pending rather than being declared nonexistent. Partial metadata and returned revision dates are saved. Metadata XML parsing errors are logged for recovery; an uncaught error still ends the session with its collected outputs preserved. This module does not explicitly classify withdrawn papers.
''', r'''
## 4. Checkpoints and Handoff

Discovery files are stored under `data/output/discovery/`.

| File | Purpose |
|---|---|
| `checkpoint_manifest.json` | SHA-256 of the ordered ID list, ID count, and metadata batch size |
| `batches/batch_XXXXX.json` | Complete metadata batches |
| `partial_batches/` | Metadata returned for incomplete batches |
| `revised_dates_cache.json` | Version ID to update-date mapping |
| `discovered_papers_with_revised_dates.json` | Metadata enriched with revision dates |
| `crawl_queue.json` | Per-paper completion state and missing versions |
| `crawl_attempts.json`, `crawl_errors.json`, `crawl_errors.jsonl` | Attempt counts, current errors, and error history |
| `rate_limit_until_utc.json` | Active cooldown and adaptive pacing state |
| `smart_summary.json` | Current completion totals and stop reason |
| `benchmark_sessions.jsonl` | Request, retry, cooldown, and timing metrics per session |

The manifest prevents reuse with a different ID list, order, or metadata batch size. Valid checkpoints and cached revision dates are reused without repeating completed requests.

`prepare_papers_handoff.py` exports `data/output/papers/<YYMM-NNNNN>/metadata.json`, creates `v1` through `vN` folders, and writes `data/input/papers_index.json`. Source files and references are populated by later modules.
''', r'''
## 5. Recorded Results

The completed session recorded on 23 November 2026 in `benchmark_sessions.jsonl` reports:

| Metric | Value |
|---|---:|
| IDs / new metadata records | 20,000 |
| Initial metadata batches at size 50 | 400 |
| Latest-version dates reused | 6,056 |
| Additional revision dates retrieved | 2,140 |
| HTTP requests, including retries | 457 |
| HTTP 429 responses | 1 |
| Cooldown time | 120.005 seconds |
| Wall time | 1,960.494 seconds, about 32.7 minutes |
| Pending papers at completion | 0 |

The failed-task counter recorded one recovered event, not a permanently missing paper. Later sessions reused checkpoints and ended with `pipeline_stopped` or `discovery_error`; their runtimes do not measure a fresh crawl. These results cover metadata and revision discovery, not source-download or reference completeness.
''']

path = Path('entry_discovery.ipynb')
notebook = json.loads(path.read_text(encoding='utf-8'))
notebook['cells'] = [
    {'cell_type': 'markdown', 'metadata': {}, 'source': (section.strip() + '\n').splitlines(keepends=True)}
    for section in sections
]
path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

write('implementation.md', r'''
# Implementation Process

## 1. Entry Discovery

`run_entry_discovery.py` prepares the ID list, runs `smart_discovery.py`, validates results, and exports metadata. The detailed workflow is documented in [Entry Discovery](./entry_discovery.ipynb).

1. `prepare_group.py` expands the four assigned ranges, deduplicates IDs, and saves the worklist and ownership mapping under `data/input/`.
2. The crawler requests metadata in batches of 50, reusing valid checkpoints and saving partial responses.
3. The latest version suffix determines the list `v1` through `vN`. The crawler reuses `latest_updated` for `vN`, then pools uncached intermediate versions across all papers into batches of up to 50, grouped by version number.
4. `attach_revised_dates()` assembles ordered revision dates. A single-version paper receives `[]`; an incomplete history receives `null`.
5. `prepare_papers_handoff.py` writes per-paper metadata, version folders, and `data/input/papers_index.json`.

### Batch Size and Error Handling

For 20,000 IDs, batches of 50 require 400 initial metadata requests, compared with 1,000 for batches of 20: a 60% reduction before retries. This saves repeated HTTP overhead and pacing waits. Fifty is the maximum accepted by the crawler; the logs do not establish a universal optimum.

Entry Discovery sends one request at a time, with a base spacing of 3.5 seconds between request starts and a 40-second timeout.

| Condition | Behavior |
|---|---|
| HTTP 429 with valid `Retry-After` | Accept seconds or an HTTP date; wait at least the server duration and configured base delay, then retry the same task. |
| HTTP 429 without a valid header | Wait 120, 240, 480 seconds, and so on for consecutive failures, capped at 1,800 seconds. |
| Repeated throttling | Increase request spacing by 1.5 times, to at least five seconds and at most 30 seconds. After 20 successes, reduce increased spacing by 10%, down to the base delay. |
| Network errors or HTTP 5xx | Retry twice at the HTTP-client level, waiting two then four seconds; pacing still applies. |
| Other HTTP 4xx | Stop with `permanent_http_error` and preserve completed work. |
| Missing IDs or revision dates | Save returned records and leave missing work pending for recovery rounds. |

`rate_limit_until_utc.json` persists cooldown and increased spacing across restarts. Recovery stops after five consecutive rounds without progress by default. With `SharedCooldown`, metadata and source clients share the arXiv cooldown deadline. These retry settings belong to Entry Discovery; other modules have separate policies.

## 2. Source Download and Extraction

The downloader reads `papers_index.json` and fetches each version from `export.arxiv.org/src/{id}v{n}`, with `/e-print/` as a fallback. It detects tar, gzip, ZIP, standalone text, and PDF payloads before extraction.

The extractor keeps `.tex` and `.bib` files. It also retains `.bbl` when a LaTeX project has neither `.bib` files nor inline `\bibitem` entries, preserving its only bibliography. PDF-only and unavailable sources receive `no_tex_source`; extraction failures receive an error status.

Per-version results and aggregate measurements are saved in `data/output/papers_download_meta/download_status.json` and `download_summary.json`. Download concurrency and timing are configured independently from Entry Discovery.

## 3. Reference Crawling

The Semantic Scholar client retrieves reference metadata and maps available external arXiv identifiers. It checks returned counts against `referenceCount` and uses pagination when verification requires it.

Each publication receives a `references.json` record with references, counts, version applicability, status, and completeness verification. Missing Semantic Scholar records and empty reference lists are recorded separately.

Defaults are batches of 200, a one-second request interval, and a 120-second timeout. HTTP 429 retries wait for the greater of five seconds and a valid `Retry-After`, with up to eight retries. Network and server errors have a separate three-retry budget with 4, 8, and 16-second backoff.

## 4. Output Layout

```text
data/
├── input/
│   ├── group_ids.txt
│   ├── id_ownership.csv
│   ├── group_summary.json
│   └── papers_index.json
└── output/
    ├── discovery/
    │   ├── batches/
    │   ├── partial_batches/
    │   ├── revised_dates_cache.json
    │   ├── discovered_papers_with_revised_dates.json
    │   ├── crawl_queue.json
    │   ├── smart_summary.json
    │   └── benchmark_sessions.jsonl
    ├── papers/
    │   └── <YYMM-NNNNN>/
    │       ├── metadata.json
    │       ├── references.json
    │       └── v1/
    └── papers_download_meta/
        ├── download_status.json
        └── download_summary.json
```
''')

write('discussion.md', '''
# Discussion and Limitations

## Recorded Entry Discovery Results

The completed session recorded on 23 November 2026 processed 20,000 IDs with no pending papers. Its benchmark reports 457 HTTP requests, 6,056 latest-version dates reused, and 2,140 additional revision dates retrieved. One HTTP 429 caused about 120 seconds of cooldown. Total wall time was 1,960.494 seconds, or about 32.7 minutes.

The failed-task event was recovered; it does not represent a permanently missing paper. These measurements cover Entry Discovery and do not establish source-download or citation coverage. Later sessions reused checkpoints and ended with `pipeline_stopped` or `discovery_error`; their short runtimes are not fresh-crawl benchmarks.

## Design Choices

Batches of 50 reduce initial metadata requests from 1,000 to 400 compared with batches of 20. Reusing the latest update date and pooling intermediate versions reduce additional requests. The logs show request counts but do not isolate the runtime effect of batch size alone.

After HTTP 429, the crawler waits and retries the same task, increases request spacing, and saves the cooldown deadline across restarts. Checkpoints and the revision cache preserve completed work.

## Limitations and Next Steps

- An ID missing from an API response remains pending; absence alone does not prove that the paper does not exist.
- Entry Discovery does not explicitly classify withdrawn papers. The downloader handles source availability separately.
- Revision dates describe the crawl-time snapshot; later arXiv updates can change version counts.
- PDF-only submissions provide no LaTeX source, so metadata discovery success differs from source availability.
- Semantic Scholar may lack papers or external arXiv identifiers. Reference coverage must account for lookup and completeness status.

For the next milestone, use the exported metadata and version folders, retain missing-source statuses, and resolve pending or incomplete records before calculating final dataset statistics.
''')

write('data_sources_tools.md', '''
# Data Sources and Tools

| Component | Source | Main tools | Output |
|---|---|---|---|
| Entry Discovery | arXiv Atom API, `https://export.arxiv.org/api/query` | `urllib.request`, `xml.etree.ElementTree` | Metadata and revision dates |
| Source Download | `https://export.arxiv.org/src/{id}v{n}`, with `/e-print/` fallback | `requests`, `tarfile`, `gzip`, `zipfile` | Extracted sources and download status |
| Reference Crawling | Semantic Scholar Graph API | `requests`, JSON validation and pagination | Per-paper `references.json` |

`json` and `pathlib` manage local records; `hashlib` verifies checkpoint identity. Entry Discovery uses the Python standard library for requests and XML parsing.

The [Entry Discovery report](./entry_discovery.ipynb) describes batch size 50, global revision batching, checkpoints, and HTTP 429 recovery. Timing and retry settings are component-specific; see [Implementation Process](./implementation.md).
''')

write('appendix.md', '''
# Appendix

## Assigned ID Ranges

The ranges in `src/entry_discovery/team_ranges.json` include both endpoints.

| Member | Start | End | IDs |
|---|---|---|---:|
| Minh Hằng | `2609.12834` | `2609.17833` | 5,000 |
| Trọng Nhân | `2608.9007` | `2608.14006` | 5,000 |
| Vinh Nguyên | `2601.18156` | `2601.23155` | 5,000 |
| Yến Vy | `2511.11709` | `2511.16708` | 5,000 |
| Total | | | 20,000 |

`generate_ids()` pads numeric suffixes to the wider endpoint, so the second range starts at `2608.09007` in the worklist. `prepare_group.py` sorts and deduplicates the merged IDs while retaining all owners.

## Implementation and Evidence

Paths below are relative to the `Project_IntroData` project root.

| Purpose | File |
|---|---|
| Entry workflow and validation | `src/entry_discovery/run_entry_discovery.py` |
| Global revision queue and cooldown recovery | `src/entry_discovery/smart_discovery.py` |
| HTTP client, parser, and checkpoint validation | `src/entry_discovery/discovery.py` |
| Metadata and version-folder export | `src/entry_discovery/prepare_papers_handoff.py` |
| Worklist identity and batch size | `data/output/discovery/checkpoint_manifest.json` |
| Per-session request, retry, and timing measurements | `data/output/discovery/benchmark_sessions.jsonl` |
| Pending tasks and missing versions | `data/output/discovery/crawl_queue.json` |

[Discussion](./discussion.md) uses the completed 23 November 2026 benchmark entry. Runtime includes requests, pacing, retries, cooldown, and local processing. Session counters are separate from accumulated checkpoint totals.
''')

write('index.md', '''
# Milestone 1: Data Crawling

Milestone 1 collects metadata, source files, and references for 20,000 assigned arXiv IDs. Entry Discovery identifies versions; the downloader extracts source text; the reference crawler retrieves Semantic Scholar records for later parsing and citation matching.

| Stage | Main output | Report |
|---|---|---|
| Entry Discovery | Metadata, versions, revision dates, and checkpoints | [Entry Discovery](./entry_discovery.ipynb) |
| Source Download | Per-version source files and download status | [Implementation Process](./implementation.md) |
| Reference Crawling | References and completeness status | [Data Sources and Tools](./data_sources_tools.md) |
| Corpus Analysis | Paper and version statistics | [Data Statistics](./data_statistics.ipynb) |
| Evaluation | Recorded discovery results and limitations | [Discussion](./discussion.md) |
| Assignment and evidence | ID ranges and implementation files | [Appendix](./appendix.md) |

Entry Discovery uses batches of 50 and checkpoints to reduce repeated API calls. Source and reference availability are tracked separately from metadata discovery. [Performance Benchmarking](./performance.ipynb) has no recorded results yet; the completed discovery session is reported in Discussion.
''')
