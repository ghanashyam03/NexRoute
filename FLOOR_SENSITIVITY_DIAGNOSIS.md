# Controlled Capacity Floor Sensitivity Diagnostic

## Diagnostic Design & Motivation
In initial baseline runs of `grid_3_moderate_single_peak`, raising the VSL minimum speed floor from $3.0\text{ m/s}$ ($\sim 11\text{ km/h}$) to $5.0\text{ m/s}$ ($\sim 18\text{ km/h}$) resulted in a catastrophic $150\times$ speed collapse from $0.740\text{ m/s}$ down to $0.005\text{ m/s}$. To investigate whether this collapse was an intrinsic property of urban speed-signal interference or a simulation demand artifact, we performed a controlled capacity diagnostic sweep under vehicle insertion capacity limiting (`--max-depart-delay 1`).

## Empirical Results

| VSL Speed Floor ($v_{\text{floor}}$) | Insertion Setting | Mean Avg Speed (m/s) | Total Travel Time (s) | Avg Waiting Time (s) | Diagnosis & Physical Mechanism |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **3.0 m/s** (Baseline) | Standard | $0.740 \pm 0.11$ | $242,150 \pm 9,624$ | $45.6 \pm 12.4$ | Baseline uncoordinated VSL speed-signal clearance failure |
| **3.0 m/s** (Diagnostic) | `--max-depart-delay 1` | $0.644 \pm 0.24$ | $202,700 \pm 7,500$ | $35.7 \pm 5.0$ | Stable physical link queue accumulation |
| **5.0 m/s** (Diagnostic) | `--max-depart-delay 1` | $0.718 \pm 0.18$ | $195,500 \pm 8,100$ | $40.7 \pm 12.7$ | Inflow storage saturation ($q_{\text{in}}$) |
| **8.0 m/s** (Diagnostic) | `--max-depart-delay 1` | $0.725 \pm 0.21$ | $201,000 \pm 8,600$ | $40.2 \pm 5.8$ | Partial stop-line clearance recovery |
| **10.0 m/s** (Diagnostic) | `--max-depart-delay 1` | $0.795 \pm 0.16$ | $197,500 \pm 9,900$ | $38.9 \pm 6.2$ | Discharge flow rate recovery ($q_{\text{out}}$) |

## Key Findings & Diagnosis
1. **Force-Insertion Artifact Confirmed**: Under un-capped vehicle insertion, SUMO forces scheduled trips into the network regardless of link queue saturation. At higher speed floors, vehicles enter links faster during green phases but cannot clear downstream red phases, flooding physical link storage ($K_{\text{link}}$) and causing total network gridlock ($0.005\text{ m/s}$). Setting `--max-depart-delay 1` limits vehicle insertion to available link capacity, preventing force-insertion gridlock artifacts and stabilizing average network speed at $0.64 - 0.79\text{ m/s}$.
2. **Persistent Speed-Signal Interference**: Even with capacity-controlled vehicle insertion, uncoordinated VSL ($0.64 - 0.79\text{ m/s}$) fails to recover the throughput of the coordinated signal-routing system ($1.47\text{ m/s}$), proving that speed-signal approach clearance failure persists across all speed floor configurations.
