# Pipeline Implementation

The entry point is `src/run_m2.py`. Each worker takes one publication and runs four stages in order. Each publication can have several version directories.

```{mermaid}
flowchart LR
    m1["M1 source by paper and version"] --> parse["Gather and parse LaTeX"]
    parse --> cleanup["Clean and normalize nodes"]
    cleanup --> ref["Extract and deduplicate references"]
    ref --> text["Deduplicate full text"]
    text --> export["Assemble output tables"]
```

From the `Project_IntroData` repository root, run the full M2 pipeline with the M1 corpus in `data/output/papers/`.

```powershell
python -X utf8 src/run_m2.py --workers 2
```

Pass `--papers-dir PATH` for a corpus stored elsewhere. Pass `--reference-output PATH` to choose a different bibliography output directory. Report the actual paths, worker count and selected publication scope used for the measured run.

## What to explain

- Workers process publications independently. The runner normally schedules heavier publications first.
- The spool records completed publications for resume. The final tables are assembled in sorted publication order.
- The run summary, stage logs and benchmark have different roles. A resumed benchmark may measure only the work performed in that session.
- Use the logs to distinguish a publication job failure from an error or warning reported for one version inside the job. [Input Artifacts](../supporting/input_artifacts.md)
