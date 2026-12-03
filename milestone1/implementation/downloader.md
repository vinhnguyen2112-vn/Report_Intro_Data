# Full-Text Source Downloader (`src/downloader`) — Highlights

Fetches raw LaTeX source archives for every `(paper, version)` pair discovered in Milestone 1, inspects and unpacks them **entirely in RAM**, and writes only `.tex`, `.bib`, and conditionally required `.bbl` files to disk.

> *Tiếng Việt: Tải các gói mã nguồn LaTeX thô cho mọi cặp `(paper, version)` được phát hiện ở Milestone 1, kiểm tra và giải nén **hoàn toàn trong RAM**, rồi chỉ ghi xuống đĩa các file `.tex`, `.bib`, và các file `.bbl` cần thiết theo điều kiện.*

> For the full architectural walkthrough (rate-limiting mechanics, packaging dispatch table, audit schemas, and trade-offs), see [implementation.ipynb](implementation.ipynb).
>
> *Tiếng Việt: Để xem đầy đủ kiến trúc chi tiết (cơ chế giới hạn tốc độ, bảng phân loại định dạng gói nguồn, lược đồ nhật ký kiểm tra và các đánh đổi thiết kế), hãy xem [implementation.ipynb](implementation.ipynb).*

## Module Map

| File | Responsibility |
| :--- | :--- |
| `cli.py` / `__main__.py` | CLI flags (`--delay`, `--connections`, `--workers`, `--limit`, `--skip-audit`). |
| `runner.py` / `pipeline.py` | Unified batch (`download_corpus`) & live streaming (`download_stream`) engine with bounded sliding-window backpressure and atomic checkpoints. |
| `client.py` | Thread-safe `FastArxivClient`: per-thread Keep-Alive sessions, global rate gate, adaptive `429`/`403` cooldown, and 403 circuit breaker. |
| `extractor.py` | In-memory inspection & selective extraction (`.tex`, `.bib`, conditional `.bbl`), streamed-tar fallback, path sanitization, and collision tracking. |
| `audit.py` | Post-crawl verification and batched recovery of missing/retryable versions. |
| `stats.py` / `config.py` / `index.py` / `utils.py` | Storage reduction & peak-RSS reporting, constants, index validation, and atomic JSON helpers. |

> *Tiếng Việt — Bản đồ module:*
> - *`cli.py` / `__main__.py`: Các cờ dòng lệnh (`--delay`, `--connections`, `--workers`, `--limit`, `--skip-audit`).*
> - *`runner.py` / `pipeline.py`: Bộ điều phối thống nhất cho cả chạy theo lô (`download_corpus`) và chạy luồng trực tiếp (`download_stream`) với cửa sổ trượt giới hạn áp lực bộ nhớ và checkpoint nguyên tử.*
> - *`client.py`: `FastArxivClient` an toàn đa luồng gồm phiên Keep-Alive riêng cho từng luồng, cổng điều tiết tốc độ toàn cục, cơ chế hạ nhiệt thích ứng khi gặp `429`/`403`, và cầu dao ngắt mạch `403`.*
> - *`extractor.py`: Kiểm tra trong RAM và giải nén có chọn lọc (`.tex`, `.bib`, `.bbl` có điều kiện), cơ chế dự phòng đọc tar dạng luồng, làm sạch đường dẫn và theo dõi trùng tên file.*
> - *`audit.py`: Kiểm tra sau khi crawl và khôi phục theo lô các phiên bản bị thiếu hoặc có thể thử lại.*
> - *`stats.py` / `config.py` / `index.py` / `utils.py`: Báo cáo mức giảm dung lượng & peak-RSS, hằng số cấu hình, kiểm tra tính hợp lệ file index và tiện ích ghi JSON nguyên tử.*

## Key Engineering Highlights

- **>95% Disk Footprint Reduction:** Binary figures, PDFs, build artifacts, and disguised binary files are filtered out in RAM before touching disk.
  - *Tiếng Việt: **Giảm >95% dung lượng ổ đĩa:** Hình ảnh nhị phân, PDF, file tạm sinh ra khi biên dịch và các file nhị phân giả mạo đuôi văn bản đều bị lọc bỏ ngay trong RAM trước khi chạm tới ổ đĩa.*
