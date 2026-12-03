# Full-Text Content Deduplication (`src/dedup_fulltext`) — Highlights

Transforms cleaned per-version document trees (`cleaned_nodes.json`) from Milestone 2 into a shared cross-version element store (`elements.jsonl`), per-version parent-child edge table (`hierarchy.jsonl`), and coverage audit (`coverage.jsonl`) using **only the Python standard library** (`psutil` optional on Windows for peak RSS).

> *Tiếng Việt: Chuyển đổi các cây tài liệu đã làm sạch theo từng phiên bản (`cleaned_nodes.json`) ở Milestone 2 thành kho phần tử dùng chung xuyên phiên bản (`elements.jsonl`), bảng cạnh cha–con theo từng phiên bản (`hierarchy.jsonl`), và bảng kiểm tra độ phủ (`coverage.jsonl`), **chỉ sử dụng thư viện chuẩn Python** (`psutil` là tùy chọn trên Windows để đo peak RSS).*

> For the full technical walkthrough (streaming architecture, normalization & matching rules, edge-case table, audit schemas, and trade-offs), see [implementation.ipynb](implementation.ipynb).
>
> *Tiếng Việt: Để xem toàn bộ tài liệu kỹ thuật chi tiết (kiến trúc streaming, quy tắc chuẩn hóa & so khớp, bảng xử lý trường hợp biên, lược đồ kiểm toán và các đánh đổi thiết kế), hãy xem [implementation.ipynb](implementation.ipynb).*

## Module Map

| File | Responsibility |
| :--- | :--- |
| `cli.py` / `__main__.py` | CLI flags (`--input`, `--output`, `--cite-map`, `--limit`, `--batch-size`, `--restart`, `--keep-shards`, `--keep-container-text`). |
| `loader.py` | Lazy publication-at-a-time streaming from folders or `.zip` (`open_publications`) and lazy citation-map lookup (`CiteMapStore`). |
| `normalize.py` | Citation key rewriting (`rewrite_citations`), kind-aware storage cleanup (`tidy_content`), and canonical match keys (`match_key`). |
| `engine.py` | Cross-version occurrence-indexed element resolution, bottom-up container compaction, cycle protection, and hierarchy construction (`deduplicate_publication`). |
| `runner.py` | Sharded checkpoint/resume (`_ShardWriter`), config-guarded `run_meta.json`, atomic table assembly (`_concat`), and `dedup_summary.json` metrics. |

> *Tiếng Việt — Bản đồ module:*
> - *`cli.py` / `__main__.py`: Các cờ dòng lệnh (`--input`, `--output`, `--cite-map`, `--limit`, `--batch-size`, `--restart`, `--keep-shards`, `--keep-container-text`).*
> - *`loader.py`: Đọc luồng từng bài báo một cách lười (lazy) từ thư mục hoặc file `.zip` (`open_publications`) và tra cứu bản đồ citation-key theo nhu cầu (`CiteMapStore`).*
> - *`normalize.py`: Viết lại citation key (`rewrite_citations`), làm sạch văn bản theo loại nút (`tidy_content`) và tạo khóa so khớp chuẩn hóa (`match_key`).*
> - *`engine.py`: Ánh xạ phần tử xuyên phiên bản theo chỉ số lần xuất hiện, nén nút chứa từ dưới lên, chống vòng lặp cha–con và dựng bảng phân cấp (`deduplicate_publication`).*
> - *`runner.py`: Ghi checkpoint/resume theo shard (`_ShardWriter`), kiểm soát cấu hình qua `run_meta.json`, ghép bảng nguyên tử (`_concat`) và xuất chỉ số tổng hợp `dedup_summary.json`.*

## Key Engineering Highlights

- **Exact Tree Reconstruction via Occurrence Indexing (`occurrence[key]`):** Shares elements strictly *across* versions (matching the $k$-th occurrence in version $v$ to the $k$-th in earlier versions), preventing duplicate `(arxiv_id, version, element_id, parent_id)` primary keys when identical sentences repeat within a version.
  - *Tiếng Việt: **Tái dựng cây chính xác nhờ đánh chỉ số lần xuất hiện (`occurrence[key]`):** Chỉ dùng chung phần tử **xuyên** phiên bản (khớp lần xuất hiện thứ $k$ ở phiên bản $v$ với lần thứ $k$ ở các phiên bản trước), tránh trùng khóa chính `(arxiv_id, version, element_id, parent_id)` khi cùng một câu lặp lại trong một phiên bản.*
