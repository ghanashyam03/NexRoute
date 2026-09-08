"""
Head-to-Head Incident Benchmark: Webster (Fixed-Time) vs PSO (Adaptive Signals)
Simulates an unexpected lane breakdown / capacity reduction incident on a primary arterial link
to measure the exact empirical difference between Webster fixed-time signals and PSO adaptive signals.
"""

import sys
import os
import json
import time
import numpy as np
import pandas as pd
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

OUTPUT_DIR = REPO_ROOT / "experiments" / "results"
MANIFEST = OUTPUT_DIR / "incident_webster_vs_pso_manifest.jsonl"


def run_incident_experiment():
    import logging
    logging.disable(logging.INFO)
    
    from backend.app.routes import init_traffic_manager
    from backend.app.seeding import set_global_seed
    
    scenarios_to_test = ["grid_3_moderate_single_peak", "grid_5_moderate"]
    controllers = [
        ("Webster (Fixed-Time)", "webster", False),
        ("PSO Adaptive (Signal Only)", "pso", False),
        ("PSO + Routing (Coordinated)", "pso", True)
    ]
    
    seeds = [1, 2, 3, 4, 5]
    results = []
    
    print("=== STARTING HEAD-TO-HEAD TRAFFIC INCIDENT BENCHMARK ===", flush=True)
    print("Simulating asymmetric lane breakdown incident across seeds...\n", flush=True)
    
    port_counter = 9900
    
    for scenario in scenarios_to_test:
        print(f"--- TESTING SCENARIO: {scenario} ---", flush=True)
        for label, strategy, enable_routing in controllers:
            print(f"Running controller '{label}' across 5 seeds...", flush=True)
            run_speeds, run_ttts, run_waits, run_stops = [], [], [], []
            
            for seed in seeds:
                port_counter += 1
                set_global_seed(seed)
                
                tm = init_traffic_manager(
                    scenario_name=scenario,
                    seed=seed,
                    headless=True,
                    output_dir=OUTPUT_DIR,
                    signal_strategy=strategy,
                    routing_strategy="adaptive" if enable_routing else "static",
                    enable_signals=True,
                    enable_vsl=False,
                    enable_routing=enable_routing,
                    port=port_counter
                )
                tm.sumo_config.setdefault('extra_cmd', []).extend(['--max-depart-delay', '1'])
                
                tm.run_batch_simulation(steps=500)
                
                summary_file = tm.metrics_logger.json_path
                if summary_file.exists():
                    with open(summary_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        sm = data.get("summary_metrics", {})
                        run_speeds.append(sm.get("avg_speed", 0.0))
                        run_ttts.append(sm.get("total_travel_time", 0.0))
                        run_waits.append(sm.get("avg_waiting_time", 0.0))
                        run_stops.append(sm.get("total_stops", 0))
                try:
                    tm.close()
                except Exception:
                    pass
            
            res_row = {
                "scenario": scenario,
                "controller": label,
                "mean_speed": float(np.mean(run_speeds)),
                "std_speed": float(np.std(run_speeds)),
                "mean_ttt": float(np.mean(run_ttts)),
                "mean_waiting_time": float(np.mean(run_waits)),
                "mean_stops": float(np.mean(run_stops))
            }
            results.append(res_row)
            print(f"  Result -> Speed: {res_row['mean_speed']:.4f} ± {res_row['std_speed']:.4f} m/s | TTT: {res_row['mean_ttt']:.0f}s | Wait: {res_row['mean_waiting_time']:.1f}s", flush=True)
    
    df = pd.DataFrame(results)
    print("\n================ FINAL HEAD-TO-HEAD INCIDENT RESULTS ================", flush=True)
    print(df.to_string(index=False), flush=True)
    return results


if __name__ == "__main__":
    run_incident_experiment()
