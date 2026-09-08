import pandas as pd
import json
from pathlib import Path

df = pd.read_parquet('experiments/results/aggregated_results.parquet')
cond_order = ['baseline', 'signal_only', 'vsl_only', 'routing_only', 'signal_and_routing', 'signal_and_vsl', 'vsl_and_routing', 'combined']

print("=== OVERALL AVERAGE SPEED (m/s) (N=320, 40 per condition) ===")
for c in cond_order:
    sub = df[df['condition'] == c]
    print(f"{c:20s}: {sub['avg_speed'].mean():.3f} +/- {sub['avg_speed'].std():.3f}")

print("\n=== OVERALL TOTAL TRAVEL TIME (s) ===")
for c in cond_order:
    sub = df[df['condition'] == c]
    print(f"{c:20s}: {sub['total_travel_time'].mean():.1f} +/- {sub['total_travel_time'].std():.1f}")

print("\n=== SPEED PER SCENARIO ===")
p_speed = df.groupby(['scenario', 'condition'])['avg_speed'].agg(lambda x: f"{x.mean():.3f} +/- {x.std():.3f}").unstack()[cond_order]
print(p_speed.to_string())

print("\n=== TTT PER SCENARIO ===")
p_ttt = df.groupby(['scenario', 'condition'])['total_travel_time'].agg(lambda x: f"{x.mean():.1f} +/- {x.std():.1f}").unstack()[cond_order]
print(p_ttt.to_string())

# San Francisco Case Study Capacity Manifest check
sf_file = Path('experiments/results/sf_case_study_capacity_manifest.jsonl')
if sf_file.exists():
    sf_entries = [json.loads(line) for line in sf_file.read_text(encoding='utf-8').splitlines() if line.strip()]
    print(f"\n=== SF CASE STUDY CAPACITY MANIFEST ({len(sf_entries)} runs) ===")
    for e in sf_entries:
        cond = e.get('condition')
        dur = e.get('duration_seconds')
        summ = e.get('summary', {})
        fm = summ.get('final_metrics', {}) if isinstance(summ, dict) else {}
        sp = fm.get('avg_speed', 'N/A')
        ttt = fm.get('total_travel_time', 'N/A')
        print(f"Condition: {cond:20s} | Exec Time: {dur}s | Speed: {sp} | TTT: {ttt}")
