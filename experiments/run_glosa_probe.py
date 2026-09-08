"""
Exploratory GLOSA-Style Continuous Advisory Probe.
Evaluates N=10 seeds of 'vsl_glosa_style' (Signals + VSL + Routing with continuous approach speed advisory)
on grid_3_moderate_single_peak to test if continuous signal timing co-optimization prevents VSL queue breakdown.
"""

import sys
import json
import logging
from pathlib import Path
import pandas as pd
from concurrent.futures import ProcessPoolExecutor, as_completed

# Add repo root to sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

OUTPUT_DIR = REPO_ROOT / "experiments" / "results"
MANIFEST = OUTPUT_DIR / "glosa_probe_manifest.jsonl"


def run_single_seed(seed: int, port: int):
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
            vsl_glosa_style=True,
            routing_threshold=0.65,
            port=port
        )
        tm.run_batch_simulation(steps=500)
        
        summary_file = tm.metrics_logger.json_path
        fm = {}
        if summary_file.exists():
            with open(summary_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                fm = data.get("summary_metrics", {})
                
        row = {
            "seed": seed,
            "avg_speed": fm.get("avg_speed", 0.0),
            "total_travel_time": fm.get("total_travel_time", 0.0),
            "avg_waiting_time": fm.get("avg_waiting_time", 0.0),
            "total_stops": fm.get("total_stops", 0),
            "vsl_activations": getattr(tm, 'vsl_activations', 0)
        }
        return row
    except Exception as e:
        return {"seed": seed, "error": str(e)}


def run_probe():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results = []
    seeds = list(range(1, 11))
    
    print("Starting parallel GLOSA-style exploratory probe sweep (N=10)...", flush=True)
    
    tasks = []
    base_port = 9100
    with ProcessPoolExecutor(max_workers=4) as executor:
        for idx, seed in enumerate(seeds):
            tasks.append(executor.submit(run_single_seed, seed, base_port + idx))
            
        for future in as_completed(tasks):
            row = future.result()
            if row and "avg_speed" in row:
                results.append(row)
                with open(MANIFEST, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row) + "\n")
                print(f"Finished GLOSA Seed {row['seed']}: Speed={row['avg_speed']:.4f} m/s, TTT={row['total_travel_time']:.0f}s", flush=True)
            elif row:
                print(f"Failed GLOSA Seed {row['seed']}: {row.get('error')}", flush=True)

    df = pd.DataFrame(results)
    if not df.empty:
        print("\n=== GLOSA-STYLE PROBE RESULTS (N=10) ===", flush=True)
        mean_speed = df["avg_speed"].mean()
        std_speed = df["avg_speed"].std()
        mean_ttt = df["total_travel_time"].mean()
        std_ttt = df["total_travel_time"].std()
        mean_wait = df["avg_waiting_time"].mean()
        std_wait = df["avg_waiting_time"].std()
        print(f"Avg Speed: {mean_speed:.3f} +- {std_speed:.3f} m/s", flush=True)
        print(f"Total Travel Time: {mean_ttt:.0f} +- {std_ttt:.0f} s", flush=True)
        print(f"Avg Waiting Time: {mean_wait:.1f} +- {std_wait:.1f} s", flush=True)
        
    return results


if __name__ == "__main__":
    run_probe()
