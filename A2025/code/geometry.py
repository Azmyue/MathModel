
# -*- coding: utf-8 -*-
"""2025 A题 烟幕干扰弹投放策略 —— 几何仿真核心模块

关键假设：
- 无人机等高度匀速直线飞行（z不变），方向为水平面内向目标方向
- 烟幕弹脱离后：水平惯性速度=无人机速度，竖直自由落体
- 云团半径10m，起爆后3m/s匀速下沉，有效20s
- 遮蔽判定：云团球与"导弹→真目标采样点"视线相交（全部采样点被遮为有效）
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


def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 0 else v


def unit_h(v):
    """水平面单位向量"""
    h = np.array([v[0], v[1], 0.])
    n = np.linalg.norm(h)
    return h / n if n > 0 else h


def missile_pos(mid, t):
    return MISSILES[mid] + MISSILE_DIRS[mid] * V_M * t


def uav_pos(uid, direction_h, speed, t):
    """等高度飞行：direction_h 为水平单位向量"""
    return UAVS[uid] + direction_h * speed * t


def smoke_det_pos(uid, direction_h, speed, drop_t, fuse):
    """起爆点位置"""
    drop = UAVS[uid] + direction_h * speed * drop_t
    det = drop + np.array([direction_h[0]*speed*fuse, direction_h[1]*speed*fuse,
                           -0.5*G*fuse**2])
    return det


def smoke_center(det_pos, det_t, t):
    if t < det_t:
        return None
    return det_pos + [0., 0., -V_SINK*(t-det_t)]


def target_sample_points(n_theta=16):
    pts = [TRUE_BASE + [0, 0, H_T/2]]
    for z in (0, H_T/2, H_T):
        for th in np.linspace(0, 2*np.pi, n_theta, endpoint=False):
            pts.append(TRUE_BASE + [R_T*np.cos(th), R_T*np.sin(th), z])
    return np.array(pts)

TARGET_PTS = target_sample_points()


def seg_point_dist(p1, p2, q):
    d = p2 - p1
    L2 = np.dot(d, d)
    if L2 == 0:
        return np.linalg.norm(q - p1)
    tt = np.clip(np.dot(q - p1, d) / L2, 0, 1)
    return np.linalg.norm(q - (p1 + tt*d))


def calc_effective_time(bombs, mid='M1', dt=0.01, n_theta=12):
    """bombs: list of (uid, theta_dir_rad, speed, drop_t, fuse)
    theta_dir_rad: 水平面内方向角（弧度，0=+x方向，逆时针）
    返回总有效遮蔽时长（秒）"""
    t_hit = MISSILE_T_HIT[mid]
    ts = np.arange(0, min(t_hit + 5, 100), dt)
    tgt = target_sample_points(n_theta)
    
    bomb_data = []
    for (uid, theta, speed, drop_t, fuse) in bombs:
        dh = np.array([np.cos(theta), np.sin(theta), 0.])
        det = smoke_det_pos(uid, dh, speed, drop_t, fuse)
        bomb_data.append((drop_t + fuse, det))
    
    blocked = np.zeros(len(ts), dtype=bool)
    for i, t in enumerate(ts):
        m_pos = missile_pos(mid, t)
        for (det_t, det_pos) in bomb_data:
            if t < det_t or t > det_t + T_SMOKE:
                continue
            center = det_pos + [0., 0., -V_SINK*(t-det_t)]
            if all(seg_point_dist(m_pos, q, center) < R_SMOKE for q in tgt):
                blocked[i] = True
                break
    
    return round(float(blocked.sum() * dt), 2)


if __name__ == '__main__':
    # 问题1
    ans = calc_effective_time([('FY1', np.pi, 120., 1.5, 3.6)], 'M1')
    print(f'问题1: 有效遮蔽时长 = {ans} s')
