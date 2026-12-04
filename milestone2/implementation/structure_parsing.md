# Structure Parsing

Structure parsing transforms each paper version's raw LaTeX source directory from Milestone 1 into a merged source stream (`merged.tex`) and a raw document/heading outline (`outline.json`). This page documents the architecture, data contracts, multi-file gathering logic, and outline tree construction implemented under `src/m2/parsing/` on the `refactor/modularize-src` codebase. Corpus-level parse rates and runtime benchmarks are reported separately in [Data Statistics](../analysis/data_statistics.md) and [Performance Benchmarking](../analysis/performance.md).

## 1. Module Ownership

| Module | Responsibility |
| :--- | :--- |
| `src/m2/parsing/runner.py` | Entry points for standalone execution (`run`), integrated per-publication fast path (`parse_publication_fast`), per-version commit (`process_and_commit_version`), and Pass 2 triggering on `ambiguous_root`. |
| `src/m2/parsing/scanner.py` | Non-executing lexical LaTeX scanner (`iter_commands`, `scan_errors`), comment/math/raw-environment skipping, literal `\iftrue`/`\iffalse` unfolding, and `_SourceText` file-seam isolation. |
| `src/m2/parsing/root_selection.py` | Root disambiguation mixin (`RootSelectionMixin`): auxiliary class/filename filters, parent-child include filtering, conditional `\documentclass` fallback, and `metadata.json` title-similarity matching. |
| `src/m2/parsing/resolve_ambiguous.py` | Pass 2 fallback (`resolve_ambiguous_versions`): fetches the raw arXiv archive in RAM via `FastArxivClient`, parses `00README.json` / `00README.XXX` directives, and reparses with `forced_root`. |
| `src/m2/parsing/gather.py` | File indexing, containment checks, recursive compilation-path traversal (`_Gatherer.walk`), `source_map` / `compilation_path` emission, and structural macro/conditional diagnostics. |
| `src/m2/parsing/outline.py` | Document body detection, heading title normalization and alias tracking (`\refname`, `\bibname`), bibliography-region unioning (`_regions`), monotonic-stack heading tree construction (`build_outline`), and structural checks (`_check_structure`). |
| `src/m2/parsing/models.py` | Safe source decoding (`decode_source_bytes`), `Diagnostic`, `GatherResult`, `OutlineResult`, status-reason aggregation, and merged-to-source diagnostic mapping (`source_diagnostic`). |
| `src/m2/parsing/artifacts.py` | Code signature (`_code_signature`), input fingerprinting (`_fingerprint`), validated checkpoint reuse (`_reuse`), atomic writes (`_write_atomic`), and strict record validation (`_validate_record`, `load_outline`). |
| `src/m2/parsing/stats.py` & `telemetry.py` | Per-version stat row extraction (`version_stats.csv`), root-resolution classification, publication coverage rollups, and OS-level peak RSS reading. |
| `src/m2/publication.py` & `src/run_m2.py` | Worker orchestration (`process_publication`) invoking `parse_publication_fast()` and handing off in-memory `(merged_text, outline)` to Cleanup and Reference Extraction. |

## 2. Data Contract and Lineage

### Processing Grain and Downstream Consumers

- **Unit of processing (grain):** One **publication version** (`data/milestone1/papers/<pub>/vN/`), producing an immutable artifact pair under `data/milestone2/parsed_structure/<pub>/vN/`:
  - `merged.tex`: UTF-8 (no BOM, LF line endings) concatenation of all active source slices in compilation order, without mutating raw prose, math, or bibliography bytes.
  - `outline.json`: Schema v1 (`stage: "outline"`) metadata, flat node tree (`nodes`), raw body offsets (`body_segments`), `compilation_path`, `source_map`, `bibliography_regions`, `diagnostics`, `status_reasons`, `dependencies`, `source_hashes`, `input_fingerprint`, and `merged_sha256`.
  - If a publication directory contains no `vN` folders at all, `runner.py` writes a publication-level `publication.json` record with `status: "empty"` and `reason: "no_version_directories"`.
