# Data Sources & Tools

## 1. Scope

Milestone 2 starts with the arXiv source files collected in Milestone 1. It reads the retained TeX and bibliography files to recover document structure and citation metadata. The pipeline processes all available versions of one paper together, and the runner distributes papers across workers. [Pipeline Implementation](../implementation/pipeline.ipynb)

## 2. Data sources

| Input | Location in the source repository | How M2 uses it |
| --- | --- | --- |
| Versioned LaTeX sources | `data/milestone1/papers/<paper>/vN/` | Resolve the main TeX file and includes, merge the source, and recover headings and body segments. |
| Original bibliography sources | `.bib`, `.bbl`, and inline bibliography blocks in the same version's source | Recover entries and connect each bibliography record to the citing paper and version. |
| M1 paper and version inventory | `data/input/milestone1/papers_index.json` and M1 discovery or download records | Check the paper IDs and expected versions against the M2 reports. |

The integrated runner reads the M1 paper directory by default. When root selection remains ambiguous, Structure Parsing can fetch the original arXiv archive to look for `00README` directives. Use `--papers-dir` when working from another source snapshot. The M1 Semantic Scholar snapshots are also available for comparing the extracted bibliography with candidate references during M3 matching. [M1 Data Sources & Tools](../../milestone1/supporting/data_sources_tools.md) · [M2 Appendix](appendix.md)

## 3. Tools used

| Tool | Role in M2 |
| --- | --- |
| Python LaTeX scanner and parser | Resolve includes, read headings and record the source spans passed to cleanup. |
| Python bibliography parsers | Read structured BibTeX, compiled bibliographies and manually written entries. |
| `multiprocessing` | Run independent publication jobs in parallel. |
| `pathlib` and `json` | Organize artifacts by paper and version, write checkpoints, and stream JSONL records. |
| `zipfile` | Read archived cleaned trees in the standalone full-text deduplication stage. |
| `psutil` and `time.perf_counter()` | Sample memory and measure elapsed time in the integrated benchmark. |
| Jupyter Book and Plotly | Present the pipeline, saved tables and interactive charts in the report. |
