# -*- coding: utf-8 -*-
"""问题三配图：Fresnel 系数与多光束必要性判据曲线（Δd/d 随 |r01r12| 变化 + 三类界面位置标注）"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

matplotlib.font_manager.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
plt.rcParams["font.family"]="WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"]=False
plt.rcParams["mathtext.fontset"]="dejavusans"
plt.rcParams["mathtext.default"]="regular"

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))

# (a) Airy vs 双光束条纹线型（弱/强界面）
ax=axes[0]
nu=np.linspace(-np.pi,np.pi,800)
def airy(dlt,r01,r12):
    return np.abs((r01+r12*np.exp(1j*dlt))/(1+r01*r12*np.exp(1j*dlt)))**2
r01=-0.548
for r12,c,lab,ls in [(0.018,'teal','透明区 $|r_{12}|$=0.018','-'),(0.50,'crimson','强界面 $|r_{12}|$=0.50','--')]:
    R=airy(nu,r01,r12)
    Rn=(R-R.min())/(R.max()-R.min())
    ax.plot(nu,Rn,ls,color=c,lw=1.6,label='Airy '+lab)
R2=r01**2+0.018**2+2*r01*0.018*np.cos(nu); R2n=(R2-R2.min())/(R2.max()-R2.min())
ax.plot(nu,R2n,'k:',lw=1.4,label='双光束（透明区）')
ax.set_xlabel('相位差 $\\delta$ (rad)'); ax.set_ylabel('归一化反射率')
ax.set_title('(a) Airy 与双光束条纹线型对比', fontsize=11)
ax.legend(fontsize=9); ax.grid(alpha=0.3)

# (b) 厚度误差 Δd/d ~ |r01r12| 曲线（式 21）+ 三类界面标注
ax=axes[1]
q=np.linspace(1e-4,0.9,500)
m=20
err=q**2/(2*np.pi*m*(1-q**2))*100   # percent
ax.semilogy(q,err,'b-',lw=1.6,label='$\\Delta d/d$ 上界（式~21，$m=20$）')
ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p: f'{v:g}'))
ax.yaxis.set_minor_formatter(FuncFormatter(lambda v,p: ''))
marks=[(0.010,'Si/SiC 透明区\n$<10^{-4}\\%$', 'teal','o'),
       (0.096,'SiC Restrahlen 带\n$\\sim10^{-2}\\%$','orange','s')]
for qv,lab,c,mk in marks:
    ev=qv**2/(2*np.pi*m*(1-qv**2))*100
    ax.scatter([qv],[ev],c=c,marker=mk,s=80,zorder=3)
    ax.annotate(lab,(qv,ev),textcoords='offset points',xytext=(10,10),fontsize=9,color=c)
ax.axhline(0.1,color='gray',ls='--',lw=1)
ax.text(0.32,0.13,'工程可忽略阈 0.1%',fontsize=9,color='gray')
ax.set_xlabel('界面反射系数积 $|r_{01}r_{12}|$'); ax.set_ylabel('厚度相对偏差 (%)')
ax.set_title('(b) 多光束必要性判据：误差随界面强度二次增长', fontsize=11)
ax.legend(fontsize=9); ax.grid(alpha=0.3, which='both')

plt.tight_layout()
plt.savefig('/mnt/data20g/math-modeling/B2025/paper/fig_q3_criterion.png', dpi=200, bbox_inches='tight')
print('saved fig_q3_criterion.png')
