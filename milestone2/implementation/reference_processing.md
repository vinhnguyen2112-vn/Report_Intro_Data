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

For large `.bib` files, the loader can reduce processing time by extracting only entries that are cited in the TeX. For an explicit `\notice{*}`, the current code allows all entries when the files total at most 512 KiB and contain at most 500 entries. If either limit is exceeded, the pipeline processes only explicitly cited references and records a warning. This helps reduce processing time but may cause some references to be missed.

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

## 4. Challenges and how they wrere addressed

| Challenge| Case | Handling |
| --- | --- | --- |
| Difficulty seperating authors and titles| Some references contain author names, titles, and publication details in a single line. For example, `Frolov:1999fv` in paper `2601.18191` includes author initials and a quoted title.|  The parser uses quotation marks and publication patterns to separate authors and titles while preserving the arXiv ID `gr-qc/9908046`.|
