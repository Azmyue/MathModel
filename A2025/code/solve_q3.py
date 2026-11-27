# -*- coding: utf-8 -*-
"""问题3：FY1 投放 3 枚烟幕弹（投放间隔>=1s），最大化对 M1 的总遮蔽时长

参数化：3枚弹共享同一无人机航向(theta, v)（一架飞机一个方向一个速度），
每枚弹有自己的 (t_drop_i, fuse_i)，且 t_drop 递增、相邻间隔>=1s。
12维搜索 → 分层：先网格定 theta/v 骨架，再对每枚弹局部精化。
"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import minimize


def plan_intervals(theta, v, drops):
    """drops: [(t_drop, fuse), ...] 返回全部遮蔽区间列表"""
    ints = []
    for (t_drop, fuse) in drops:
        dh = np.array([np.cos(theta), np.sin(theta), 0.])
        det = UAVS['FY1'] + dh * v * t_drop + \
              np.array([dh[0] * v * fuse, dh[1] * v * fuse, -0.5 * G * fuse ** 2])
        if det[2] <= 0:
            continue
        ints += bomb_intervals(det, t_drop + fuse, 'M1', dt=0.01)
    return ints


def total_eff(theta, v, drops, dt=0.01):
    return union_length(plan_intervals(theta, v, drops))


def neg_q3(x):
    """x = [theta, v, t1, f1, t2, f2, t3, f3]"""
    theta, v, t1, f1, t2, f2, t3, f3 = x
    if not (70 <= v <= 140):
        return 100.
    for t, f in ((t1, f1), (t2, f2), (t3, f3)):
        h = UAVS['FY1'][2] - 0.5 * G * f ** 2
        if f < 0.3 or t < 0 or h <= R_SMOKE:      # 起爆高度需留出云团半径
            return 90.
    if not (t1 + 1 <= t2 and t2 + 1 <= t3):       # 投放间隔>=1s
        return 80.
    return -total_eff(theta, v, [(t1, f1), (t2, f2), (t3, f3)], dt=0.02)


if __name__ == '__main__':
    # 初值：以Q2最优解为第2枚弹的骨架，前后各配一枚
    # Q2最优: theta≈pi, v≈109, 单弹(t_drop=2.104, fuse=3.588) → eff 2.676
    # 策略骨架：早弹(t~1,f~4)、中弹(Q2解)、晚弹(t~10,f~6)
    x0 = np.array([np.pi, 109., 1.0, 4.0, 2.104, 3.588, 9.0, 5.5])

    # 多起点 Nelder-Mead
    starts = [
        x0,
        [np.pi, 109., 0.5, 5.0, 2.0, 4.0, 8.0, 6.0],
        [np.pi, 120., 1.5, 3.5, 3.5, 3.5, 10., 5.],
        [np.pi*0.99, 100., 0.8, 4.5, 2.8, 3.8, 7.5, 5.8],
        [np.pi, 140., 0.3, 6., 1.5, 5., 6., 4.],
    ]
    best = (0., None)
    for s in starts:
        r = minimize(neg_q3, np.array(s), method='Nelder-Mead',
                     options={'maxiter': 1500, 'xatol': 1e-3, 'fatol': 1e-4})
        if -r.fun > best[0]:
            best = (-r.fun, r.x)
    print(f'粗优化(dt=0.02): eff={best[0]:.3f}s')
    th, v, t1, f1, t2, f2, t3, f3 = best[1]
    print(f'theta={np.degrees(th)%360:.2f}° v={v:.1f}')
    print(f'drops: ({t1:.3f},{f1:.3f}) ({t2:.3f},{f2:.3f}) ({t3:.3f},{f3:.3f})')

    # 细化 dt=0.005
    def neg_fine(x):
        return neg_q3(x)  # 已是dt=0.02；细化版单独定义
    def neg_fine_(x):
        theta, v, t1, f1, t2, f2, t3, f3 = x
        if not (70 <= v <= 140): return 100.
        for t, f in ((t1, f1), (t2, f2), (t3, f3)):
            if f < 0.3 or t < 0 or UAVS['FY1'][2] - 0.5*G*f**2 <= R_SMOKE: return 90.
        if not (t1 + 1 <= t2 and t2 + 1 <= t3): return 80.
        return -total_eff(theta, v, [(t1, f1), (t2, f2), (t3, f3)], dt=0.005)

    r = minimize(neg_fine_, best[1], method='Nelder-Mead',
                 options={'maxiter': 2000, 'xatol': 5e-4, 'fatol': 1e-4})
    print(f'\n细优化(dt=0.005): eff={-r.fun:.3f}s')
    th, v, t1, f1, t2, f2, t3, f3 = r.x
    print(f'theta={np.degrees(th)%360:.2f}° v={v:.1f}')
    print(f'drops: ({t1:.3f},{f1:.3f}) ({t2:.3f},{f2:.3f}) ({t3:.3f},{f3:.3f})')

    # 输出各弹起爆信息与区间
    dh = np.array([np.cos(th), np.sin(th), 0.])
    for i, (td, fu) in enumerate([(t1,f1),(t2,f2),(t3,f3)], 1):
        drop = UAVS['FY1'] + dh*v*td
        det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
        ints = bomb_intervals(det, td+fu, 'M1', dt=0.005)
        print(f'弹{i}: 投放{td:.2f}s@({drop[0]:.0f},{drop[1]:.0f},{drop[2]:.0f}) '
              f'起爆{td+fu:.2f}s@({det[0]:.0f},{det[1]:.0f},{det[2]:.0f}) '
              f'区间={[ (round(a,2),round(b,2)) for a,b in ints ]}')
