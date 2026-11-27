import numpy as np
import pandas as pd
import json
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

cost_A_per_um3 = 1.05
cost_B_per_um3 = 0.05

cost_A_single = V_A_um3 * cost_A_per_um3  # 0.014844 yuan
cost_B_single = V_B_um3 * cost_B_per_um3  # 0.0016755 yuan

print("================================================================================")
print("EXPERIMENT 1: Problem 2 - Fixed Volume Fractions of Medium A")
print("================================================================================")
q2_vfs = [0.005, 0.006, 0.007, 0.010]
q2_results = []

TRIALS_Q2 = 1000  # High statistical precision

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
    print(f"VF = {vf*100:.2f}% (N_A = {N_A}): Prob = {prob:.4f} ± {std_err:.4f} (took {t1-t0:.2f}s)")

pd.DataFrame(q2_results).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q2_results.csv', index=False)

print("\n================================================================================")
print("EXPERIMENT 2: Problem 3 - Minimum Filling of Medium A for >= 90% Probability")
print("================================================================================")
# Fine-grained scanning around N_A = 5 to 20
TRIALS_Q3 = 2000
q3_records = []
for N in range(4, 25):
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

print("\n================================================================================")
print("EXPERIMENT 3: Problem 4 - Minimum Cost Hybrid Composition (Medium A + B)")
print("================================================================================")
TRIALS_Q4 = 500
q4_records = []

# Scan grid of N_A and N_B
# Pure A needs N_A ~ 11, Cost = 11 * 0.014844 = 0.1633 yuan
# Let's explore N_A in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
# and N_B from 0 to 1000
for N_A in range(0, 13):
    # Find minimum N_B that achieves >= 90% percolation
    # Let's test various N_B values
    if N_A >= 11:
        nb_candidates = [0]
    elif N_A >= 8:
        nb_candidates = [0, 20, 50, 100, 150, 200, 300]
    elif N_A >= 5:
        nb_candidates = [0, 50, 100, 200, 300, 500, 800, 1200]
    elif N_A >= 2:
        nb_candidates = [0, 100, 300, 600, 1000, 1500, 2000, 3000]
    else:
        nb_candidates = [0, 500, 1000, 2000, 4000, 7000, 10000]
        
    for N_B in nb_candidates:
        res = [simulate_hybrid_percolation(N_A, N_B) for _ in range(TRIALS_Q4)]
        prob = np.mean(res)
        cost_total = N_A * cost_A_single + N_B * cost_B_single
        vf_A = (N_A * V_A_nm3) / V_box * 100.0
        vf_B = (N_B * V_B_nm3) / V_box * 100.0
        q4_records.append({
            'N_A': N_A,
            'N_B': N_B,
            'VF_A_Percent': vf_A,
            'VF_B_Percent': vf_B,
            'Total_VF_Percent': vf_A + vf_B,
            'Total_Cost_Yuan': cost_total,
            'PercolationProbability': float(prob),
            'Trials': TRIALS_Q4
        })
        print(f"N_A = {N_A:2d}, N_B = {N_B:5d} | Cost = {cost_total:.5f} 元 | Prob = {prob:.4f}")

pd.DataFrame(q4_records).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q4_grid_search.csv', index=False)
print("\nAll experiments completed successfully!")
