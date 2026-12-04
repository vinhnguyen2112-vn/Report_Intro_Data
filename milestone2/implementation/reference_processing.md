# Reference Extraction and Deduplication

## 1. Objective and inputs

The stage of Milestone 2 converts the raw reference data in a paper's LaTeX source into structured BiBTeX entries. It combines repeated references from the versions of each citing paper and records citation key changes for downstream processinng. 

The pipeline uses the merged TeX written by Structure Parsing and the original `.bib`, `.bbl` and included bibliography files from the same paper version. The citing paper's arXiv ID and version label identify the source of each entry.

| Input | Purpose |
| --- | --- |
| `parsed_structure/<paper>/vN/merged.tex` or `merge.tex` | Locate bibliography blocks, manual entries and citation commands. |
| `papers/<paper>/vN/` | Read original bibliography files for the corresponding version. |
| Citation keys collected from TeX | Select cited entries when an author supplies a larger BibTeX library. |

## 2. Extraction and normalization

The pipeline extracts references (`src/reference_pipeline/main.py`) from these sources in the following order of priority:

1. Look for a bibliography in the merged TeX. The extractor recognises structures such as `thebibliography`, `\bibitem`, CSL references and marked References or Bibliography sections.
2. Try bibliography files explicitly included by the TeX and resolved within the same version if the merged TeX yields zero parsed entries.
3. Try the original `.bib` files. The loader filters entries by the citation keys collected from TeX.
4. Try the version's `.bbl` files. The extractor reads the available bibliography structure and passes each entry to the same parser and normalizer.

The pipeline extracts references from three sources in order: `merged.tex`, `.bib` and `.bbl` files. If the first source contain valid entries, the pipeline accpets them and does not attemt to check the remaining sources. If the first source yields no valid entries, it moves to the next source. This approach is makes extraction faster and helps track where the references were found. But some references may be missing if the first source is incomplete. 

For large `.bib` files, the loader can reduce processing time by extracting only entries that are cited in the TeX. For an explicit `\nocite{*}`, the current code allows all entries when the files total at most 512 KiB and contain at most 500 entries. If either limit is exceeded, the pipeline processes only explicitly cited references and records a warning. This helps reduce processing time but may cause some references to be missed.

`reference_parser.py` reads named fields directly where the source provides them. For formatted entries, it uses evidence such as balanced braces, quote boundaries, `\newblock` markers and publication details to locate fields. `reference_normalizer.py` prepares normalized DOI, arXiv ID and title values for comparison. For entries whose field boundaries remain uncertain, the parser can preserve the source text in a note while leaving metadata fields empty.

## 3. Duplicate detection anf citation keys

`processing/reference_deduplicator.py` groups references within one citing paper. For each comparison with an existing entry, it applies these rules.

| Available evidence | Merge condition |
| --- | --- |
| Both entries have a normalized DOI | The DOIs agree. |
| The DOI comparison is unavailable and both entries have a normalized arXiv ID | The arXiv IDs agree. |
| Neither identifier comparison applies | The normalized titles agree, and available years do not conflict. |
| Both titles are missing | The source text is identical after whitespace normalization, and available identifiers and years do not conflict. |

When two entries are matched, the system retains a canonical key and performs **field union**: missing data in the retained record can be filled from information found in another version of the same reference. An original key that maps to multiple canonical keys across versions is marked ambiguous and excluded from the flat replacement map.

For paper `2511.11729`, the output maps `sglang` to `NEURIPS2024_724be447` for the paper *SGLang: Efficient Execution of Structured Language Model Programs*. The key appears in the exported BibTeX and JSONL. The paper had **66 entries before deduplication** and **32 afterward**. The excerpt shows the key replacement.

```json
{
  "2511.11729": {
    "sglang": "NEURIPS2024_724be447"
  }
}
```

Paper `2601.18191` also illustrates why identifiers matter. `Gundlach:1999cu` and `Gundlach:2002sx` have the same title in the bibliography, but refer to different publications and carry different arXiv IDs. Both entries remain in the output.

## 4. Challenges and how they were addressed