- **Downstream Consumer 1 — Cleanup and Normalization (`src/m2/cleanup_normalize/`):** Consumes `nodes`, `body_segments`, and `merged.tex` using exact Unicode character offsets (`body_segments[*].span`) to split paragraphs, sentences, block formulas, figures, tables, and lists. Crucially, `leaf_builder.py` verifies `merged_sha256` and enforces a **fail-closed quality gate**: only `ok` and `empty` outlines proceed to leaf extraction, whereas `partial` outlines are rejected so incomplete parses do not silently pollute the deduplicated corpus.
- **Downstream Consumer 2 — Reference Extraction (`src/m2/reference_pipeline/`):** Consumes `merged.tex` together with `bibliography_regions` (including `declared_bib_files` from `\bibliography` and `\addbibresource`) and raw `.bib`/`.bbl` files. Bibliography ranges therefore stay intact inside `merged.tex` even though they are excluded from the content tree and `body_segments`.

### Key Fields in `outline.json`

| Field | Contract |
| :--- | :--- |
| `nodes` | Flat pre-order list starting with `document` (`<pub>@v<N>#document`, `parent_id: null`) followed by `heading` nodes (`<pub>@v<N>#h000001`, ...) carrying `parent_id`, `order`, `heading_command`, `level`, `title_raw`, `short_title_raw`, `starred`, `appendix`, and `span`. |
| `body_segments` | Monotonic, non-overlapping `[start, end]` character spans into `merged.tex`, each attached to a `parent_id` in `nodes` and guaranteed disjoint from heading spans and `bibliography_regions`. |
| `compilation_path` | Ordered visitation records (`file_instance_id`, `source_file`, `parent_instance_id`, `include_command`, `include_source_span`), preserving repeated includes as distinct instances. |
| `source_map` | Contiguous partition of `merged.tex` mapping each `[merged_start, merged_end]` slice back to its exact `(source_file, file_instance_id, [source_start, source_end])`. |
| `bibliography_regions` | Sorted, disjoint union of bibliography commands, environments, and reference heading spans excluded from `nodes` and `body_segments`. |

## 3. Pipeline Architecture

```{mermaid}
flowchart TD
    vdir["Version directory vN/"] --> index["Index files & reject outside-version escapes (gather.py)"]
    index --> hastex{"Any .tex candidates?"}
    hastex -->|No| empty["Emit status = empty"]
    hastex -->|Yes| root["Select main document root (root_selection.py)"]
    root -->|"Missing root"| fail["Emit status = failed"]
    root -->|"Ambiguous after Pass 1"| pass2["Pass 2: inspect 00README in RAM archive (resolve_ambiguous.py)"]
    pass2 -->|"Unresolved"| fail
    pass2 -->|"Unique root"| walk
    root -->|"Unique root"| walk["Walk compilation path & emit merged.tex + source_map (gather.py)"]
    walk --> body["Scan merged.tex with source_boundaries (scanner.py, outline.py)"]
    body --> doc{"Active document start found?"}
    doc -->|No| fail
    doc -->|Yes| bib["Resolve heading aliases & union bibliography_regions"]
    bib --> stack["Build Document + Heading tree via monotonic stack & emit body_segments"]
    stack --> val["Check invariants (_validate_record) & commit atomically (artifacts.py)"]
```

## 4. Core Algorithms and Decision Rules

### 4.1 Non-Executing Lexical Scanner (`scanner.py`)

`scanner.py` deliberately avoids executing arbitrary TeX macros so parsing remains deterministic, safe, and fast:

