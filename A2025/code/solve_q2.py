
import sys; sys.path.insert(0, "/mnt/data20g/math-modeling/A2025/code")
from geometry import *
import numpy as np
from scipy.optimize import differential_evolution

def neg_effective(x):
    theta, speed, drop_t, fuse = x
    if not (70 <= speed <= 140): return 100
    if drop_t < 0 or fuse < 0: return 100
    if drop_t + fuse > MISSILE_T_HIT["M1"]: return 100
    return -calc_effective_time([("FY1", theta, speed, drop_t, fuse)], "M1", dt=0.1)

bounds = [(0, 2*np.pi), (70, 140), (0, 20), (0, 20)]
result = differential_evolution(neg_effective, bounds, maxiter=80, popsize=30,
                                 seed=42, tol=0.01, workers=-1)
print("DE最优:", result.x.round(4), "遮蔽时长:", -result.fun)
theta, speed, drop_t, fuse = result.x
print(f"方向角={np.degrees(theta)%360:.1f}°, 速度={speed:.0f}m/s, 投放t={drop_t:.2f}s, 引信={fuse:.2f}s")

# 精算
ans = calc_effective_time([("FY1", theta, speed, drop_t, fuse)], "M1", dt=0.01)
print(f"精算(dt=0.01): {ans}s")

dh = np.array([np.cos(theta), np.sin(theta), 0.])
det = smoke_det_pos("FY1", dh, speed, drop_t, fuse)
print("起爆点:", det.round(2), "起爆时刻:", round(drop_t+fuse, 2))
