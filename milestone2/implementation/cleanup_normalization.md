# Cleaning & Normalize 

> **Note:** This report is based on the data snapshot from **27/11/2026**. Additional files were checked only to clarify the examples.

## 1. Goals and scope
- Remove parts outside the main content: comments, layout commands, and header/footer information.
- Identify text, formulas, figures, tables, code, and lists based on their context.
- Split paragraphs/sentences, link them to headings, and save source positions for tracking.
- Normalize text macros with clear definitions while keeping math and citations unchanged.

Cleanup processes **each version separately**. The document/heading structure already comes from `parsed_structure`; cleanup adds content nodes.

## 2. Input and output
| Component | Role |
|---|---|
| `merged.tex` | Combined LaTeX source for one version of a paper |
| `outline.json` | IDs, status, heading structure, body_segments, and hashes to check the input pair |
| `cleaned_nodes.json` | A tree stored as a flat list with node_id, kind, parent_id, content, order, and tracking information |
| `cleanup_run.json` | Status and validity of the output from the current run |
| `summary.json` | Counts of successful/empty/failed results and content units |

The final units are sentence, block_formula, and figure. A table is a figure with `subtype="table"`; code is a figure with `subtype="listing"`. Paragraph/list/item nodes organize content and may also hold the combined content of their child nodes.

## 3. Main cleanup flow



```mermaid
flowchart TD
    A["Input: merged.tex and outline.json"] --> B["Check input, read declarations, and get body segments"]
    B --> C["Identify content types based on context"]
    C --> D["Cleanup: clean content, normalize macros/URLs, and split paragraphs/sentences"]
    D --> E["Complete the content tree: parents, order, and source information"]
    E --> F["Export cleaned_nodes.json and statistics for dedup"]
```

This flow shows the main functions. In the code, identification, cleaning, and node creation happen together; text macros are normalized on nodes that have already been classified to avoid replacements inside math/listings.

**Why is a content tree needed?** A clean text string does not show which paragraph a sentence belongs to, which heading a paragraph belongs to, or where a formula is located. Cleanup adds paragraph, sentence, formula, figure/table, and list/item nodes to the existing heading structure; the tree is saved as a list of nodes with `parent_id` and order.

- **For dedup:** share repeated content across versions while keeping each occurrence and its parent–child relationships; paragraph/list/item nodes can be matched using their ordered child nodes.
- **For the dataset:** export `elements` containing content and `hierarchy` containing positions in each version; choose the correct leaf types to avoid counting both a paragraph's combined content and its child sentences.
- **For current M3 matching:** features mainly come from BibTeX and reference metadata and do not directly need the full-text tree. The tree is most useful for dedup and for combining data into a structured dataset.

Input errors are recorded separately; confirmed no-source cases have empty output. Cleanup does not automatically change partial to ok and does not merge content across versions.

Details on processing steps, examples, and difficult cases are provided in section **2. Cleanup & Normalize** of [Pipeline Implementation](pipeline.ipynb).