| Challenge | Case | Handling |
| --- | --- | --- |
| Difficulty separating authors and titles | Some references contain author names, titles, and publication details in a single line. For example, `Frolov:1999fv` in paper `2601.18191` includes author initials and a quoted title. | The parser uses quotation marks and publication patterns to separate authors and titles while preserving the arXiv ID `gr-qc/9908046`. |
| BibTeX libraries with over a million lines | Paper `2601.21684` v1 includes an `anthology.bib` file with **1,646,814 lines**. The run saw **95,950 BibTeX entries** and skipped **95,900** uncited entries. | Scan the file as a stream and use the citation keys from TeX to skip uncited entries before parsing their fields. This reduces the number of entries sent to deduplication. For `\nocite{*}`, import all entries only when the files total at most **512 KiB** and contain at most **500 entries**. Otherwise, keep explicitly cited entries and log a warning. |
| Manual bibliographies use different layouts | Paper `2511.12137` uses empty `\bibitem{}` keys. Paper `2511.16707` uses a CSL bibliography. | Extract entries inside the bibliography blocks, generate keys for recognized entries with empty labels, and read CSL entry boundaries separately. This recovered six and 25 entries, respectively. |
| A single `.bbl` contains several kinds of references | Paper `2511.14972` cites research papers, a film and organisational material in the same `.bbl`. | Use `\bibitem` to separate entries and `\newblock` to help identify fields. The export records *Ex machina* as a title with year 2014. Deduplication combines the two version bibliographies from 270 entries to 135. |
| Years, volume numbers and article numbers can look similar | In paper `2609.14635`, `WZ` ends with `2021, 495: Paper No. 124770`. | Use the order and labels in the publication details to keep `2021` as the year, `495` as the volume, and `124770` as the article locator. |
| The source leaves out the title | The `motho` entry in paper `2511.15001` contains authors and journal details but leaves out the title. | Keep the available fields, including the journal *Am. J. Phys.*, leave the title empty, and record the missing field in the quality report. |
| Different works can share a title | Citations `Gundlach:1999cu` and `Gundlach:2002sx` in paper `2601.18191` share a title and have different arXiv IDs. | Check available identifiers ahead of the title. Keep both records when the arXiv IDs disagree. |

## 5. Results for the reference export

This section reports the export from **2 December 2026 at 19:26:54 (UTC+7)**. The pipeline checked **20,000 papers** and found at least one reference for **18,832 of them (94.16%)**. After deduplication, the export contained **855,980 reference entries**. That total matches the number of rows in `bibtex.jsonl`.

| Metric | Count | What it means |
| --- | ---: | --- |
| Papers checked | 20,000 | Each citing paper is counted once, even if it has several versions. |
| Versions checked | 28,196 | Each version of a citing paper is counted separately. |
| Papers with references | 18,832 (94.16%) | At least one checked version yielded a reference. |
| Papers with no extracted references | 1,168 (5.84%) | None of the checked versions yielded a reference. |
| Versions with no extracted references | 1,626 | Individual versions that yielded zero references. A paper can still have references in another version. |
| References before deduplication | 1,209,312 | Entries parsed across all checked versions. |
| References after deduplication | 855,980 | Entries kept after merging duplicates within each citing paper. |
| Duplicates removed | 353,332 (29.22%) | The drop from 1,209,312 to 855,980 entries. |
| Uncited BibTeX entries skipped | 3,252,347 of 4,147,480 | Entries skipped while reading `.bib` files, before deduplication. |

Of the **1,168 papers with zero extracted references**, **1,146** were placed in `empty_merged_tex` and **22** were unclassified. The pipeline can also use `manual_references` when it finds signs of a handwritten bibliography but extracts no entries. These counts describe what the pipeline recovered from the sources it checked.

The reference export reports **855,980** entries in `reference_statistics.json` and `bibtex.jsonl`. The full M2 pipeline reports **855,981** in `dedup_summary.json`. The difference of **one entry** still needs investigation. The table above uses the reference export.

## 6. Outputs, handoff and reproducibility

| Output | What to use it for |
| --- | --- |
| `papers_with_ref/<paper>/references.bib` | Open the deduplicated bibliography for one paper and inspect the fields recovered from its sources. |
| `papers_with_ref/<paper>/cite_map.json` | Find the new key for an old citation key when it has one clear replacement. |
| `bibtex.jsonl` | Read all exported references in one file. Each row includes the citing paper ID and the citation key. |
| `reference_statistics.json` | Check the totals for papers, versions, and references before and after deduplication. |
| `reference_output_reports/` | Check which source was used for each version, review extraction warnings, and find papers with zero extracted references. |

Milestone 3 uses this export for reference matching. In this run, **216,651** exported BibTeX entries have an `eprint` value. When M3 needs `eprint` or `archiveprefix`, read the per-paper `references.bib` files. The current `bibtex.jsonl` export omits both fields.

To try the pipeline on up to **100 papers**, open PowerShell in the `Project_IntroData` repository root and run the command below. It writes the sample into a separate output folder.

```powershell
python -X utf8 -m src.reference_pipeline.main --root .\data\output\parsed_structure --papers-dir .\papers --output ..\reference_output_sample --max-papers 100
```

The test run recorded for this draft passed **34 tests** covering BibTeX parsing, field warnings, and handwritten bibliographies. Checking field accuracy across the full dataset would require comparing the extracted fields with the original sources.

### Evidence used

- [Reference pipeline README and source examples](../../../Project_IntroData/src/reference_pipeline/README.md)
- [Reference-specific run statistics](../../../reference_output/reference_statistics.json) and [per-paper diagnostics](../../../reference_output_reports/reference_processing_summary.json)
- [SGLang citation key map](../../../reference_output/papers_with_ref/2511-11729/cite_map.json) and [Gundlach bibliography](../../../reference_output/papers_with_ref/2601-18191/references.bib)
