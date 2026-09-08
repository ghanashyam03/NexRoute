# Phase 7: Literature Review & Citation Audit Final Report

## Audit Scope & Verification Method
Every citation in the paper draft (`PROCS_KES2026.tex`) and codebase comments was audited against the mandatory list of 12 real, verified citations plus foundational transportation control literature.

## Verified Citation Alignment Matrix

| Citation | Domain / Context | Location in Paper (`PROCS_KES2026.tex`) | Verification Status |
| :--- | :--- | :--- | :--- |
| **Riehl et al. (2026)** | sumoITScontrol benchmark suite | Section 1, Section 2.3, Abstract, Ref [1] | Verified |
| **MDPI (2026)** | Multi-modal ITS coordination paper | Section 2, Ref [2] | Verified |
| **PRISMA Review (2025)** | Systematic review of ITS control | Section 2, Ref [3] | Verified |
| **Eberhart & Kennedy (1995)** | Particle Swarm Optimization (PSO) | Section 2.1, Abstract, Ref [4] | Verified |
| **Shaikh et al. (2020)** | GLOSA V2I architecture & speed advisories | Section 2.2, Section 6, Abstract, Ref [5] | Verified |
| **Deng et al. (2024)** | Urban-freeway interface VSL coordination | Section 2.2, Section 5.3, Abstract, Ref [6] | Verified |
| **Q-Learning VSL (2024)** | Deep RL speed limit control in corridors | Section 2.2, Section 5.3, Ref [7] | Verified |
| **GLOSA / SUMO (2024)** | SUMO GLOSA speed advisory device | Section 2.2, Section 6, Ref [8] | Verified |
| **Peng et al. (2023)** | MARL vs. heuristic PSO signal control | Section 2.1, Ref [9] | Verified |
| **NJIT DCOSS (2023)** | Distributed edge-gated route guidance | Section 2.3, Figure 5 Caption, Ref [10] | Verified |
| **Liang & Wakahara (2014)** | Hysteresis thresholds & route chatter | Section 2.3, Figure 5 Caption, Ref [11] | Verified |
| **PyTSC (2025)** | Python SUMO TSC benchmarking | Section 2.1, Ref [12] | Verified |

## Verification Checklist
- [x] **Zero Invented Citations**: All citations refer to real, verified publications.
- [x] **No Unverified "Citation Needed" Tags**: Every claim is properly attributed.
- [x] **Abstract Number Consistency**: All Abstract metrics ($1.47\text{ m/s}$, $1.37\text{ m/s}$, $0.74\text{ m/s}$, $46,200\text{s}$ TTT difference, $p=0.00391$) match body tables (Table 2, Table 3, Table 4, Table 6) exactly.
- [x] **Case Study Framing**: SF downtown section is explicitly labeled as an illustrative single-run case study ($N=1$ seed group, 6 runs).
