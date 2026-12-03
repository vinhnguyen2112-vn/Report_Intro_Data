# Reference Extraction and Deduplication

## 1. Objective and inputs

This stage of Milestone 2 converts the bibliographies in a paper's LaTeX sources into structured BibTeX entries. It combines repeated references from the versions of each citing paper and records citation key changes for downstream processing. A cited work can therefore appear in the exports of several different citing papers.

The pipeline uses the merged TeX written by Structure Parsing and the original `.bib`, `.bbl` and included bibliography files from the same paper version. The citing paper's arXiv ID and version label identify the source of each entry.

| Input | Purpose |
| --- | --- |
| `parsed_structure/<paper>/vN/merged.tex` or `merge.tex` | Locate bibliography blocks, manual entries and citation commands. |
| `papers/<paper>/vN/` | Read original bibliography files for the corresponding version. |
| Citation keys collected from TeX | Select cited entries when an author supplies a larger BibTeX library. |

## 2. Extraction and normalization

`src/reference_pipeline/main.py` processes each version in the following order.

1. Look for a bibliography in the merged TeX. The extractor recognises structures such as `thebibliography`, `\bibitem`, CSL references and marked References or Bibliography sections.
2. Try bibliography files explicitly included by the TeX and resolved within the same version if the merged TeX yields zero parsed entries.
3. Try the original `.bib` files. The loader filters entries by the citation keys collected from TeX.
4. Try the version's `.bbl` files. The extractor reads the available bibliography structure and passes each entry to the same parser and normalizer.

The first source that yields parsed entries supplies the references for that version. This fallback keeps the source of each version traceable. It can leave entries from lower-priority sources unexamined when the selected source contains an incomplete list.

Large BibTeX libraries are scanned by entry. The loader can skip uncited entries before parsing their metadata, which reduces the work passed to deduplication. For an explicit `\nocite{*}`, the current code allows all entries when the files total at most 512 KiB and contain at most 500 entries. Larger libraries use the explicit citation keys and record a warning.

`reference_parser.py` reads named fields directly where the source provides them. For formatted entries, it uses evidence such as balanced braces, quote boundaries, `\newblock` markers and publication details to locate fields. `reference_normalizer.py` prepares normalized DOI, arXiv ID and title values for comparison. For entries whose field boundaries remain uncertain, the parser can preserve the source text in a note while leaving metadata fields empty.

## 3. Duplicate detection and citation keys

`processing/reference_deduplicator.py` groups references within one citing paper. For each comparison with an existing entry, it applies these rules.

| Available evidence | Merge condition |
| --- | --- |
| Both entries have a normalized DOI | The DOIs agree. |
| The DOI comparison is unavailable and both entries have a normalized arXiv ID | The arXiv IDs agree. |
| Neither identifier comparison applies | The normalized titles agree, and available years do not conflict. |
| Both titles are missing | The source text is identical after whitespace normalization, and available identifiers and years do not conflict. |

The first entry in a duplicate group supplies the canonical key. Later entries can fill missing metadata. Differences between populated fields are logged for review. An original key that maps to multiple canonical keys across versions is marked ambiguous and excluded from the flat replacement map.

For paper `2511.11729`, the output maps `sglang` to `NEURIPS2024_724be447` for the paper *SGLang: Efficient Execution of Structured Language Model Programs*. The key appears in the exported BibTeX and JSONL. The paper had **66 entries before deduplication** and **32 afterward**. The excerpt shows the key replacement.

```json
{
  "2511.11729": {
    "sglang": "NEURIPS2024_724be447"
  }
}
```

Paper `2601.18191` also illustrates why identifiers matter. `Gundlach:1999cu` and `Gundlach:2002sx` have the same title in the bibliography, but refer to different publications and carry different arXiv IDs. Both entries remain in the output.

## 4. Challenges and how they were handled

| Challenge | Case and handling |
| --- | --- |
| Author initials and punctuation can blur the title boundary. | For `Frolov:1999fv` in `2601.18191`, the quoted title follows the author. The output separates the title and author and retains the arXiv ID `gr-qc/9908046`. |
| A manual bibliography can have missing keys or a custom layout. | The parser recovered **six** entries from empty `\bibitem{}` keys in `2511.12137` and **25** entries from the CSL bibliography in `2511.16707`. The code generates a key for a recognized entry with a blank label. |
| A single `.bbl` can contain several reference styles. | In `2511.14972`, the file uses `\newblock` in entries for research papers, a film and organisational material. The export records *Ex machina* as a title with year 2014. Both versions yielded 135 entries each, which deduplication reduced to 135 for the paper. |
| Bibliography formatting can mix page numbers, years and article numbers. | In `2609.14635`, the `WZ` entry uses **495** as the volume, **2021** as the year and **124770** as the article locator. Publication cues help keep these pieces separate. |
| Some sources omit a title. | The `motho` entry in `2511.15001` provides authors and journal details. The export keeps *Am. J. Phys.* as the journal and leaves the title empty. |
| Some source files contain uncommon entry headers or text outside the bibliography. | The BibTeX reader can recognise supported header variants such as the quoted headers documented for `2608.11492`. The TeX extractor uses bibliography boundaries to keep author biographies out of the reference list. |

