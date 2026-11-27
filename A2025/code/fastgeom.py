# -*- coding: utf-8 -*-
"""2025 A题 —— 向量化快速评估核心

关键几何事实（推导见论文）：
- 导弹 M 直线飞向假目标(原点)，视线(导弹→真目标)在与导弹同x处的高度几乎不随时间变化
  （导弹沿直线飞行 → LOS 扫掠时固定x处的z近似恒定）→ 云团应起爆在 LOS 上方一点，
  靠 3m/s 下沉维持遮蔽
- 参数化：直接搜起爆点水平位置(det_x, det_y) + 引信fuse + 速度v
  （t_det = |det_xy - P0|/v，需 t_det >= fuse 且 70<=v<=140）
"""
import numpy as np

G = 9.8
V_M = 300.0
R_SMOKE = 10.0
T_SMOKE = 20.0
V_SINK = 3.0
DUMMY = np.zeros(3)
TRUE_BASE = np.array([0., 200., 0.])
R_T, H_T = 7., 10.

MISSILES = {
    'M1': np.array([20000., 0., 2000.]),
    'M2': np.array([19000., 600., 2100.]),
    'M3': np.array([18000., -600., 1900.]),
}
UAVS = {
    'FY1': np.array([17800., 0., 1800.]),
    'FY2': np.array([12000., 1400., 1400.]),
    'FY3': np.array([6000., -3000., 700.]),
    'FY4': np.array([11000., 2000., 1800.]),
    'FY5': np.array([13000., -2000., 1300.]),
}
MISSILE_DIRS = {k: (DUMMY - v) / np.linalg.norm(DUMMY - v) for k, v in MISSILES.items()}
MISSILE_T_HIT = {k: np.linalg.norm(DUMMY - v) / V_M for k, v in MISSILES.items()}


def target_points(n_theta=12):
    """圆柱表面采样点：3层圆周×n_theta + 轴线中点"""
    pts = [TRUE_BASE + [0, 0, H_T / 2]]
    for z in (0, H_T / 2, H_T):
        for th in np.linspace(0, 2 * np.pi, n_theta, endpoint=False):
            pts.append(TRUE_BASE + [R_T * np.cos(th), R_T * np.sin(th), z])
    return np.array(pts)


TGT = target_points()


def bomb_det_from_params(uid, det_xy, fuse, v):
    """由(起爆点水平位置, 引信, 速度)反推投放方案；返回(t_drop, fuse, theta, v, det_pos)或None"""
    P0 = UAVS[uid]
    dxy = np.array([det_xy[0] - P0[0], det_xy[1] - P0[1]])
    dist = np.linalg.norm(dxy)
    t_det = dist / v
    if t_det < fuse - 1e-9:      # 投放时刻非负
        return None
    t_drop = t_det - fuse
    theta = np.arctan2(dxy[1], dxy[0])
    det_z = P0[2] - 0.5 * G * fuse ** 2
    return (t_drop, fuse, theta, v, np.array([det_xy[0], det_xy[1], det_z]))


def bomb_intervals(det_pos, t_det, mid, dt=0.01, tgt=TGT):
    """单枚弹(起爆点,起爆时刻)对导弹mid产生的遮蔽时间区间列表（全目标点被遮口径）"""
    t0 = max(t_det, 0.0)
    t1 = min(t_det + T_SMOKE, MISSILE_T_HIT[mid])
    if t1 <= t0:
        return []
    ts = np.arange(t0, t1 + dt, dt)
    C = det_pos[None, :] + np.stack([np.zeros_like(ts), np.zeros_like(ts),
                                     -V_SINK * (ts - t_det)], axis=1)      # (N,3)
    M = MISSILES[mid][None, :] + MISSILE_DIRS[mid][None, :] * V_M * ts[:, None]  # (N,3)
    blocked = np.ones(len(ts), dtype=bool)
    for q in tgt:
        d = q[None, :] - M          # 从导弹指向目标点
        e = C - M
        dd = (d * d).sum(1)
        tt = np.clip((e * d).sum(1) / np.maximum(dd, 1e-12), 0, 1)
        closest = M + tt[:, None] * d
        dist = np.sqrt(((C - closest) ** 2).sum(1))
        blocked &= dist < R_SMOKE
    # 提取连续区间
    intervals = []
    on = False
    for i, b in enumerate(blocked):
        if b and not on:
            start = ts[i]; on = True
        elif not b and on:
            intervals.append((start, ts[i])); on = False
    if on:
        intervals.append((start, ts[-1] + dt))
    return [(a, b) for a, b in intervals if b - a >= dt]


def union_length(intervals):
    """区间并集总长"""
    if not intervals:
        return 0.0
    intervals = sorted(intervals)
    total, cur_a, cur_b = 0.0, intervals[0][0], intervals[0][1]
    for a, b in intervals[1:]:
        if a > cur_b:
            total += cur_b - cur_a
            cur_a, cur_b = a, b
        else:
            cur_b = max(cur_b, b)
    return total + cur_b - cur_a


def eval_plan(uid_bombs, mid='M1', dt=0.01, tgt=TGT):
    """评估一组投放方案。uid_bombs: [(uid, t_drop, fuse, theta, v), ...]
    返回(并集总时长, 区间列表)"""
    all_int = []
    for (uid, t_drop, fuse, theta, v) in uid_bombs:
        P0 = UAVS[uid]
        dh = np.array([np.cos(theta), np.sin(theta), 0.])
        drop = P0 + dh * v * t_drop
        det = drop + np.array([dh[0] * v * fuse, dh[1] * v * fuse, -0.5 * G * fuse ** 2])
        all_int += bomb_intervals(det, t_drop + fuse, mid, dt, tgt)
    return union_length(all_int), all_int


def q1_answer():
    """问题1：FY1朝假目标120m/s，1.5s投放，3.6s后起爆"""
    eff, ints = eval_plan([('FY1', 1.5, 3.6, np.pi, 120.)], 'M1', dt=0.001)
    return eff, ints


if __name__ == '__main__':
    import time
    t0 = time.time()
    eff, ints = q1_answer()
    print(f'问题1: 有效遮蔽时长 = {eff:.3f} s  区间={[(round(a,3),round(b,3)) for a,b in ints]}')
    print(f'耗时 {time.time()-t0:.2f}s')
