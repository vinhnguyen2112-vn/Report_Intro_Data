# Validation and Discussion

## Checks to document

- **Parsing and cleanup.** Verify one multi-file example against its merged source, outline and cleaned nodes.
- **Reference extraction.** Compare a small sample of `.bib`, `.bbl` and manual references with the exported fields. Record cases such as author text in a title and references with only an identifier.
- **Deduplication.** Check one repeated reference and one reused full-text element across versions. Follow their citation keys and hierarchy links.
- **Coverage.** Explain the difference between a successful publication job and successful parsing for every version. Use the stage-specific diagnostics to describe the largest groups of unresolved cases.

## Challenges and limits to discuss

Use real examples for inconsistently formatted bibliographies, missing TeX, and very large `.bib` files. When discussing performance, connect a slowdown to the relevant stage or measured log. Missing metadata, a flagged field and an incorrect field are separate problems. A field-coverage percentage measures presence.

## Milestone 3 handoff

Give the exact export chosen for M3, including its run identifier and schema. The M2 BibTeX export contains bibliography entries extracted from source. The M1 Semantic Scholar snapshots supply external reference metadata. Explain which IDs and citation keys the downstream matching uses. [Input Artifacts](../supporting/input_artifacts.md)