Field diagnostics are recorded before deduplication. `reference_field_errors.jsonl` identifies the paper, version, source and citation key, with a short source excerpt where available. Examples of diagnostics are missing titles, contributor names in the title, and years in the page field. A single reference can trigger several flags and can appear again in another version. The totals measure flagged occurrences.

## 5. Results for the reference export

The table uses the reference export generated on **2 December 2026 at 19:26:54 (UTC+7)**. Its paper and version totals come from `reference_output/reference_statistics.json`. The **855,980** retained entries also match the number of records in `bibtex.jsonl`.

| Metric | Count | Interpretation |
| --- | ---: | --- |
| Citing papers processed | 20,000 | Distinct papers in this export. |
| Versions examined | 28,196 | Versions in the M2 parsed input used for this export. |
| Papers with at least one extracted reference | 18,832 (94.16%) | Share of the 20,000 citing papers. |
| Papers with no extracted references | 1,168 (5.84%) | Zero entries across the checked versions. |
| Versions with no extracted references | 1,626 | Version-level outcome. |
| Parsed entries before deduplication | 1,209,312 | Sum of normalized entries across versions. |
| Entries after deduplication | 855,980 | Sum of the per-paper bibliography outputs. |
| Entries removed by deduplication | 353,332 (29.22%) | Difference divided by the before-dedup count. |
| Uncited entries skipped while scanning `.bib` files | 3,252,347 of 4,147,480 | Counted during source filtering, before deduplication. |

The zero-reference papers include **1,146** classified as `empty_merged_tex` and **22** as unclassified in this export. The pipeline also supports a `manual_references` group for papers with evidence of a handwritten bibliography and zero extracted entries. A zero count describes what the pipeline recovered from the checked sources.

The full-pipeline `dedup_summary.json` reports **855,981** unique reference entries. The table uses the reference export and its verified JSONL row count. The one-entry difference is open for reconciliation before the group combines the two reports.

## 6. Outputs, handoff and reproducibility

| Output | Use |
| --- | --- |
| `papers_with_ref/<paper>/references.bib` | Deduplicated bibliography with fields recovered from the source. |
| `cite_map.json` | Per-paper replacements for citation keys with one unambiguous target. |
| `bibtex.jsonl` | One exported row per retained entry, keyed by the citing paper ID and citation key. |
| `reference_statistics.json` | Run-level counts and the scope of deduplication. |
| `reference_output_reports/` | Per-paper and per-version summaries, field diagnostics and the list of papers with zero extracted references. |

The reference export is an input to M3 matching. In this snapshot, **216,651** retained entries in `references.bib` contain a non-empty `eprint`. The current `bibtex.jsonl` schema omits `eprint` and `archiveprefix`, so downstream use of those fields requires reading the per-paper BibTeX or carrying the fields through the export.

For a small reproduction run, use a separate output directory. The command below runs from the `Project_IntroData` repository root.

```powershell
python -X utf8 -m src.reference_pipeline.main --root .\data\output\parsed_structure --papers-dir .\papers --output ..\reference_output_sample --max-papers 100
```

The parser tests cover entry parsing, field diagnostics and manual bibliography formats. The current `src.reference_pipeline.test_reference_bibitems` suite passed **34 tests** during preparation of this draft. Those tests and the examples above cover specific behaviours. Corpus-wide field accuracy would require a separate review of extracted metadata against source documents.

### Evidence used

- [Reference pipeline README and source examples](../../../Project_IntroData/src/reference_pipeline/README.md)
- [Reference-specific run statistics](../../../reference_output/reference_statistics.json) and [per-paper diagnostics](../../../reference_output_reports/reference_processing_summary.json)
- [SGLang citation key map](../../../reference_output/papers_with_ref/2511-11729/cite_map.json) and [Gundlach bibliography](../../../reference_output/papers_with_ref/2601-18191/references.bib)
