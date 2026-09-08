"""
Floor Sensitivity Controlled Capacity Diagnostic Script.
Runs grid_3_moderate_single_peak / combined condition across speed floors {3.0, 5.0, 8.0, 10.0} m/s
under insertion capacity limiting (--max-depart-delay 1) across seeds 1-5 in parallel with assigned TraCI ports.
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
DIAG_MANIFEST = OUTPUT_DIR / "floor_capacity_diagnostic_manifest.jsonl"


def run_single_cell(floor: float, seed: int, port: int):
    import logging
    logging.disable(logging.INFO)
    
    from backend.app.routes import init_traffic_manager
    from backend.app.seeding import set_global_seed
    
    try:
        set_global_seed(seed)
        tm = init_traffic_manager(
            scenario_name="grid_3_moderate_single_peak",
            seed=seed,
            headless=True,
            output_dir=OUTPUT_DIR,
            signal_strategy="pso",
            routing_strategy="adaptive",
            enable_signals=True,
            enable_vsl=True,
            enable_routing=True,
            vsl_min_speed=floor,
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
            "vsl_min_speed": floor,
            "seed": seed,
            "avg_speed": fm.get("avg_speed", 0.0),
            "total_travel_time": fm.get("total_travel_time", 0.0),
            "avg_waiting_time": fm.get("avg_waiting_time", 0.0),
            "total_stops": fm.get("total_stops", 0),
            "vsl_activations": getattr(tm, 'vsl_activations', 0)
        }
        return row
    except Exception as e:
        return {"vsl_min_speed": floor, "seed": seed, "error": str(e)}


def run_diagnostic():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    
    floors = [3.0, 5.0, 8.0, 10.0]
    seeds = [1, 2, 3, 4, 5]
    
    print("Starting parallel capacity-aware floor sensitivity diagnostic sweep with unique TraCI ports...", flush=True)
    
    tasks = []
    base_port = 9000
    port_counter = 0
    with ProcessPoolExecutor(max_workers=4) as executor:
        for floor in floors:
            for seed in seeds:
                assigned_port = base_port + port_counter
                port_counter += 1
                tasks.append(executor.submit(run_single_cell, floor, seed, assigned_port))
                
        for future in as_completed(tasks):
            row = future.result()
            if row and "avg_speed" in row:
                results.append(row)
                with open(DIAG_MANIFEST, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row) + "\n")
                print(f"Finished Floor {row['vsl_min_speed']} m/s Seed {row['seed']}: Speed={row['avg_speed']:.4f} m/s, TTT={row['total_travel_time']:.0f}s", flush=True)
            elif row:
                print(f"Failed Floor {row['vsl_min_speed']} Seed {row['seed']}: {row.get('error')}", flush=True)

    df = pd.DataFrame(results)
    if not df.empty:
        print("\n=== CAPACITY-AWARE FLOOR SENSITIVITY RESULTS ===", flush=True)
        summary_table = df.groupby("vsl_min_speed")[["avg_speed", "total_travel_time", "avg_waiting_time"]].agg(["mean", "std"])
        print(summary_table, flush=True)
        
    return results


if __name__ == "__main__":
    run_diagnostic()
