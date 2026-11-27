# -*- coding: utf-8 -*-
"""用压榨后的 Q4 精化解更新 result2.xlsx 并复核"""
import sys, json
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
import pandas as pd

x = json.load(open('/mnt/data20g/math-modeling/A2025/results/squeeze_check.json'))['q4_x']
UIDS = ['FY1', 'FY2', 'FY3']
rows, tot = [], []
for i, uid in enumerate(UIDS):
    th, v, td, fu = x[4*i:4*i+4]
    dh = np.array([np.cos(th), np.sin(th), 0.])
    drop = UAVS[uid] + dh*v*td
    det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
    te = td + fu
    iv = bomb_intervals(det, te, 'M1', dt=0.002)
    eff = union_length(iv)
    tot.append((iv, eff))
    rows.append({'无人机编号': uid,
                 '无人机运动方向(°)': round(float(np.degrees(th)) % 360, 1),
                 '无人机运动速度(m/s)': round(v, 1),
                 '烟幕干扰弹投放点的x坐标(m)': round(drop[0], 2),
                 '烟幕干扰弹投放点的y坐标(m)': round(drop[1], 2),
                 '烟幕干扰弹投放点的z坐标(m)': round(drop[2], 2),
                 '烟幕干扰弹起爆点的x坐标(m)': round(det[0], 2),
                 '烟幕干扰弹起爆点的y坐标(m)': round(det[1], 2),
                 '烟幕干扰弹起爆点的z坐标(m)': round(det[2], 2),
                 '有效干扰时长(s)': round(eff, 2)})
    print(uid, f'theta={np.degrees(th)%360:.1f} v={v:.1f} td={td:.2f} fu={fu:.2f} '
          f'det=({det[0]:.1f},{det[1]:.1f},{det[2]:.1f}) iv={[(round(a,2),round(b,2)) for a,b in iv]} eff={eff:.3f}')

df = pd.DataFrame(rows)
df.to_excel('/mnt/data20g/math-modeling/A2025/results/result2.xlsx', index=False)

all_iv = [iv for pair in tot for iv in pair[0]]
union = union_length(all_iv)
print('result2 已更新; 三机并集总时长 =', round(union, 3))
