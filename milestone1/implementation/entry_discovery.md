# Entry Discovery

## 1. Goals and scope

Entry Discovery collects paper information (metadata) and version history from the arXiv API.

- Create a list of arXiv IDs from the assigned ranges, remove duplicate IDs, and keep member assignments.
- Collect titles, authors, abstracts, dates, venues when available, and the latest version.
- Identify the version list and collect missing revision dates.
- Save intermediate results so the process can resume; hand over metadata, version lists, and folders to the next stages.

The configured ranges contain **20,000 assigned IDs** in total, with **5,000 IDs** per member. Metadata is managed per paper; version lists are used to prepare data for the downloader.

## 2. Input and output

### 2.1. Input

The assigned ID ranges are stored in `src/m1/entry_discovery/team_ranges.json`. The `prepare_group.py` script generates IDs, removes duplicates, and creates three input files in `data/input/milestone1/`:

| File | Content |
|---|---|
| `group_ids.txt` | Unique arXiv IDs to query |
| `id_ownership.csv` | Member assignments for each ID |
| `group_summary.json` | ID counts and the SHA-256 hash of the list |

### 2.2. Output

The main output is `data/milestone1/discovery/discovered_papers_with_revised_dates.json`, containing metadata, the full version list, and revision dates for the papers found.

Each paper record contains `arxiv_id`, `title`, `authors`, `abstract`, `submission_date`, `latest_updated`, `venue`, `latest_version`, `versions`, `revised_dates`, and `status`. The `revised_dates` field is filled after revision history is collected. The `venue` field comes from arXiv's optional `journal_ref` field.

| Path | Role |
|---|---|
| `data/milestone1/discovery/batches/` | Complete metadata results saved for resuming later |
| `data/milestone1/discovery/partial_batches/` | Partially completed metadata results |
| `data/milestone1/discovery/checkpoint_manifest.json` | Input-list hash and metadata batch size |
| `data/milestone1/discovery/revised_dates_cache.json` | Mapping from version IDs to revision dates |
| `data/milestone1/discovery/crawl_queue.json` | Pending or completed papers |
| `data/milestone1/discovery/smart_summary.json` | Final counts and stop reason |
| `data/milestone1/discovery/benchmark_sessions.jsonl` | Runtime, request counts, retries, and waiting-time statistics for each run |
| `data/input/milestone1/papers_index.json` | Index mapping paper IDs to their versions |
| `data/milestone1/papers/<paper-id>/metadata.json` | Metadata exported for each paper |

In an integrated run, version folders and index entries are created when metadata batches are ready. The final handoff writes `metadata.json` after checking revision dates. In a standalone discovery run, the handoff creates version folders for the downloader.

## 3. Main processing flow

```{mermaid}
flowchart TD
    A["Assigned arXiv ID ranges"] --> B["Create the ID list, remove duplicates, and save assignments"]
    B --> C["Read saved results and collect missing metadata in batches"]
    C --> D["Identify version lists and reuse the latest update date"]
    D --> E["Collect versions with missing revision dates and query by version layer"]
    E --> F["Check completion and export handoff results"]
    F --> G["Per-paper metadata, index, and version folders"]
```

### 3.1. Prepare IDs and collect metadata

Read the ID ranges in `src/m1/entry_discovery/team_ranges.json`, include both ends of each range, generate individual IDs, and remove duplicates while keeping assignment information.

The crawler sends requests to `https://export.arxiv.org/api/query` using `id_list`. The API returns Atom XML; `parse_metadata()` in `discovery.py` reads this data.

1. Read IDs from `group_ids.txt` and split them into batches.
2. Reuse saved results (checkpoints) if they are valid.
3. Request missing metadata and save it in `batches/batch_XXXXX.json`.
4. Continue until all assigned IDs have been processed.

The 29 November discovery export contains **20,000 papers and 28,300 versions**. Checkpoints allow collected metadata and revision dates to be reused after a restart.

### 3.2. Why choose batch size 50?

For a new run, the Entry runner defaults to **50 IDs per metadata request** and **50 version IDs per revision-date request**. On resume, the runner checks the metadata batch size against the saved manifest. This is the largest batch size allowed by the code (1–50). Larger batches reduce the number of requests while keeping each request size limited.

| Batch size | Planned metadata requests for 20,000 IDs |
|---|---:|
| 20 | 1,000 |
| 50 | 400 |

Batch size 50 reduces the **planned metadata request count by 60%** compared with batch size 20. Total collection time also depends on revision-date requests, network latency, and rate limits.

Requests are sent sequentially, with an initial interval of **3.5 seconds** between request starts.

### 3.3. Identify versions and batch revision-date requests

The latest version is extracted from the arXiv entry ID using this expression:

```python
VERSIONED = re.compile(r'(\d{4}\.\d{4,5})v(\d+)$')
```

For example, `2511.11735v3` indicates three versions: `v1`, `v2`, and `v3`. The submission date corresponds to `v1`; `revised_dates` stores dates for `v2` through `vN`. A paper ending in `v3` creates three source download jobs, from `v1` to `v3`.

