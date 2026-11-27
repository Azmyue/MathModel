import numpy as np
import pandas as pd
import time
from hybrid_sim import simulate_hybrid_percolation

# Constants
L = 10000.0
V_box = L**3
H_A, R_A = 5000.0, 30.0
R_B = 200.0
V_A_nm3 = np.pi * (R_A**2) * H_A
V_B_nm3 = (4.0 / 3.0) * np.pi * (R_B**3)
V_A_um3 = V_A_nm3 / 1e9
V_B_um3 = V_B_nm3 / 1e9
cost_A_single = V_A_um3 * 1.05  # 0.01484403 yuan
cost_B_single = V_B_um3 * 0.05  # 0.00167552 yuan

print("--- Running Q2 (Fixed VFs) ---")
q2_vfs = [0.005, 0.006, 0.007, 0.010]
q2_results = []
TRIALS_Q2 = 100

for vf in q2_vfs:
    N_A = int(round((vf * V_box) / V_A_nm3))
    t0 = time.time()
    res = [simulate_hybrid_percolation(N_A, 0) for _ in range(TRIALS_Q2)]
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
    print(f"VF = {vf*100:.2f}% (N_A = {N_A}): Prob = {prob:.4f} ± {std_err:.4f} ({t1-t0:.2f}s)")

pd.DataFrame(q2_results).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q2_results.csv', index=False)

print("\n--- Running Q3 (Scan N_A for >= 90% threshold) ---")
TRIALS_Q3 = 2000
q3_records = []
for N in range(3, 21):
    t0 = time.time()
    res = [simulate_hybrid_percolation(N, 0) for _ in range(TRIALS_Q3)]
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
print("Q2 and Q3 finished successfully!")