- **Conditional `.bbl` Preservation:** `.bbl` files are buffered and persisted **only** when a version has `.tex` files, zero `.bib` files, and no uncommented inline `\bibitem` — preserving bibliography coverage for Milestone 2 without bloating storage.
  - *Tiếng Việt: **Giữ lại `.bbl` có điều kiện:** File `.bbl` được giữ tạm trong bộ nhớ và **chỉ** ghi xuống đĩa khi phiên bản đó có file `.tex`, không có file `.bib` nào, và không có `\bibitem` nào nằm ngoài dòng chú thích — bảo toàn nguồn tài liệu tham khảo cho Milestone 2 mà không làm phình dung lượng.*
- **Early PDF-Only Abort & Streamed-Tar Fallback:** Stops downloading `%PDF-` submissions after the first 64 KiB chunk, and switches figure-heavy `.tar.gz` archives (>500 MiB uncompressed) to streaming `tarfile` (`r|gz`, up to 4 GiB) to prevent OOM crashes.
  - *Tiếng Việt: **Ngắt sớm bài chỉ có PDF & dự phòng đọc tar dạng luồng:** Dừng tải các bài bắt đầu bằng `%PDF-` ngay sau khối 64 KiB đầu tiên, và chuyển các gói `.tar.gz` chứa nhiều hình nặng (>500 MiB sau giải nén) sang chế độ đọc `tarfile` dạng luồng (`r|gz`, tối đa 4 GiB) để tránh tràn RAM (OOM).*
- **Immediate `Future` RAM Release (`holder.pop()`):** Raw archive bytes are popped out of completed futures immediately upon extraction so finished tasks never pin megabytes of RAM.
  - *Tiếng Việt: **Giải phóng RAM khỏi `Future` ngay lập tức (`holder.pop()`):** Dữ liệu byte thô của gói nén được lấy ra khỏi các future đã hoàn tất ngay khi giải nén để các tác vụ xong rồi không giữ hàng megabyte RAM.*
- **Configurable Polite Rate Limiting (`export.arxiv.org`):** All worker threads share a single global pacing gate (`--delay`, default `0.6s` on `export.arxiv.org`; pass `--delay 3 --connections 1` for strict 3s single-connection etiquette), paired with `Retry-After`-aware adaptive backoff (`1.25x` up, `0.8x` recovery after 25 clean calls) and a 5-paper HTTP `403` circuit breaker.
  - *Tiếng Việt: **Giới hạn tốc độ lịch sự và linh hoạt (`export.arxiv.org`):** Mọi luồng worker dùng chung một cổng điều tiết toàn cục (`--delay`, mặc định `0.6s` trên `export.arxiv.org`; truyền `--delay 3 --connections 1` để tuân thủ nghiêm ngặt quy tắc 3 giây và 1 kết nối), kết hợp cơ chế lùi thời gian thích ứng có đọc header `Retry-After` (tăng `1.25x`, hồi về `0.8x` sau 25 phản hồi sạch) và cầu dao ngắt mạch khi 5 bài liên tiếp bị HTTP `403`.*
- **Crash-Safe Resume & Post-Crawl Audit:** Atomic checkpoints every 20 papers (`download_status.json`), corrupt-checkpoint preservation, Windows-safe `Ctrl+C` draining, and an automatic post-crawl audit pass (`audit.py`).
  - *Tiếng Việt: **Khôi phục an toàn sau sự cố & kiểm tra sau crawl:** Ghi checkpoint nguyên tử sau mỗi 20 bài (`download_status.json`), giữ nguyên file checkpoint bị hỏng không ghi đè, xử lý `Ctrl+C` an toàn trên Windows và tự động chạy bước hậu kiểm (`audit.py`).*

## Quick Usage

```bash
# Default run (export.arxiv.org, 0.6s global pacing + adaptive backoff)
python -m src.downloader --index data/input/papers_index.json --output data/output

# Strict 3-second, single-connection etiquette mode
python -m src.downloader --delay 3 --connections 1
```

> *Tiếng Việt: Chạy mặc định (`export.arxiv.org`, giãn cách toàn cục `0.6s` kèm lùi thời gian thích ứng) hoặc chế độ nghiêm ngặt 3 giây / 1 kết nối (`--delay 3 --connections 1`).*