`smart_discovery.py` currently uses **Global Revision Batching**, which groups versions with missing revision dates across the whole dataset:

1. Collect metadata for all IDs.
2. Reuse `latest_updated` as the latest version's date.
3. Collect version IDs with missing revision dates across the whole dataset.
4. Group them by version layer (`v2`, `v3`, etc.) and query batches of up to 50 IDs.
5. Save each successful result to `revised_dates_cache.json`.

This avoids querying the latest version again and reduces small revision-date batches. Missing dates remain pending; the crawler does not invent dates.

### 3.4. Handle HTTP 429 and retries

HTTP 429 means the API has limited the request rate. The crawler saves the cooldown deadline, waits, and then **retries the same request**. Completed metadata and revision dates remain in checkpoints.

If the server returns `Retry-After`, the crawler uses that waiting time, but not less than the configured request interval. Otherwise, with the Entry runner defaults `--cooldown 120` and `--max-cooldown 1800`, consecutive 429 errors cause the following waits:

| Consecutive 429 errors | Waiting time without Retry-After |
|---:|---:|
| 1 | 120 seconds (2 minutes) |
| 2 | 240 seconds (4 minutes) |
| 3 | 480 seconds (8 minutes) |
| 4 | 960 seconds (16 minutes) |
| 5 or more | 1,800 seconds (30 minutes) |

Formula: `min(max_cooldown, cooldown × 2^(consecutive_429 - 1))`. The 1,800-second cap does not shorten a longer valid `Retry-After` returned by the server. A successful request resets the consecutive-429 counter to 0.

After each 429 error, the interval between requests increases by 50% (3.5 → 5.25 → 7.875 seconds), with a 5-second minimum and a maximum set by `--max-delay` (30 seconds by default). After 20 successful requests, the interval decreases by 10% toward the initial 3.5 seconds. Network errors and HTTP 5xx responses are retried up to **two additional times**, waiting 2 and 4 seconds; most other HTTP 4xx errors are not retried.

The crawler saves cooldown state in `rate_limit_until_utc.json`. The default `--max-consecutive-429 0` means there is no fixed stop limit based on the number of 429 errors.

## 4. Entry Discovery source files

| File | Role |
|---|---|
| `team_ranges.json` | Assigned arXiv ID ranges |
| `prepare_group.py` | Create the unique ID list and assignment mapping |
| `discovery.py` | API client, XML parsing, input checks, and checkpoint support |
| `smart_discovery.py` | Main crawler: metadata, dataset-wide revision dates, cooldown, and resume |
| `check_progress.py` | Check metadata checkpoints and count incomplete batches |
| `prepare_papers_handoff.py` | Export per-paper metadata, version folders, and the ID-to-versions index |
| `run_entry_discovery.py` | Run the three Entry Discovery stages and check results |
| `arxiv_cooldown.py` | Utility for sharing an arXiv cooldown deadline when a client uses it |

`smart_discovery.py` imports functions from `discovery.py`, so both files are required. `check_progress.py` **checks metadata batches only**, not whether all revision dates have been collected.

## 5. Run and check Entry Discovery

Run the following commands from the **repository root**.

**Run the full Entry Discovery workflow:**

```powershell
python src/m1/entry_discovery/run_entry_discovery.py
```

This command prepares the ID list, collects metadata and revision dates, checks completion, and then exports per-paper metadata and the version index.

**Set the first waiting time without Retry-After to 600 seconds:**

```powershell
python src/m1/entry_discovery/run_entry_discovery.py --cooldown 600 --max-cooldown 1800
```

Without `Retry-After`, consecutive 429 errors then cause waits of 600 → 1,200 → 1,800 seconds.

| Option | Runner default | Meaning |
|---|---:|---|
| `--batch-size` | 50 (or the saved checkpoint size) | IDs per metadata request |
| `--revision-batch-size` | 50 | Version IDs per revision-date request |
| `--delay` | 3.5 | Initial request interval (seconds) |
| `--cooldown` | 120 | First wait on 429 without Retry-After (seconds) |
| `--max-cooldown` | 1,800 | Maximum wait without Retry-After (seconds) |
| `--max-delay` | 30 | Maximum adjusted request interval (seconds) |
| `--max-consecutive-429` | 0 | A value of 0 means no fixed limit on the number of 429 errors |
| `--recovery-rounds` | 5 | Maximum consecutive recovery rounds with no progress |
| `--pass-number` | 1 | Benchmark run label (1 or 2) |

**Check metadata checkpoints:**

```powershell
python src/m1/entry_discovery/check_progress.py --ids-file data/input/milestone1/group_ids.txt --output data/milestone1/discovery --batch-size 50
```

Replace 50 with the **saved checkpoint batch size** if a previous run used a different value. To confirm overall completion, check `data/milestone1/discovery/smart_summary.json`: `pending_papers` should be `0` and `stopped_reason` should be `null`. The runner also checks version lists and revision dates before exporting results.

The 29 November Entry Discovery run found 20,000 papers, left no papers pending, and recorded 0 HTTP 429 responses on the metadata client. [Entry Discovery summary](../../data/milestone1/entry_discovery/smart_summary.json)
