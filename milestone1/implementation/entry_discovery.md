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

The assigned ID ranges are stored in `src/entry_discovery/team_ranges.json`. The `prepare_group.py` script generates IDs, removes duplicates, and creates three input files in `data/input/`:

| File | Content |
|---|---|
| `group_ids.txt` | Unique arXiv IDs to query |
| `id_ownership.csv` | Member assignments for each ID |
| `group_summary.json` | ID counts and the SHA-256 hash of the list |

### 2.2. Output

The main output is `data/output/discovery/discovered_papers_with_revised_dates.json`, containing metadata, the full version list, and revision dates for the papers found.

Each paper record contains `arxiv_id`, `title`, `authors`, `abstract`, `submission_date`, `latest_updated`, `venue`, `latest_version`, `versions`, `revised_dates`, and `status`. The `revised_dates` field is filled after revision history is collected. The `venue` field comes from arXiv's optional `journal_ref` field.

| Path | Role |
|---|---|
| `data/output/discovery/batches/` | Complete metadata results saved for resuming later |
| `data/output/discovery/partial_batches/` | Partially completed metadata results |
| `data/output/discovery/checkpoint_manifest.json` | Input-list hash and metadata batch size |
| `data/output/discovery/revised_dates_cache.json` | Mapping from version IDs to revision dates |
| `data/output/discovery/crawl_queue.json` | Pending or completed papers |
| `data/output/discovery/smart_summary.json` | Final counts and stop reason |
| `data/output/discovery/benchmark_sessions.jsonl` | Runtime, request counts, retries, and waiting-time statistics for each run |
| `data/input/papers_index.json` | Index mapping paper IDs to their versions |
| `data/output/papers/<paper-id>/metadata.json` | Metadata exported for each paper |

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

Collected metadata and revision dates are saved for use when the process resumes. Missing dates remain pending; dates are not guessed.

When the API limits the request rate, the crawler saves the cooldown deadline and then retries the same request. In an integrated run, the index and version folders are updated as soon as metadata batches are ready; final metadata is written after checking revision dates.

Processing details, parameters, and run commands are provided in section **1. Entry Discovery** of [Pipeline Implementation](implementation.ipynb).
