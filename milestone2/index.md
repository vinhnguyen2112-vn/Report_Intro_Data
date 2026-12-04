# Milestone 2 — LaTeX Parsing and Deduplication

Milestone 2 turns the source files from Milestone 1 into structured text and bibliography data. The pipeline gathers LaTeX files, builds an outline, normalizes text into nodes, and deduplicates references and full text across versions of each paper.

This is the outline for the report. The implementation pages identify what to explain and which artifacts support it. The analysis pages identify the tables and figures to produce once the team selects the outputs for the final report.

| Page | What to cover |
| --- | --- |
| [Pipeline Implementation](implementation/pipeline.ipynb) | Stage order, cleanup and reference steps, data handoffs, and run checks. |
| [Structure Parsing](implementation/structure_parsing.ipynb) | Main TeX file, included files, merged source, section outline and parser diagnostics. |
| [Cleanup and Normalization](implementation/cleanup_normalization.md) | How parsed structure becomes cleaned nodes for full-text deduplication. |
| [Reference Extraction and Deduplication](implementation/reference_processing.md) | Bibliography sources, duplicate rules, citation keys and quality checks. |
| [Full-Text Deduplication](implementation/fulltext_deduplication.md) | Shared text elements, per-version hierarchy and coverage. |
| [Data Statistics](analysis/data_statistics.md) | Coverage, deduplication and reference quality figures. |
| [Performance Benchmarking](analysis/performance.md) | Wall time, worker latency, memory, disk and resumed runs. |
| [Validation and Discussion](analysis/discussion.md) | What the team verified, known gaps and the Milestone 3 handoff. |
| [Input Artifacts](supporting/input_artifacts.md) | Files to collect, where they are written and how to choose a consistent run. |
