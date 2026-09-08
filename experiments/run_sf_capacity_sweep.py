"""
San Francisco Downtown Case Study Capacity-Aware Sweep Script (Table 3 / Section 5.1).
Evaluates 6 key operational conditions on real_sf_downtown under --max-depart-delay 1:
  1. routing_only
  2. baseline
  3. signal_and_routing
  4. signal_only
  5. vsl_only
  6. combined
"""

import sys
import os
import json
import time
import logging
from pathlib import Path
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

OUTPUT_DIR = REPO_ROOT / "experiments" / "results"
MANIFEST = OUTPUT_DIR / "sf_case_study_capacity_manifest.jsonl"


def run_sf_condition(condition: str, seed: int = 1, port: int = 9400):
    import logging
    logging.disable(logging.INFO)
    
    from backend.app.routes import init_traffic_manager
    from backend.app.seeding import set_global_seed
    
    start_t = time.time()
    try:
        set_global_seed(seed)
        
        enable_signals = condition in ["signal_only", "signal_and_routing", "signal_and_vsl", "combined"]
        enable_vsl = condition in ["vsl_only", "signal_and_vsl", "vsl_and_routing", "combined"]
        enable_routing = condition in ["routing_only", "signal_and_routing", "vsl_and_routing", "combined"]
        
        signal_strategy = "pso" if enable_signals else "webster"
        routing_strategy = "adaptive" if enable_routing else "static"
        
        tm = init_traffic_manager(
            scenario_name="real_sf_downtown",
            seed=seed,
            headless=True,
            output_dir=OUTPUT_DIR,
            signal_strategy=signal_strategy,
            routing_strategy=routing_strategy,
            enable_signals=enable_signals,
            enable_vsl=enable_vsl,
            enable_routing=enable_routing,
            vsl_min_speed=3.0,
            routing_threshold=0.65,
            port=port
        )
        tm.sumo_config.setdefault('extra_cmd', []).extend(['--max-depart-delay', '1'])
        tm.run_batch_simulation(steps=500)
        
        duration = time.time() - start_t
        summary_file = tm.metrics_logger.json_path
        fm = {}
        if summary_file.exists():
            with open(summary_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                fm = data.get("summary_metrics", {})
                
        row = {
            "scenario": "real_sf_downtown",
            "seed": seed,
            "condition": condition,
            "avg_speed": fm.get("avg_speed", 0.0),
            "total_travel_time": fm.get("total_travel_time", 0.0),
            "avg_waiting_time": fm.get("avg_waiting_time", 0.0),
            "total_stops": fm.get("total_stops", 0),
            "duration_seconds": round(duration, 2)
        }
        return row
    except Exception as e:
        return {"scenario": "real_sf_downtown", "condition": condition, "seed": seed, "error": str(e)}


def run_sf_sweep():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    completed_conds = set()
    results = []
    if MANIFEST.exists():
        with open(MANIFEST, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    item = json.loads(line)
                    results.append(item)
                    completed_conds.add(item.get("condition"))
        
    conditions = ["routing_only", "baseline", "signal_and_routing", "signal_only", "vsl_only", "combined"]
    
    print("Starting sequential San Francisco Downtown Capacity-Aware Case Study Sweep...", flush=True)
    
    for idx, cond in enumerate(conditions):
        if cond in completed_conds:
            print(f"Skipping already completed SF condition '{cond}'", flush=True)
            continue
        print(f"Running SF condition '{cond}'...", flush=True)
        row = run_sf_condition(cond, seed=1, port=9400 + idx)
        if row and "avg_speed" in row:
            results.append(row)
            with open(MANIFEST, "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            print(f"Finished SF '{row['condition']}': Speed={row['avg_speed']:.4f} m/s, TTT={row['total_travel_time']:.0f}s (Time: {row['duration_seconds']:.1f}s)", flush=True)
        elif row:
            print(f"Failed SF '{row['condition']}': {row.get('error')}", flush=True)

    df = pd.DataFrame(results)
    if not df.empty:
        print("\n=== SF DOWNTOWN CASE STUDY CAPACITY-AWARE RESULTS ===", flush=True)
        print(df[["condition", "avg_speed", "total_travel_time", "avg_waiting_time", "duration_seconds"]], flush=True)
        
    return results


if __name__ == "__main__":
    run_sf_sweep()