- **Zero-Order-Column Sibling Preservation:** Sorts nodes by `m2_traversal_index` and streams edges sequentially so sibling order is preserved purely via row order in `hierarchy.jsonl`.
  - *Tiếng Việt: **Bảo toàn thứ tự nút anh em không cần cột `order`:** Sắp xếp nút theo `m2_traversal_index` và ghi cạnh tuần tự để thứ tự anh em được lưu trọn vẹn qua chính thứ tự dòng trong `hierarchy.jsonl`.*
- **Citation Rewriting + Kind-Aware Normalization:** Rewrites deprecated citation keys via `CITE_CMD_RE` (excluding `\bibcite`) before matching; applies Unicode `NFKC` folding to prose while setting `fold=False` and `keep_layout=True` on `RAW_KINDS` (`block_formula`, `figure`, `table`) so distinct math symbols are never conflated.
  - *Tiếng Việt: **Viết lại trích dẫn + chuẩn hóa theo loại nút:** Đổi các citation key cũ qua `CITE_CMD_RE` (trừ `\bibcite`) trước khi so khớp; áp dụng chuẩn hóa Unicode `NFKC` cho văn xuôi nhưng tắt `fold=False` và bật `keep_layout=True` cho `RAW_KINDS` (`block_formula`, `figure`, `table`) để không gộp nhầm ký hiệu toán học.*
- **Bottom-Up Container Compaction (`compact_containers=True`):** Matches `paragraph`/`list`/`item` containers by their resolved tuple of child `element_id`s and stores `content=""`, roughly halving `elements.jsonl` size without losing text (all text lives in leaf nodes).
  - *Tiếng Việt: **Nén nút chứa từ dưới lên (`compact_containers=True`):** So khớp các nút chứa `paragraph`/`list`/`item` bằng bộ `element_id` con đã giải quyết và lưu `content=""`, giúp giảm gần một nửa kích thước `elements.jsonl` mà không mất chữ (toàn bộ văn bản nằm ở các nút lá).*
- **Flat-Memory Streaming & Lazy `CiteMapStore`:** Streams one publication at a time from directories or `.zip` archives (`cleaned_structure` and `reference_output`), keeping peak RSS ~300 MB across 20,000 publications (~43% node reduction on multi-version papers).
  - *Tiếng Việt: **Đọc luồng bộ nhớ phẳng & `CiteMapStore` lười:** Đọc lần lượt từng bài báo từ thư mục hoặc file `.zip` (`cleaned_structure` và `reference_output`), giữ peak RSS khoảng ~300 MB trên 20.000 bài báo (giảm ~43% số nút trên các bài nhiều phiên bản).*
- **Crash-Safe Sharded Resume:** Writes 500-publication shards atomically (`tmp` + `fsync` + `os.replace`, committing `.stats.json` last) and validates `run_meta.json` (`input`, `limit`, `cite_map_sha256`, `compact_containers`) before resuming.
  - *Tiếng Việt: **Khôi phục theo shard an toàn khi gặp sự cố:** Ghi từng shard 500 bài một cách nguyên tử (`tmp` + `fsync` + `os.replace`, chốt `.stats.json` sau cùng) và kiểm tra `run_meta.json` (`input`, `limit`, `cite_map_sha256`, `compact_containers`) trước khi chạy tiếp.*

## Quick Usage

```bash
# Standalone full run with per-paper cite maps (directory or .zip)
python -m src.dedup_fulltext \
    --input data/output/cleaned_structure \
    --cite-map data/output/reference_output \
    --output data/output/dedup_fulltext
```

> *Tiếng Việt: Chạy độc lập toàn bộ tập dữ liệu kèm bản đồ citation-key từng bài (nhận cả thư mục lẫn file `.zip`).*
