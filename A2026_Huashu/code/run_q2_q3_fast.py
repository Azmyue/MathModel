import sys, time
import numpy as np
import pandas as pd
sys.path.insert(0, '/mnt/data20g/math-modeling/A2026_Huashu/code')
from fast_sim import run_single_pure_A

L = 10000.0
V_box = L**3
H_A, R_A = 5000.0, 30.0
V_A_nm3 = np.pi * (R_A**2) * H_A

print("=== PROBLEM 2: Fixed Volume Fractions (100 trials each) ===")
q2_vfs = [0.005, 0.006, 0.007, 0.010]
q2_results = []
TRIALS_Q2 = 100

for vf in q2_vfs:
    N_A = int(round((vf * V_box) / V_A_nm3))
    t0 = time.time()
    res = [run_single_pure_A(N_A) for _ in range(TRIALS_Q2)]
    t1 = time.time()
    prob = np.mean(res)
    std_err = np.sqrt(prob * (1 - prob) / TRIALS_Q2)
    q2_results.append({
        'VolumeFraction': vf,
        'VolumeFraction_Percent': vf * 100.0,
        'N_A': N_A,
        'Trials': TRIALS_Q2,
        'PercolationProbability': float(prob),
        'StdError': float(std_err),
        'Time_s': float(t1 - t0)
    })
    print(f"VF = {vf*100:.2f}% (N_A = {N_A:3d}): Prob = {prob:.4f} ± {std_err:.4f} ({t1-t0:.2f}s)")

pd.DataFrame(q2_results).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q2_results.csv', index=False)

print("\n=== PROBLEM 3: Scan N_A for >= 90% (1000 trials each) ===")
TRIALS_Q3 = 1000
q3_records = []
for N in range(3, 21):
    t0 = time.time()
    res = [run_single_pure_A(N) for _ in range(TRIALS_Q3)]
    t1 = time.time()
    prob = np.mean(res)
    std_err = np.sqrt(prob * (1 - prob) / TRIALS_Q3)
    vf = (N * V_A_nm3) / V_box * 100.0
    q3_records.append({
        'N_A': N,
        'VolumeFraction_Percent': vf,
        'Trials': TRIALS_Q3,
        'PercolationProbability': float(prob),
        'StdError': float(std_err),
        'Time_s': float(t1 - t0)
    })
    print(f"N_A = {N:2d} | VF = {vf:7.4f}% | Prob = {prob:7.4f} ± {std_err:.4f} | {t1-t0:5.2f}s")

pd.DataFrame(q3_records).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q3_scan_results.csv', index=False)
print("\nCompleted successfully!")
