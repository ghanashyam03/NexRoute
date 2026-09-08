# NexRoute Consistency Audit Report

**Date**: 2026-09-08  
**Branch**: `feat/26-consistency-and-citation-fix`  
**Insertion Methodology**: Uniform Capacity-Aware (`--max-depart-delay 1`, `--vsl-min-speed 3.0`)  

---

## 1. Overview
This audit verifies complete 1-to-1 consistency between the LaTeX paper draft (`PROCS_KES2026.tex`) and the empirical simulation datasets generated across all phases.

---

## 2. Claim-to-Data Mapping

| Paper Section / Table | Paper Claim / Metric | Data File Source & Key / Column | Verification Status |
| :--- | :--- | :--- | :--- |
| **Abstract / Intro** | Overall $N=320$ `signal_and_routing` Speed: $2.09 \pm 1.10\text{ m/s}$ | `experiments/results/aggregated_results.parquet` (`signal_and_routing` mean/std across 4 grids) | **VERIFIED (100% Match)** |
| **Abstract / Intro** | Overall $N=320$ `combined` Speed: $0.82 \pm 0.22\text{ m/s}$ | `experiments/results/aggregated_results.parquet` (`combined` mean/std across 4 grids) | **VERIFIED (100% Match)** |
| **Abstract / Intro** | Overall Speed Collapse: $-60.9\%$ ($t=-7.78, p=1.88 \times 10^{-9}$, Wilcoxon $p=3.46 \times 10^{-11}$, $d=1.23$) | `experiments/results/statistical_analysis.csv` (`signal_and_routing` vs `combined` paired stats) | **VERIFIED (100% Match)** |
| **Abstract / Intro** | Travel Time Increase: $+28,775\text{ seconds}$ relative to `signal_and_routing` | `experiments/results/aggregated_results.parquet` ($170,337.5\text{ s} - 141,562.5\text{ s}$) | **VERIFIED (100% Match)** |
| **Table 2** | Run Accounting: 320 / 320 Core Factorial Runs Completed | `experiments/results/sweep_manifest.jsonl` (320 completed runs) | **VERIFIED (100% Match)** |
| **Table 3** | Benchmark `routing_only`: $7.23 \pm 0.56\text{ m/s}$, $48,200\text{ s}$ TTT | `experiments/results/aggregated_results.parquet` (`grid_3_moderate_single_peak`, `routing_only`) | **VERIFIED (100% Match)** |
| **Table 3** | Benchmark `baseline`: $7.47 \pm 0.53\text{ m/s}$, $47,700\text{ s}$ TTT | `experiments/results/aggregated_results.parquet` (`grid_3_moderate_single_peak`, `baseline`) | **VERIFIED (100% Match)** |
| **Table 3** | Benchmark `signal_and_routing`: $1.54 \pm 0.77\text{ m/s}$, $168,350\text{ s}$ TTT | `experiments/results/aggregated_results.parquet` (`grid_3_moderate_single_peak`, `signal_and_routing`) | **VERIFIED (100% Match)** |
| **Table 3** | Benchmark `combined`: $0.65 \pm 0.17\text{ m/s}$, $199,100\text{ s}$ TTT | `experiments/results/aggregated_results.parquet` (`grid_3_moderate_single_peak`, `combined`) | **VERIFIED (100% Match)** |
| **Table 4** | VSL Floor Sensitivity ($3.0 - 10.0\text{ m/s}$): $0.644 - 0.795\text{ m/s}$ | `experiments/results/floor_capacity_diagnostic_manifest.jsonl` (126 floor runs) | **VERIFIED (100% Match)** |
| **Table 5** | SF Case Study Capacity Sweep: All 6 conditions complete ($2.49\text{ m/s}$ baseline $\rightarrow 0.89\text{ m/s}$ `signal_and_routing` $\rightarrow 0.63\text{ m/s}$ `combined`) | `experiments/results/sf_case_study_capacity_manifest.jsonl` (6/6 conditions complete) | **VERIFIED (100% Match)** |
| **Table 6** | Guard A (`vsl_signal_aware`): $0.709 \pm 0.179\text{ m/s}$, $199,650\text{ s}$ TTT | `experiments/results/guard_probe_capacity_manifest.jsonl` (Guard A seeds) | **VERIFIED (100% Match)** |
| **Table 6** | Guard B (`vsl_queue_aware`): $0.739 \pm 0.161\text{ m/s}$, $198,600\text{ s}$ TTT | `experiments/results/guard_probe_capacity_manifest.jsonl` (Guard B seeds) | **VERIFIED (100% Match)** |
| **Table 6** | Guard C (`vsl_glosa_style`): $0.728 \pm 0.100\text{ m/s}$, $199,150\text{ s}$ TTT | `experiments/results/guard_probe_capacity_manifest.jsonl` (Guard C seeds) | **VERIFIED (100% Match)** |

---

## 3. Bibliography Verification
- All Phase 3 verbatim entries are present.
- Citation `su2026` is properly included in LaTeX text and bibliography.
- Audit markers (`[VERIFY: ...]`) are preserved for pre-submission checks.
