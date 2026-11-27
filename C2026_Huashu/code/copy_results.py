import os, glob, shutil
from pathlib import Path
import pandas as pd

src = Path("/mnt/data20g/math-modeling/source-materials/2026年第七届华数杯数学建模竞赛赛题/C题 面向算电协同的多目标调度优化研究/outputs")
dst = Path("/mnt/data20g/math-modeling/C2026_Huashu/results")

print("Copying CSV outputs to results directory...")
for p in src.glob("**/*.csv"):
    rel = p.relative_to(src)
    target = dst / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, target)
    print(f"Copied {rel}")

for p in src.glob("**/*.json"):
    rel = p.relative_to(src)
    target = dst / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, target)
    print(f"Copied {rel}")

print("Results copy complete.")
