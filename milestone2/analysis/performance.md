# Performance Benchmarking

## 1. Run scope

The integrated run started on **3 December 2026 at 23:07 UTC+7** with **2 workers**. It recorded outcomes for **20,000 publication jobs**, including **18,617** marked `ok`, **1,382** marked `empty` and **1** failed job. The runner assembled its outputs and returned exit code 1 after the timeout for `2601.19689`. [M2 benchmark](../../data/milestone2/benchmark/m2_benchmark.json) · [Reference-stage log](../../data/milestone2/references/dedup_ref_errors.jsonl)

| Timing measure | Result | Scope |
| --- | ---: | --- |
| Pipeline wall time | 11,683.83 s | End-to-end elapsed time for the integrated run. |
| Mean time in a worker | 1.123 s | Mean across all recorded jobs, including the timeout. |
| Median time in a worker | 0.72 s | Median across the same publication jobs. |
| 95th percentile of worker time | 3.28 s | The upper threshold for 95% of recorded job times, rounded. |
| Wall time per observed publication | 0.584 s | Total wall time divided by 20,000 jobs during the two-worker run. |

## 2. Stage timing

| Stage | Accumulated worker time | Share of recorded stage time |
| --- | ---: | ---: |
| Structure Parsing | 6,713.19 s | 30.22% |
| Cleanup and Normalization | 10,245.35 s | 46.12% |
| Reference Extraction and Deduplication | 4,319.25 s | 19.44% |
| Full-Text Deduplication | 935.01 s | 4.21% |

The benchmark sums measured stage durations across workers. Stages from different publications can overlap. The timed-out job contributes to publication latency and has no stage breakdown. Cleanup accounts for the largest recorded share. [M2 benchmark](../../data/milestone2/benchmark/m2_benchmark.json)

## 3. Memory and disk

| Resource measure | Result | Measurement scope |
| --- | ---: | --- |
| Sampled peak RSS | 607.96 MiB | Parent process and workers combined. |
| Time-weighted mean RSS | 471.78 MiB | The same process group over the sampled run. |
| Sampled peak disk | 25.26 GiB | Entire project data directory, including the input corpus. |
| Final M2 output directories | 15.60 GiB | Parsed files, cleaned files, reference output and full-text output. The scope excludes temporary spool files. |
| Final assembled tables and summaries | 4.15 GiB | The assembled JSONL tables plus the reference and full-text run summaries. |

The benchmark targets a 0.5-second RAM sampling interval and a 60-second disk sampling interval. The deduplication summary from the same 3 December run records a **23.60%** reduction in non-document nodes overall and **43.04%** for papers with multiple cleaned versions. [3 December benchmark](../../data/milestone2/benchmark/m2_benchmark.json) · [3 December deduplication summary](../../data/milestone2/dedup_fulltext/dedup_summary.json) · [Appendix](../supporting/appendix.md)