- Skips `%` comments, raw environments (`verbatim`, `verbatim*`, `lstlisting`, `minted`, `comment`), `\verb`, and math regions (`$`, `$$`, `\(`, `\[`, and standard math environments) when scanning for structural commands.
- Unfolds only literal `\iftrue` (then-branch) and `\iffalse` (`\else`-branch). Other `\if...\fi` primitives (excluding non-conditionals such as `\iff`, `\ifthenelse`, `\ifdef`) are emitted as opaque `__conditional__` blocks without guessing which branch compiles.
- Wraps `merged.tex` in `_SourceText(text, source_boundaries)` during outline scanning so a `%` comment or control word at the end of an included child file terminates at the inclusion seam instead of merging with the returning parent stream.
- `decode_source_bytes()` (`models.py`) decodes UTF-8/UTF-8 BOM first, rejects UTF-16 BOMs and binary control bytes (`\x00-\x08`, `\x0e-\x1f`), and falls back to `cp1252` or `latin-1` with a non-completeness-affecting `fallback_source_encoding` warning.

### 4.2 Cascading Main-Document Selection (`root_selection.py`, `gather.py`, `resolve_ambiguous.py`)

When `.tex` candidates exist, the gatherer resolves the single compilation root from cheapest local evidence to external archive metadata:

1. **Direct `\documentclass` scan:** Collects `.tex` files with an active `\documentclass` before `\endinput` or `\end{document}`.
2. **Conditional fallback (`_find_conditional_roots`):** Only if zero direct roots exist, accepts candidates with an uncommented `\documentclass` inside a `__conditional__` block **and** a `\begin{document}` boundary (recorded with a `conditional_documentclass` warning). If still empty, parsing fails with `missing_root`.
3. **Local tie-breakers when multiple roots remain:**
   - Remove auxiliary document classes (`standalone`, `subfiles`).
   - Remove candidates included by another remaining candidate (`_referenced_child_roots()`).
   - Remove auxiliary root filenames (`rebuttal`, `response`, `author_response`, `review_response`, `cover_letter`, etc.).
4. **Metadata title matching (`_resolve_by_metadata` in `root_selection.py`):** If multiple roots still remain, loads `title` from the publication's `metadata.json` and extracts titles (`\title`, `\icmltitle`, `\aistatstitle`, `\titletop`, `\jtitle`) from **every** remaining candidate (following includes up to depth 2; aborting if any candidate has no extractable title so no valid root is discarded blindly). Normalized titles are scored by $0.55 \times \text{SequenceMatcher} + 0.45 \times \text{Jaccard}$:
   ```python
   # _METADATA_TITLE_MIN_SCORE = 0.85, _METADATA_TITLE_MIN_MARGIN = 0.15
   if (
       top1_score >= _METADATA_TITLE_MIN_SCORE
       and ((top1_score - top2_score) >= _METADATA_TITLE_MIN_MARGIN or others_are_supplements)
   ):
       skipped = [p for p in remaining if p != top1_path]
       return top1_path, skipped, top1_score, top2_score
   ```
   Here `others_are_supplements` permits an exact title match (`top1_norm == meta_norm`) to win even with a narrow margin when every competing candidate's title begins with a supplement prefix (e.g., `supplementary material`, `appendix`).
5. **Pass 2 `00README` resolution (`resolve_ambiguous.py`):** If Pass 1 still reports `ambiguous_root`, `runner.py` invokes `resolve_ambiguous_versions()`, which fetches the raw arXiv archive into RAM via `FastArxivClient`, extracts `00README.json` or `00README.XXX` without touching the M1 source directory on disk, parses `toplevel` and `ignore` directives, and reparses with `forced_root` (`resolved_root_by_readme`) whenever a unique root is identified.

### 4.3 Multi-File Gathering and Provenance (`gather.py`)

Starting from the selected root, `_Gatherer.walk()` recursively expands literal file-inclusion commands in compilation order:

