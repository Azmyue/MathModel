import sys, time
import numpy as np
import pandas as pd
sys.path.insert(0, '/mnt/data20g/math-modeling/A2026_Huashu/code')
from fast_sim import run_single_pure_A

L = 10000.0
V_box = L**3
H_A, R_A = 5000.0, 30.0
V_A_nm3 = np.pi * (R_A**2) * H_A
TRIALS = 5000

print("=== High-precision Scan for Q3: N_A in [7, 8, 9, 10] (5000 trials each) ===")
precise_records = []
for N in [7, 8, 9, 10]:
    t0 = time.time()
    res = [run_single_pure_A(N) for _ in range(TRIALS)]
    t1 = time.time()
    prob = np.mean(res)
    std_err = np.sqrt(prob * (1 - prob) / TRIALS)
    vf = (N * V_A_nm3) / V_box * 100.0
    cost = (N * V_A_nm3 / 1e9) * 1.05
    precise_records.append({
        'N_A': N,
        'VolumeFraction_Percent': vf,
        'Cost_Yuan': cost,
        'PercolationProbability': float(prob),
        'StdError': float(std_err),
        'Trials': TRIALS,
        'Time_s': float(t1 - t0)
    })
    print(f"N_A = {N:2d} | VF = {vf:7.4f}% | Prob = {prob:7.4f} ± {std_err:.4f} | Cost = {cost:.5f}元 | {t1-t0:5.2f}s")

pd.DataFrame(precise_records).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q3_precise_results.csv', index=False)
