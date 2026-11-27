import os, sys
from pathlib import Path
import pandas as pd
import numpy as np

html_path = Path("/mnt/data20g/math-modeling/source-materials/2026年第七届华数杯数学建模竞赛赛题/C题 面向算电协同的多目标调度优化研究/outputs/C题实施报告.html")
text = html_path.read_bytes().decode('utf-8', errors='replace')

tables = pd.read_html(str(html_path))
print(f"Found {len(tables)} tables in HTML report:")
for i, df in enumerate(tables):
    print(f"\n--- Table {i+1} shape {df.shape} ---")
    print(df.head(4))

# Let's save each table into CSV in results/
out_dir = Path("/mnt/data20g/math-modeling/C2026_Huashu/results/summary_tables")
out_dir.mkdir(parents=True, exist_ok=True)

names = [
    "q1_prediction_summary.csv",
    "q1_predictability_diagnostics.csv",
    "q1_24h_risk_summary.csv",
    "q1_baseline_scheduling_comparison.csv",
    "q2_carbon_aware_scheduling_comparison.csv",
    "q3_fixed_load_storage_comparison.csv",
    "q4_joint_optimization_scenarios.csv"
]

for name, df in zip(names, tables):
    p = out_dir / name
    df.to_csv(p, index=False, encoding='utf-8-sig')
    print(f"Saved {name}")
