import sys, time
import numpy as np
import pandas as pd
sys.path.insert(0, '/mnt/data20g/math-modeling/A2026_Huashu/code')
from fast_sim import run_single_pure_A
from run_q4_opt import run_single_hybrid

L = 10000.0
V_box = L**3
H_A, R_A = 5000.0, 30.0
R_B = 200.0
V_A_nm3 = np.pi * (R_A**2) * H_A
V_B_nm3 = (4.0 / 3.0) * np.pi * (R_B**3)
cost_A_single = (V_A_nm3 / 1e9) * 1.05
cost_B_single = (V_B_nm3 / 1e9) * 0.05

print("================================================================================")
print("1. Q2 Rigorous Simulation (500 trials each, already 100% percolation)")
print("================================================================================")
q2_vfs = [0.005, 0.006, 0.007, 0.010]
q2_records = []
TRIALS_Q2 = 500

for vf in q2_vfs:
    N_A = int(round((vf * V_box) / V_A_nm3))
    t0 = time.time()
    res = [run_single_pure_A(N_A) for _ in range(TRIALS_Q2)]
    t1 = time.time()
    prob = np.mean(res)
    std_err = np.sqrt(prob * (1 - prob) / TRIALS_Q2)
    ci_low = max(0.0, prob - 1.96 * std_err)
    ci_high = min(1.0, prob + 1.96 * std_err)
    q2_records.append({
        'VolumeFraction': vf,
        'VolumeFraction_Percent': vf * 100.0,
        'N_A': N_A,
        'Trials': TRIALS_Q2,
        'PercolationProbability': float(prob),
        'StdError': float(std_err),
        'CI_95_Low': float(ci_low),
        'CI_95_High': float(ci_high),
        'Time_s': float(t1 - t0)
    })
    print(f"VF = {vf*100:.2f}% (N_A = {N_A:3d}): Prob = {prob:.4f} ± {std_err:.4f} [{ci_low*100:.2f}%, {ci_high*100:.2f}%] ({t1-t0:.2f}s)")

pd.DataFrame(q2_records).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q2_ultra_results.csv', index=False)

print("\n================================================================================")
print("2. Q3 Ultra-Precision Phase Transition Simulation (10,000 trials each)")
print("================================================================================")
q3_records = []
TRIALS_Q3 = 10000
for N in range(3, 16):
    t0 = time.time()
    res = [run_single_pure_A(N) for _ in range(TRIALS_Q3)]
    t1 = time.time()
    prob = np.mean(res)
    std_err = np.sqrt(prob * (1 - prob) / TRIALS_Q3)
    ci_low = max(0.0, prob - 1.96 * std_err)
    ci_high = min(1.0, prob + 1.96 * std_err)
    vf = (N * V_A_nm3) / V_box * 100.0
    cost = N * cost_A_single
    q3_records.append({
        'N_A': N,
        'VolumeFraction_Percent': float(vf),
        'Cost_Yuan': float(cost),
        'PercolationProbability': float(prob),
        'StdError': float(std_err),
        'CI_95_Low': float(ci_low),
        'CI_95_High': float(ci_high),
        'Trials': TRIALS_Q3,
        'Time_s': float(t1 - t0)
    })
    print(f"N_A = {N:2d} | VF = {vf:7.4f}% | Prob = {prob:7.4f} ± {std_err:.4f} [{ci_low*100:6.2f}%, {ci_high*100:6.2f}%] | Cost = {cost:.5f}元 ({t1-t0:.2f}s)")

pd.DataFrame(q3_records).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q3_ultra_results.csv', index=False)

print("\n================================================================================")
print("3. Q4 Ultra-Precision Hybrid Boundary Pareto Scan (10,000 trials each)")
print("================================================================================")
candidates = [
    (8, 0),
    (7, 4), (7, 6), (7, 8), (7, 10), (7, 15), (7, 20),
    (6, 20), (6, 30), (6, 40),
    (9, 0)
]
q4_records = []
TRIALS_Q4 = 10000

for N_A, N_B in candidates:
    t0 = time.time()
    res = [run_single_hybrid(N_A, N_B) for _ in range(TRIALS_Q4)]
    t1 = time.time()
    prob = np.mean(res)
    std_err = np.sqrt(prob * (1 - prob) / TRIALS_Q4)
    ci_low = max(0.0, prob - 1.96 * std_err)
    ci_high = min(1.0, prob + 1.96 * std_err)
    cost = N_A * cost_A_single + N_B * cost_B_single
    vf_A = (N_A * V_A_nm3) / V_box * 100.0
    vf_B = (N_B * V_B_nm3) / V_box * 100.0
    total_vf = vf_A + vf_B
    q4_records.append({
        'N_A': N_A,
        'N_B': N_B,
        'VF_A_Percent': float(vf_A),
        'VF_B_Percent': float(vf_B),
        'Total_VF_Percent': float(total_vf),
        'Total_Cost_Yuan': float(cost),
        'PercolationProbability': float(prob),
        'StdError': float(std_err),
        'CI_95_Low': float(ci_low),
        'CI_95_High': float(ci_high),
        'Trials': TRIALS_Q4,
        'Time_s': float(t1 - t0)
    })
    print(f"N_A = {N_A:2d}, N_B = {N_B:3d} | Cost = {cost:.6f}元 | Prob = {prob:7.4f} ± {std_err:.4f} [{ci_low*100:6.2f}%, {ci_high*100:6.2f}%] ({t1-t0:.2f}s)")

pd.DataFrame(q4_records).to_csv('/mnt/data20g/math-modeling/A2026_Huashu/results/q4_ultra_results.csv', index=False)
print("\nAll Ultra-Precision Simulations Finished Successfully!")