- **Supported commands:** `\input` (braced or unbraced), `\include` (honoring a literal `\includeonly{...}` in the root preamble), `\subfile` / `\subfileinclude`, and two-argument imports (`\import`, `\subimport`, `\includefrom`, `\subincludefrom`).
- **Path resolution & containment:** Resolves relative to `root_directory` (or `import_dir` / `path.parent` for import and subfile commands), appends `.tex` automatically when omitted, falls back to a unique case-insensitive match (`case_insensitive_include`, non-fatal), and rejects absolute paths, `..` escapes (`outside_version_path`), or multi-file case collisions (`ambiguous_include_case`).
- **Subfile body stripping:** For `\subfile` inclusions or child files declaring `standalone`/`subfiles`, strips the child's preamble and epilogue so only content inside `\begin{document}...\end{document}` enters the parent stream.
- **Cycle, stop, and macro guards:** Tracks the active recursion stack (`include_cycle`), reports `missing_include`, skips `.bib` includes (`non_tex_include`, non-fatal), terminates a child at `\endinput`, and stops document traversal at `\end{document}` outside subfiles. Macro and environment definitions (`\newcommand`, `\def`, `\let`, `\newenvironment`, etc.) are tracked transitively: invoking a macro/environment or opaque conditional that references structural commands or redefines a structural primitive emits `unresolved_path_macro`, `unsupported_heading_macro`, or `unresolved_conditional` and retains the text raw.

```python
# Emit parent slice up to the include command, recurse into child, then advance cursor
self.append(path, instance, cursor, command.start)
self.walk(
    child, instance, command,
    import_dir=child_import_dir,
    subfile_mode=(command.name in _SUBFILE_COMMANDS),
)
cursor = command.end
```

Every `append()` call records an aligned `source_map` entry, ensuring that files in the version directory outside the reachable compilation path never enter `merged.tex`.

### 4.4 Outline Tree Construction and Bibliography Exclusion (`outline.py`)

`build_outline()` locates the active `\begin{document}...\end{document}` body in `merged.tex` (missing `\begin{document}` fails the version; missing `\end{document}` records `malformed_latex` and retains text through EOF), initializes the `document` root node, and runs two passes over the scanned command stream:

1. **Title alias resolution & bibliography unioning (`_resolve_heading_titles`, `_regions`):**
   - Tracks `\refname` (default `"references"`) and `\bibname` (default `"bibliography"`) and literal redefinitions; strips allowlisted formatting wrappers (`\textbf`, `\emph`, font switches, `\label{...}`) solely for title comparison without mutating `title_raw`.
   - Collects three types of bibliography intervals and merges overlapping spans into sorted disjoint `bibliography_regions`:
     - **Commands:** `\bibliography`, `\addbibresource`, `\printbibliography`, `\bibliographystyle` (recording `declared_bib_files`).
     - **Environments:** `thebibliography`, `bibdiv`, `biblist`, `biblist*` (matching nesting depth; unclosed environments add `ambiguous_bibliography_boundary`).
     - **Headings:** Headings matching `REFERENCE_TITLES` (`references`, `bibliography`, `works cited`, `literature cited`, etc.), spanning until `\appendix`, a heading of level $\le$ its own, or a recognized `POST_REFERENCE_TITLES` heading (`acknowledgements`, `acknowledgments`, `appendix`, `appendices`).
2. **Monotonic-stack hierarchy (`build_outline`):**
   - Assigns fixed levels via `HEADING_LEVELS`: `part` (0), `chapter` (1), `section` (2), `subsection` (3), `subsubsection` (4), `paragraph` (5), `subparagraph` (6).
   - Preserves starred headings such as `\section*{Acknowledgements}` (`starred: true`). On `\appendix`, resets the stack to `[root]` and sets `appendix: true` on all subsequent headings.
   - `emit_body()` automatically subtracts every `bibliography_regions` interval so bibliography bytes never enter `body_segments`.

