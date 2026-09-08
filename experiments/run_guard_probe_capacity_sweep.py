"""
Guard Probe Capacity-Aware Sweep Script (Table 6).
Evaluates 5 Guard Probe conditions across seeds 1-10 on grid_3_moderate_single_peak under --max-depart-delay 1:
  1. combined           (Un-guarded VSL)
  2. vsl_signal_aware   (Guard A: Green-phase speed bypass)
  3. vsl_queue_aware    (Guard B: Green-phase + Queue-gated speed bypass)
  4. vsl_glosa_style    (Guard C: GLOSA continuous approach speed advisory)
  5. signal_and_routing (Coordinated Benchmark, No VSL)
"""

import sys
import json
import logging
from pathlib import Path
import pandas as pd
from concurrent.futures import ProcessPoolExecutor, as_completed

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

OUTPUT_DIR = REPO_ROOT / "experiments" / "results"
MANIFEST = OUTPUT_DIR / "guard_probe_capacity_manifest.jsonl"


def run_single_guard_cell(condition: str, seed: int, port: int):
    import logging
    logging.disable(logging.INFO)
    
    from backend.app.routes import init_traffic_manager
    from backend.app.seeding import set_global_seed
    
    try:
        set_global_seed(seed)
        
        vsl_signal_aware = (condition == "vsl_signal_aware")
        vsl_queue_aware = (condition == "vsl_queue_aware")
        vsl_glosa_style = (condition == "vsl_glosa_style")
        enable_vsl = (condition != "signal_and_routing")
        
        tm = init_traffic_manager(
            scenario_name="grid_3_moderate_single_peak",
            seed=seed,
            headless=True,
            output_dir=OUTPUT_DIR,
            signal_strategy="pso",
            routing_strategy="adaptive",
            enable_signals=True,
            enable_vsl=enable_vsl,
            enable_routing=True,
            vsl_signal_aware=vsl_signal_aware,
            vsl_queue_aware=vsl_queue_aware,
            vsl_glosa_style=vsl_glosa_style,
            vsl_min_speed=3.0,
            routing_threshold=0.65,
            port=port
        )
        tm.sumo_config.setdefault('extra_cmd', []).extend(['--max-depart-delay', '1'])
        tm.run_batch_simulation(steps=500)
        
        summary_file = tm.metrics_logger.json_path
        fm = {}
        if summary_file.exists():
            with open(summary_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                fm = data.get("summary_metrics", {})
                
        row = {
            "condition": condition,
            "seed": seed,
            "avg_speed": fm.get("avg_speed", 0.0),
            "total_travel_time": fm.get("total_travel_time", 0.0),
            "avg_waiting_time": fm.get("avg_waiting_time", 0.0),
            "total_stops": fm.get("total_stops", 0),
            "vsl_activations": getattr(tm, 'vsl_activations', 0),
            "routing_reroutes": getattr(tm, 'routing_reroutes', 0)
        }
        return row
    except Exception as e:
        return {"condition": condition, "seed": seed, "error": str(e)}


def run_guard_probe():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if MANIFEST.exists():
        MANIFEST.unlink()
        
    results = []
    conditions = ["combined", "vsl_signal_aware", "vsl_queue_aware", "vsl_glosa_style", "signal_and_routing"]
    seeds = list(range(1, 11))
    
    print("Starting parallel Capacity-Aware Guard Probe Sweep (Table 6)...", flush=True)
    
    tasks = []
    base_port = 9300
    port_counter = 0
    with ProcessPoolExecutor(max_workers=4) as executor:
        for cond in conditions:
            for seed in seeds:
                assigned_port = base_port + port_counter
                port_counter += 1
                tasks.append(executor.submit(run_single_guard_cell, cond, seed, assigned_port))
                
        for future in as_completed(tasks):
            row = future.result()
            if row and "avg_speed" in row:
                results.append(row)
                with open(MANIFEST, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row) + "\n")
                print(f"Finished Guard '{row['condition']}' Seed {row['seed']}: Speed={row['avg_speed']:.4f} m/s, TTT={row['total_travel_time']:.0f}s", flush=True)
            elif row:
                print(f"Failed Guard '{row['condition']}' Seed {row['seed']}: {row.get('error')}", flush=True)

    df = pd.DataFrame(results)
    if not df.empty:
        print("\n=== CAPACITY-AWARE GUARD PROBE RESULTS (Table 6) ===", flush=True)
        summary = df.groupby("condition")[["avg_speed", "total_travel_time", "avg_waiting_time"]].agg(["mean", "std"])
        print(summary, flush=True)
        
    return results


if __name__ == "__main__":
    run_guard_probe()
