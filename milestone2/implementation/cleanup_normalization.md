# Cleanup and Normalization

Use `src/cleanup_normalize/cleanup_leaves.py` to explain how the cleanup stage reads the parsed outline and merged source and writes `cleaned_nodes.json`. Describe which LaTeX constructs the implementation normalizes and how the cleaned nodes retain their place in the document structure.

## Example to include

Take the same version used in Structure Parsing. Show a short excerpt before cleanup and its cleaned node output. Pick a case that demonstrates a real normalization rule, such as a supported macro or whitespace handling, and preserve the reference to its original section.

## Evidence to collect

- `parsed_structure/<paper>/vN/{outline.json,merged.tex}`.
- `cleaned_structure/<paper>/vN/cleaned_nodes.json`.
- `m2_logs/cleanup_errors.jsonl` and any saved cleanup summary for the same run.

Explain how an empty input, a parsing failure and a cleanup failure affect the downstream tables. [Structure Parsing](structure_parsing.ipynb)