```python
if region is not None:
    # A references heading closes the previous section without becoming a tree node.
    if command.name in HEADING_LEVELS and title in REFERENCE_TITLES:
        emit_body(stack[-1]["node_id"], cursor, command.start)
        while len(stack) > 1 and stack[-1]["level"] >= HEADING_LEVELS[command.name]:
            stack.pop()
        cursor = command.end
    continue

emit_body(stack[-1]["node_id"], cursor, command.start)
level = HEADING_LEVELS[command.name]
while len(stack) > 1 and stack[-1]["level"] >= level:
    stack.pop()
node = {
    "node_id": f"{gathered.publication_key}@v{gathered.version}#h{order:06d}",
    "kind": "heading", "parent_id": stack[-1]["node_id"],
    "order": order, "heading_command": command.name, "level": level,
    "title_raw": command.arg, "starred": command.starred, "appendix": appendix,
    "span": [command.start, command.end],
}
result.nodes.append(node)
stack.append(node)
```

Because the stack pops until `stack[-1]["level"] < level`, skipped heading levels (for example, a `\paragraph` placed directly inside a `\section`) automatically attach to the nearest active ancestor.

## 5. Reliability, Idempotency, and Diagnostic Semantics

### Version Status Taxonomy

| `status` | Meaning at the Outline Stage | Downstream Cleanup Gate |
| :--- | :--- | :--- |
| `ok` | Root selected, compilation path gathered, and outline built with no completeness-affecting diagnostics. | Accepted for leaf extraction (`cleanup_leaves.transform`). |
| `partial` | Outline retained from available source, but at least one diagnostic has `affects_completeness: true`. | Rejected by `cleanup_leaves` (`Non-empty error status: partial`) to keep downstream full-text tables strict. |
| `empty` | Version directory contains no `.tex` candidates (zero nodes, zero body segments). | Recorded as an empty version in coverage tables. |
| `failed` | No outline could be constructed (e.g., `missing_root`, unresolved `ambiguous_root`, or no active `\begin{document}`). | Skipped by cleanup and logged under `PARSE_FAILED`. |

### Diagnostic Categories (`affects_completeness`)

- **Completeness-affecting (`partial` / `failed`):** `missing_root`, `ambiguous_root`, `missing_include`, `include_cycle`, `outside_version_path`, `ambiguous_include_case`, `invalid_source_encoding`, `source_read_error`, `unresolved_path_macro`, `unsupported_heading_macro`, `unresolved_conditional`, `ambiguous_reference_heading`, `ambiguous_bibliography_boundary`, `malformed_latex`, `source_changed_during_parse`.
- **Informational / non-degrading (`affects_completeness: false`, keeps `ok`):** `filtered_auxiliary_root`, `resolved_root_by_metadata`, `resolved_root_by_readme`, `conditional_documentclass`, `case_insensitive_include`, `includeonly_excluded`, `non_tex_include`, `fallback_source_encoding`.

### Integrity and Resume Guarantees (`artifacts.py` & `runner.py`)

- **Pre-commit invariant validation:** `_check_structure()` and `_validate_record()` verify before every write that `nodes` follow pre-order with every parent preceding its children, `source_map` covers `[0, len(merged_text)]` contiguously with matching slice lengths, `bibliography_regions` are sorted and non-overlapping, and `body_segments` never overlap headings or bibliography regions.
- **Deterministic resume (`_reuse`) & atomic writes:** Standalone runs compute `input_fingerprint` from `SCHEMA_VERSION`, a SHA-256 signature of all `src/m2/parsing/*.py` modules (`_code_signature()`), and SHA-256 digests of every `.tex` candidate and dependency. A cached `ok`/`empty` version is reused only when both `input_fingerprint` and `merged_sha256` match and `_validate_record()` passes. Files are committed via `os.fsync()` + `os.replace()` with retry for Windows locks (`WinError` 5/32/33); standalone commits also re-hash sources after parsing to flag mid-run mutations (`source_changed_during_parse`).
- **Integrated fast path (`parse_publication_fast`):** Inside `src/run_m2.py` workers, scratch artifacts skip redundant per-version summary/CSV writes and `fsync` overhead and hand off `(merged_text, outline)` in memory to Cleanup, falling back to `run(..., resolve_ambiguous=True)` only when a version fails Pass 1 with `ambiguous_root`.

## 6. Traceable Worked Example (`2511-11729/v1`)

