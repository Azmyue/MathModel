import os, sys
from pathlib import Path
import pandas as pd
import numpy as np

# Load tables 1 to 8
tables = pd.read_html("/mnt/data20g/math-modeling/source-materials/2026年第七届华数杯数学建模竞赛赛题/C题 面向算电协同的多目标调度优化研究/outputs/C题实施报告.html")
print("=== All 8 extracted tables details ===")
for i, t in enumerate(tables):
    print(f"\n================ Table {i+1} ================")
    print(t.to_string())
