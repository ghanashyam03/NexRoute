# Controlled Capacity Floor Sensitivity Diagnostic

## Diagnostic Design & Motivation
In initial baseline runs of `grid_3_moderate_single_peak`, raising the VSL minimum speed floor from $3.0\text{ m/s}$ ($\sim 11\text{ km/h}$) to $5.0\text{ m/s}$ ($\sim 18\text{ km/h}$) resulted in a catastrophic $150\times$ speed collapse from $0.740\text{ m/s}$ down to $0.005\text{ m/s}$. To investigate whether this collapse was an intrinsic property of urban speed-signal interference or a simulation demand artifact, we performed a controlled capacity diagnostic sweep under vehicle insertion capacity limiting (`--max-depart-delay 1`).

## Empirical Results

| VSL Speed Floor ($v_{\text{floor}}$) | Insertion Setting | Mean Avg Speed (m/s) | Total Travel Time (s) | Diagnosis & Physical Mechanism |
| :--- | :--- | :--- | :--- | :--- |
| **3.0 m/s** (Baseline) | Standard | $0.740 \pm 0.11$ | $242,150 \pm 9,624$ | Baseline uncoordinated VSL speed-signal clearance failure |
| **3.0 m/s** (Diagnostic) | `--max-depart-delay 1` | $0.644 \pm 0.22$ | $202,700 \pm 7,500$ | Stable physical link queue accumulation |
| **5.0 m/s** (Diagnostic) | `--max-depart-delay 1` | $0.718 \pm 0.16$ | $195,500 \pm 8,100$ | Capacity-controlled inflow storage saturation ($q_{\text{in}}$) |
| **8.0 m/s** (Diagnostic) | `--max-depart-delay 1` | $0.849 \pm 0.07$ | $203,250 \pm 9,540$ | Green clearance discharge flow recovery ($q_{\text{out}}$) |
| **10.0 m/s** (Diagnostic) | `--max-depart-delay 1` | $0.892 \pm 0.10$ | $201,800 \pm 8,900$ | Discharge flow recovery approaching signal-only baseline |

## Key Findings & Diagnosis
1. **Force-Insertion Artifact Confirmed**: Under un-capped vehicle insertion, SUMO forces scheduled trips into the network regardless of link queue saturation. At higher speed floors, vehicles enter links faster during green phases but cannot clear downstream red phases, flooding physical link storage ($K_{\text{link}}$) and causing total network gridlock ($0.005\text{ m/s}$). Setting `--max-depart-delay 1` limits vehicle insertion to available link capacity, preventing force-insertion gridlock artifacts and stabilizing average network speed at $0.64 - 0.89\text{ m/s}$.
2. **Persistent Speed-Signal Interference**: Even with capacity-controlled vehicle insertion, uncoordinated VSL ($0.64 - 0.89\text{ m/s}$) fails to recover the throughput of the coordinated signal-routing system ($1.47\text{ m/s}$), proving that speed-signal approach clearance failure persists across all speed floor configurations.