The sample version `samples/data/milestone1/papers/2511-11729/v1/` contains a root manuscript (`sample-sigplan.tex`), ten modular files under `content/`, and `sample-base.bib`. Excerpt from `sample-sigplan.tex`:

```latex
\documentclass[sigplan,twocolumn,nonacm]{acmart}
...
\input{content/environ}
\begin{document}
...
\input{content/0-intro-1}
\input{content/1-moti}
...
\input{content/7-related}
\input{content/8-conclusion}
\bibliographystyle{ACM-Reference-Format}
\bibliography{sample-base}
\end{document}
```

1. **Root & Gathering:** `sample-sigplan.tex` is selected directly (`f000001`). `_Gatherer.walk()` expands all 10 `\input` targets in order (`f000002` `content/environ.tex` through `f000011` `content/8-conclusion.tex`), writing aligned slices to `source_map` (e.g., `merged_span: [6191, 22740]` $\leftrightarrow$ `content/0-intro-1.tex [0, 16549]`).
2. **Outline Tree (`samples/data/milestone2/parsed_structure/2511-11729/v1/outline.json`):**
   - `2511-11729@v1#document` (`kind: "document"`, `parent_id: null`, `span: [3413, 113148]`)
     - `2511-11729@v1#h000001` — `section` (level 2): `"Introduction"` (`parent_id: #document`)
     - `2511-11729@v1#h000002` — `section` (level 2): `"Background and Motivation"` (`parent_id: #document`)
       - `2511-11729@v1#h000003` — `subsection` (level 3): `"LLM inference and LLM finetune"` (`parent_id: #h000002`)
       - `2511-11729@v1#h000004` — `subsection` (level 3): `"Problems and Opportunities"` (`parent_id: #h000002`)
         - `2511-11729@v1#h000005` — `subsubsection` (level 4): `"Characterizing Decode Instances"` (`parent_id: #h000004`)
     - `2511-11729@v1#h000039` — `section` (level 2): `"Related Work"` (`parent_id: #document`)
       - `2511-11729@v1#h000040` — `paragraph` (level 5): `"Memory resource management."` (`parent_id: #h000039`, demonstrating skipped levels 3–4 attaching to the nearest ancestor)
3. **Bibliography Isolation:** `bibliography_regions` captures `\bibliographystyle` (`[113078, 113118]`) and `\bibliography{sample-base}` (`[113119, 113145]`, `declared_bib_files: ["sample-base"]`) so Reference Extraction can locate them while `body_segments` excludes both spans.
4. **Diagnostic Trace Example:** When a structural issue occurs (for instance, `2609-15191/v1` referencing an absent file or `2609-14626/v1` wrapping structural commands inside a non-literal `\if...\fi`), `outline.json` preserves the gathered outline with `status: "partial"` and emits a structured `PARSE_PARTIAL` record (`missing_include` / `unresolved_conditional`) with exact `source_file`, `line`, and `column` mapped through `source_map`.

## 7. Design Trade-offs, Non-Goals, and Verification

- **Static scanner vs. TeX compilation:** Avoiding TeX macro execution eliminates security risks, missing-package failures, and non-deterministic expansions at corpus scale. The deliberate trade-off is flagging dynamic path/heading macros and opaque conditionals as `partial` rather than guessing.
- **Explicit separation of outline vs. leaf construction:** Keeping `merged.tex` completely unmodified and emitting raw character spans decouples file-structure resolution from LaTeX cleanup, math normalization, sentence splitting, and cross-version deduplication (documented in [Cleanup and Normalization](cleanup_normalization.md) and [Full-Text Deduplication](fulltext_deduplication.md)).
- **Automated tests:** Root disambiguation (metadata similarity and `00README` Pass 2), include/cycle/encoding edge cases, bibliography exclusion, and heading hierarchy invariants are verified by `Project_IntroData/tests/test_parsing_root_resolution.py`, `test_parsing_merge_fixes.py`, `test_parsing_outline_references.py`, and `test_parsing_review_issues.py`.
