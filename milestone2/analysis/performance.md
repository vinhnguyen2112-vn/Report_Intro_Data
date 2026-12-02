# Performance Benchmarking

Use the `m2_benchmark_<run-id>.json` files with the run command, worker count and checkpoint information. Build a table with one row per session.

| Metric | How to report it |
| --- | --- |
| Wall time | Elapsed time of that session, with completed or interrupted status. |
| Worker latency | Average time for a publication processed by a worker during that session. |
| Stage time | Recorded times accumulated across workers. Identify the stage and explain that stages run in parallel across publications. |
| Memory | Sampled peak and mean RSS across the parent and workers. |
| Disk | Sampled peak and final output bytes, with the scope of each measure. |

## Evidence to reconcile

The available benchmark files include a two-worker session that observed **19,999** publications and has `completed: false`, and a one-worker continuation that observed **one**. The assembled summary reports **20,000** selected publications and **19,999** resumed. Report the two sessions separately and explain the assembled dataset coverage. A performance comparison between worker counts requires runs on the same input scope and with comparable checkpoint state. [Input Artifacts](../supporting/input_artifacts.md)
