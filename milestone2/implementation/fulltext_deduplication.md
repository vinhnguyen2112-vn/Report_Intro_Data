# Full-Text Deduplication

Use `src/dedup_fulltext/engine.py` and `normalize.py) to explain how cleaned nodes from multiple versions of the same paper are compared and stored. Report the matching rules the code applies and show how it keeps the parent-child structure of each version when elements are shared.

## Output tables

| File | What to document |
| --- | --- |
| `elements.jsonl` | Shared elements and their paper ID, type and content. |
| `hierarchy.jsonl` | Each version's element and parent links. |
| `coverage.jsonl` | Per-paper counts and the states of its versions. |
| `dedup_summary.json` | Overall counts and a separate group of multi-version publications. |

## Example to include

Choose one publication with at least two versions. Show an element that appears in both and a node that changed between the versions. Trace the shared element ID from `elements.jsonl` into both hierarchy records. Use `coverage.jsonl` to explain which versions contributed eligible elements and which were empty. [Validation and Discussion](../analysis/discussion.md)
