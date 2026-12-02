# Download Fulltext

Download Fulltext collects arXiv source packages by paper version and keeps the files needed for parsing in Milestone 2. Entry Discovery supplies the base arXiv IDs and their version lists.

## 1. Inputs and outputs

| Artifact | Role |
| --- | --- |
| `data/input/papers_index.json` | Maps each base arXiv ID to version labels such as `v1` and `v2`. It is the input for a standalone downloader run. |
| `data/output/papers/<paper-folder>/vN/` | Entry Discovery prepares these directories. The downloader writes retained source files into the corresponding version directory. |
| `data/output/papers_download_meta/download_status.json` | Paper status and the status, source type, file counts, retained paths and byte counts for each version. |
| `data/output/papers_download_meta/download_summary.json` | Aggregate counts for papers, versions, retained files and storage, along with run timing. |

In the integrated run, `src/run_m1.py` sends papers to the downloader as Entry Discovery publishes their version lists and prepares their folders. See [Entry Discovery](entry_discovery.ipynb) for the handoff.

## 2. Download and extraction

1. **Request the version.** `src/downloader/client.py` requests the versioned ID from the arXiv source endpoint. The runner uses separate worker pools for HTTP downloads and extraction. The HTTP client paces requests across its workers and shares a cooldown deadline with Entry Discovery in the integrated run.
2. **Identify the payload.** `extractor.py` checks for PDF, ZIP and gzip, then tries TAR or checks whether the payload is a standalone TeX or BibTeX file. HTTP 404 has its own source type. Recognized standalone TeX and BibTeX are saved as `main.tex` and `refs.bib` respectively.
3. **Keep the source text.** The archive filter checks extensions case-insensitively and keeps usable `.tex` and `.bib` files. It saves a usable `.bbl` when the archive has retained TeX with neither a retained `.bib` nor an active inline `\bibitem`. Images and unrecognized file extensions are skipped. An archived `.ltx` falls outside the extension filter.
4. **Record the result.** `pipeline.py` combines version results into a paper record. The runner periodically saves the checkpoint and writes the final summary. A later run can reuse handled versions. The final audit attempts to recover missing or retryable versions unless it is skipped or the run stops.

## 3. How outcomes are counted

| Paper status | Rule |
| --- | --- |
| `success` | Every expected version has a handled outcome and at least one version retained usable TeX or BibTeX. A version with only a usable `.bib` can qualify. |
| `no_tex_source` | Every expected version has a handled outcome and none retained usable TeX or BibTeX. PDF-only and HTTP 404 can contribute to this outcome. |
| `error` | At least one expected version is missing or its result is an error. |

The November 29 summary records **20,000 processed papers and 28,300 versions**. It reports **18,862 papers with usable TeX or BibTeX**, **1,138 papers without usable source**, and **zero failed papers**. There were **124,296 retained files**, including 100,658 TeX, 21,050 BibTeX and 2,588 compiled bibliography files. [Download summary](../../data/milestone1/downloader/download_summary.json) · [Data Statistics and figures](../analysis/data_statistics.ipynb)

## 4. Run Download Fulltext by itself

From the `Project_IntroData` repository root, prepare the index and version directories with Entry Discovery, then run the downloader.

```powershell
python src/entry_discovery/run_entry_discovery.py
python -m src.downloader
```

Use `python -m src.downloader --help` to see options for the index path, output directory and workers. The integrated entry point is documented in [Pipeline Implementation](implementation.ipynb).

## 5. Evidence still needed

The implementation is documented from the source code. The saved `download_summary.json` supports the aggregate results above. The report copy named `download_status .json` fails JSON parsing, so the per-version outcomes and retained paths cannot yet be checked against it.

| Priority | What to send | What it supports |
| --- | --- | --- |
| Required for the detailed audit | The original, valid `data/output/papers_download_meta/download_status.json` from the **November 29 M1 run**, or a verified export of its complete paper and version records. | Reconcile 20,000 papers and 28,300 versions with the summary. Trace specific PDF-only or HTTP 404 results and confirm the files kept for individual versions. |
| Helpful for a worked example | One small paper-version example showing the input archive file list and the files actually retained. Include its arXiv ID and version. | Show which files the filter kept and, if applicable, why the downloader retained a `.bbl`. |
| Optional timing evidence | The original downloader terminal log or request-timing export, if it was captured. | Explain how much time went to fetching, retries or extraction. The saved summary gives total wall time. |

Place the valid status export under `Report_Intro_Data/data/milestone1/downloader/` as `download_status.json`. If the original run file is unavailable, record the date and scope of any replacement run so its detailed records can be compared with its own summary.
