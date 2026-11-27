import sys, time
import numpy as np
import pandas as pd
sys.path.insert(0, '/mnt/data20g/math-modeling/A2026_Huashu/code')
from run_q4_opt import run_single_hybrid

L = 10000.0
V_box = L**3
H_A, R_A = 5000.0, 30.0
R_B = 200.0
V_A_nm3 = np.pi * (R_A**2) * H_A
V_B_nm3 = (4.0 / 3.0) * np.pi * (R_B**3)
cost_A_single = (V_A_nm3 / 1e9) * 1.05  # 0.01484403 yuan
cost_B_single = (V_B_nm3 / 1e9) * 0.05  # 0.00167552 yuan

print("=== High-precision Scan for Q4 Candidate Pairs (3000 trials each) ===")
# Candidates:
# (8, 0): pure A baseline, Cost = 0.11875 yuan
# (7, 10), (7, 15), (7, 20), (7, 25)
# (6, 30), (6, 40), (6, 50)
candidates = [
    (8, 0),
    (7, 10), (7, 15), (7, 20), (7, 25),
    (6, 30), (6, 40), (6, 50)
]
TRIALS = 3000
records = []

for N_A, N_B in candidates:
    t0 = time.time()
    res = [run_single_hybrid(N_A, N_B) for _ in range(TRIALS)]
    t1 = time.time()
    prob = np.mean(res)
    std_err = np.sqrt(prob * (1 - prob) / TRIALS)
    cost = N_A * cost_A_single + N_B * cost_B_single
    vf_A = (N_A * V_A_nm3) / V_box * 100.0
    vf_B = (N_B * V_B_nm3) / V_box * 100.0
    records.append({
        'N_A': N_A,
        'N_B': N_B,
        'VF_A_Percent': vf_A,
        'VF_B_Percent': vf_B,
        'Total_VF_Percent': vf_A + vf_B,
        'Total_Cost_Yuan': cost,
        'PercolationProbability': float(prob),
        'StdError': float(std_err),
        'Trials': TRIALS,
        'Time_s': float(t1 - t0)
    })
    print(f"N_A={N_A:2d}, N_B={N_B:2d} | Cost={cost:.5f}元 | Prob={prob:.4f} ± {std_err:.4f} | VF={vf_A+vf_B:.4f}% | {t1-t0:4.1f}s")

pd.DataFrame(records).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q4_precise_candidates.csv', index=False)
