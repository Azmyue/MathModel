# -*- coding: utf-8 -*-
"""问题一配图：双角条纹周期对比 + 理论预言验证（周期 vs 入射角、vs 折射率）"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, json

matplotlib.font_manager.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
plt.rcParams["font.family"]="WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"]=False
plt.rcParams["mathtext.fontset"]="dejavusans"

t=json.load(open('/mnt/data20g/math-modeling/B2025/results/q2_thickness.json'))

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))

# (a) SiC 双角实测周期 + 理论线
ax=axes[0]
angs=np.linspace(9,16,100)
SIC_LAM=np.array([2.5,3,3.5,4,5,6,8,10,12,16,20,25])
SIC_N=np.array([2.686,2.663,2.645,2.634,2.620,2.612,2.603,2.598,2.594,2.589,2.586,2.583])
d_ref=7.705
def period(ang,d):
    n=np.interp(1e4/2400., SIC_LAM, SIC_N)  # mid-band n ≈ 2.60
    st=np.sin(np.radians(ang))/n; ct=np.sqrt(1-st*st)
    return 1/(2*n*d*ct)
ax.plot(angs, period(angs,d_ref), 'b-', lw=1.5, label='理论预测（式 12）')
for att,c,m,lab in [(1,'crimson','o','附件1 (10°)'),(2,'darkgreen','s','附件2 (15°)')]:
    dnu=t[str(att)]['dnu_median']
    ax.plot([10 if att==1 else 15],[dnu], m, color=c, ms=9, label=lab+' 实测')
    ax.annotate(f'{dnu:.1f}', (10 if att==1 else 15, dnu), textcoords='offset points',
                xytext=(8,-12), fontsize=10, color=c)
ax.set_xlabel('入射角 $\\theta_i$ (°)'); ax.set_ylabel('条纹周期 $\\Delta\\tilde\\nu$ (cm$^{-1}$)')
ax.set_title('(a) 条纹周期随入射角的变化：几何预言与实测对照', fontsize=11)
ax.legend(fontsize=9); ax.grid(alpha=0.3)

# (b) 四组数据的 周期-厚度 反比关系（log-log 应为斜率 -1）
ax=axes[1]
pts=[]
for att,mat,ang in [(1,'SiC',243.47),(2,'SiC',244.43),(3,'Si',438.73),(4,'Si',437.28)]:
    d=t[str(att)]['d_per_pair_um'] if str(att) in t else None
    pts.append((ang,243.47 if att==1 else (244.43 if att==2 else (438.73 if att==3 else 437.28)),
                t[str(att)]['d_per_pair_um'], mat))
for mat,c,m in [('SiC','crimson','o'),('Si','teal','s')]:
    xs=[p[1] for p in pts if p[3]==mat]; ys=[p[2] for p in pts if p[3]==mat]
    ax.scatter(xs,ys,c=c,marker=m,s=70,label=mat,zorder=3)
for ang,dnu,d,mat in pts:
    ax.annotate(f'{mat} {int(ang)}°\n{d:.2f}μm',(dnu,d),textcoords='offset points',
                xytext=(6,6),fontsize=9)
ax.set_xlabel('条纹周期 $\\Delta\\tilde\\nu$ (cm$^{-1}$)'); ax.set_ylabel('反演厚度 $\\hat d$ (μm)')
ax.set_title('(b) 周期–厚度反比关系：$d\\propto 1/\\Delta\\tilde\\nu$', fontsize=11)
xx=np.linspace(min(p[1] for p in pts)*0.95,max(p[1] for p in pts)*1.05,50)
ax.plot(xx, np.mean([p[2] for p in pts])*np.mean([p[1] for p in pts])/xx, 'k--', lw=1,
        label='反比参考线', zorder=1)
ax.legend(fontsize=9); ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig('/mnt/data20g/math-modeling/B2025/paper/fig_q1_prediction.png', dpi=200, bbox_inches='tight')
print('saved fig_q1_prediction.png')
