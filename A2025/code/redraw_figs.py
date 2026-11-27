# -*- coding: utf-8 -*-
"""按最终参数分别重画 Q3、Q4 两张时间轴图（替换旧图，保持文件名不变）"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei']
plt.rcParams['axes.unicode_minus'] = False
from fastgeom import *


def seg_of(uid, th, v, td, fu, mid, color, ax):
    te = td + fu
    dh = np.array([np.cos(th), np.sin(th), 0])
    d = UAVS[uid] + dh * v * td
    det = d + np.array([dh[0] * v * fu, dh[1] * v * fu, -0.5 * G * fu ** 2])
    seg = bomb_intervals(det, te, mid, dt=0.002)
    for a, b in seg:
        ax.barh(1, b - a, left=a, height=0.55, color=color,
                alpha=0.85, edgecolor='k', lw=0.6)
    return seg


BASE = '/mnt/data20g/math-modeling/A2025/paper/'

# ---------- Q3 ----------
fig, ax = plt.subplots(figsize=(9.2, 2.1))
q3 = [(0.304, 3.839), (3.594, 5.376), (5.537, 5.978)]
th3, v3 = 3.1353094682826135, 137.6
allseg = []
for k, (td, fu) in enumerate(q3):
    allseg += seg_of('FY1', th3, v3, td, fu, 'M1', f'C{k}', ax)
u3 = union_length(allseg)
ax.set_xlim(3, 14); ax.set_ylim(0, 2)
ax.set_yticks([1]); ax.set_yticklabels(['FY1'])
ax.set_xlabel('时间 (s)')
ax.set_title(f'问题三：三弹接力遮蔽时间轴（总遮蔽 {u3:.2f} s）')
ax.legend(handles=[Patch(fc=f'C{k}', label=f'弹{k+1}') for k in range(3)],
          loc='upper right', fontsize=9)
plt.tight_layout()
plt.savefig(BASE + 'fig3_q3_relay.png', dpi=150, bbox_inches='tight')
plt.close()

# ---------- Q4 ----------
fig, ax = plt.subplots(figsize=(9.2, 2.1))
x = [3.125503755514641, 126.48967876666579, .40932446839517206, 3.5689182121509218,
     5.193993975306625, 126.49405526235218, 7.250926915802763, 4.920362579696443,
     1.3521550293611622, 138.3867098207657, 20.88706265240235, 1.9900972648674293]
UIDS = ['FY1', 'FY2', 'FY3']
colors = ['#4C72B0', '#DD8452', '#55A868']
allseg = []
for i, uid in enumerate(UIDS):
    th, v, td, fu = x[4*i:4*i+4]
    allseg += seg_of(uid, th, v, td, fu, 'M1', colors[i], ax)
u4 = union_length(allseg)
ax.set_xlim(0, 30); ax.set_ylim(0, 2)
ax.set_yticks([1]); ax.set_yticklabels(['M1 视线'])
ax.set_xlabel('时间 (s)')
ax.set_title(f'问题四：三机梯队遮蔽时间轴（总遮蔽 {u4:.2f} s）')
ax.legend(handles=[Patch(fc=c, label=u) for c, u in zip(colors, UIDS)],
          loc='upper right', fontsize=9)
plt.tight_layout()
plt.savefig(BASE + 'fig4_q4_relay.png', dpi=150, bbox_inches='tight')
plt.close()
print(f'u3={u3:.3f} u4={u4:.3f} 两图已更新')
