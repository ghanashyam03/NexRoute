# Statistical Review & Sample Size Analysis Report

This document records the exact statistical sample-size audit, degree-of-freedom relationship, and per-topology consistency breakdown for `PROCS_KES2026.tex` on branch `feat/29-scientific-correctness-review`.

---

## 1. Sample Size & $t / d / n$ Arithmetic Check

The headline statistic comparing `combined` (VSL + Signals + Routing) against `signal_and_routing` (Signals + Routing) is computed across $n = 40$ paired random-seed observations (4 grid topologies $\times$ 10 random seeds = 40 matched pairs).

### Core Definitions:
- **Total Core Factorial Simulation Runs ($N = 320$)**: 4 topologies $\times$ 8 factorial conditions $\times$ 10 seeds = 320 independent simulation runs. Each condition accounts for 40 runs ($N_{\text{condition}} = 40$).
- **Paired Sample Size ($n = 40$)**: The sample size for any single pairwise comparison between two conditions across the 4 topologies is $n = 40$ matched pairs (seed-for-seed within topology).

### Mathematical Validation ($t \approx d \times \sqrt{n}$):
For a paired $t$-test on difference scores $D = X_{\text{combined}} - X_{\text{signal\_and\_routing}}$:
$$d = \frac{\bar{D}}{s_D} = -1.2296 \implies |d| = 1.23$$
$$t = \frac{\bar{D}}{s_D / \sqrt{n}} = d \times \sqrt{n}$$
For $n = 40$ pairs:
$$t = -1.2296 \times \sqrt{40} = -1.2296 \times 6.324555 = -7.7767 \approx -7.78$$

This confirms that the reported $t = -7.78$ and Cohen's $d = 1.23$ derive strictly from the $n = 40$ paired observations, not $N = 320$.

---

## 2. Per-Topology Effect Consistency Check

To confirm that the pooled result ($n = 40$, $60.9\%$ speed drop, $p = 1.88 \times 10^{-9}$) is a robust systemic effect across network geometries rather than an artifact driven by a single outlier topology, we evaluated each of the 4 grid topologies individually ($n = 10$ seed pairs per topology) using `experiments/results/aggregated_results.parquet`.

### Per-Topology Summary Table:

| Topology | `signal_and_routing` Speed (m/s) | `combined` Speed (m/s) | Speed Drop (%) | Paired $t$-statistic | $p$-value | Cohen's $d$ | Effect Direction Consistent? |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `grid_3_light` | $2.86 \pm 1.13$ | $0.91 \pm 0.24$ | **$-68.3\%$** | $-5.50$ | $3.80 \times 10^{-4}$ | $1.74$ | YES |
| `grid_3_moderate_single_peak` | $1.54 \pm 0.77$ | $0.65 \pm 0.17$ | **$-57.8\%$** | $-3.96$ | $3.33 \times 10^{-3}$ | $1.25$ | YES |
| `grid_3_moderate_two_peak` | $1.68 \pm 0.77$ | $0.76 \pm 0.14$ | **$-55.0\%$** | $-3.95$ | $3.34 \times 10^{-3}$ | $1.25$ | YES |
| `grid_5_moderate` | $2.28 \pm 1.23$ | $0.96 \pm 0.21$ | **$-57.9\%$** | $-3.40$ | $7.83 \times 10^{-3}$ | $1.08$ | YES |
| **Pooled ($n = 40$ pairs)** | $\mathbf{2.09 \pm 1.10}$ | $\mathbf{0.82 \pm 0.22}$ | **$-60.9\%$** | $\mathbf{-7.78}$ | $\mathbf{1.88 \times 10^{-9}}$ | $\mathbf{1.23}$ | **UNANIMOUS** |

### Key Findings:
1. **Unanimous Directional Consistency**: Across all 4 grid topologies, `combined` induces a statistically significant speed collapse ranging from $-55.0\%$ to $-68.3\%$ relative to `signal_and_routing`.
2. **Large Effect Sizes Across All Topologies**: Effect sizes remain consistently large to extremely large across all topologies individually ($d = 1.08$ to $1.74$).
3. **Conclusion**: The pooled statistical result is NOT driven by an outlier topology; the signal-VSL subsystem interference is a fundamental physical property across all tested grid networks.

---

## 3. Code-Level Congestion Index Normalization Audit (Phase 6)

### Source Code Location:
`backend/app/traffic_manager.py`, method `_predict_congestion(self, edge_id: str)` (lines 387–388).

### Audit Determination:
- **Status**: **NORMALIZED**
- **Implementation Code**:
  ```python
  max_density = 140  # vehicles per km per lane
  density_factor = min(1.0, current_density / (max_density * len(edge.getLanes())))
  ```
- **Normalization Formula**:
  $$\rho_{\text{norm}} = \min\left(1.0, \frac{\rho(e, t)}{K_{\text{jam}} \cdot N_{\text{lanes}}}\right)$$
  where $K_{\text{jam}} = 140 \text{ vehicles/km/lane}$.

- **Finding**: The edge density term $\rho(e, t)$ is explicitly normalized to $[0, 1]$ before being combined with $Q/K_e$ and $(1 - \bar{v}/v_{\text{max}})$. There is no raw-unit mismatch bug. The paper text for Equation (3) has been updated to cite this explicit normalization constant $K_{\text{jam}} = 140 \text{ vehicles/km/lane}$.

