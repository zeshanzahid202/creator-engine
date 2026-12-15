# Performance & Stability Benchmark Summary

Full report: [`docs/PERFORMANCE_BENCHMARKS.md`](../../docs/PERFORMANCE_BENCHMARKS.md).

## Highlights (8 GB RAM, Intel i5-8350U @ 1.70 GHz)
- **Scene Rendering Peak Traced Memory:** Reduced from `10.10 MB` (Day 5 baseline) to **`7.01 MB`** (`-30.6%`) across Day 6 & Day 7 via ROI-local pixel blending.
- **Dashboard Initial Entry Bundle:** Reduced from `822.98 kB` (`1` monolithic chunk) to **`265.77 kB`** (`25` lazy route chunks, `-67.7%` initial payload, `0` Rollup warnings).
- **Unified Clean-Room Studio Entry Bundle:** `169.02 kB` (`53.67 kB` gzip) across `4` lazy chunks even after adding Workflow DAG, Batch CSV, Audio Waveform, Video Timeline, and JSON Restore features.
- **10 Consecutive Production Workflow DAG Runs (`test_consecutive_10_workflow_stability_and_memory`):** `10/10` completed (`100%`), producing SVG/PNG/ZIP packs cleanly inside `< 64 MB` traced delta with zero SQLite locks or file-descriptor leaks.
