import numpy as np
import time
from test_sim import simulate_percolation_medium_A

# Test across N from 5 to 100
N_values = [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 80, 100, 150, 200, 354, 424, 495, 707]
trials = 50

print(f"{'N':>6} | {'VF (%)':>8} | {'Prob':>8} | {'Time (s)':>10}")
print("-" * 42)

for N in N_values:
    V_A = np.pi * (30.0**2) * 5000.0
    vf = (N * V_A) / (10000.0**3) * 100.0
    t0 = time.time()
    res = [simulate_percolation_medium_A(N) for _ in range(trials)]
    t1 = time.time()
    prob = np.mean(res)
    print(f"{N:6d} | {vf:7.4f}% | {prob:7.4f} | {t1-t0:9.2f}s")
