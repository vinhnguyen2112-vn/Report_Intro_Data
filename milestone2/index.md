# Milestone 2 — LaTeX Parsing and Deduplication

Milestone 2 turns the source files from Milestone 1 into structured text and bibliography data. The pipeline gathers LaTeX files, builds an outline, normalizes text into nodes, and deduplicates references and full text across versions of each paper.

The implementation pages explain each stage and its outputs. Data Statistics, Performance Benchmarking and Discussion present results from the December runs with links to their source artifacts.

| Page | What to cover |
| --- | --- |
| [Data Sources and Tools](supporting/data_sources_tools.md) | M1 inputs and the tools used for processing and reporting. |
| [Pipeline Implementation](implementation/pipeline.ipynb) | The four stages, how they exchange data, and the integrated runner. |
| [Structure Parsing](implementation/structure_parsing.ipynb) | Main TeX file, included files, merged source, section outline and parser diagnostics. |
| [Cleanup and Normalization](implementation/cleanup_normalization.ipynb) | How parsed structure becomes cleaned nodes for full-text deduplication. |
| [Reference Extraction and Deduplication](implementation/reference_processing.ipynb) | Bibliography sources, duplicate rules, citation keys and quality checks. |
| [Full-Text Deduplication](implementation/dedup_fullText.ipynb) | Shared text elements, per-version hierarchy and coverage. |
| [Data Statistics](analysis/data_statistics.ipynb) | Coverage, deduplication and reference quality figures. |
| [Performance Benchmarking](analysis/performance.md) | Wall time, worker latency, memory, disk and resumed runs. |
| [Validation and Discussion](analysis/discussion.ipynb) | What the team verified, known gaps and the Milestone 3 handoff. |
| [Appendix](supporting/appendix.md) | Output layout, counting rules, and run evidence. |
