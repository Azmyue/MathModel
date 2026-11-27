# -*- coding: utf-8 -*-
"""模型建立章配图：三层结构双光束干涉几何示意图"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch
import numpy as np

matplotlib.font_manager.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')
plt.rcParams["font.family"]="WenQuanYi Zen Hei"
plt.rcParams["axes.unicode_minus"]=False
plt.rcParams["mathtext.fontset"]="dejavusans"

fig, ax = plt.subplots(figsize=(9, 5.2))

# layers
ax.add_patch(mpatches.Rectangle((0, 0), 10, 2.2, fc='#dbe9f6', ec='k', lw=1.2))   # substrate
ax.add_patch(mpatches.Rectangle((0, 2.2), 10, 2.0, fc='#e8f4ea', ec='k', lw=1.2)) # epi
ax.add_patch(mpatches.Rectangle((0, 4.2), 10, 3.0, fc='#fdf6ec', ec='k', lw=1.2)) # air
ax.text(0.25, 7.0, '空气 ($n_0=1$)', fontsize=11)
ax.text(0.25, 3.05, '外延层 (厚 $d$, 折射率 $n(\\lambda)$)', fontsize=11)
ax.text(0.25, 0.95, '衬底 (重掺杂, $n_s$)', fontsize=11)

th_i = np.radians(38)
th_t = np.radians(22)
x0 = 4.0          # surface reflection point
xt = x0 + 2.2*np.tan(th_t)  # transmission point on surface

# incident ray to surface reflection point
ax.annotate('', xy=(x0,4.2), xytext=(x0-3*np.tan(th_i),7.2),
            arrowprops=dict(arrowstyle='-|>', color='crimson', lw=1.8))
ax.text(x0-3.15*np.tan(th_i), 7.28, '入射红外光 $\\theta_i$', fontsize=11, color='crimson')

# beam 1: reflected at surface
ax.annotate('', xy=(x0+3*np.tan(th_i),7.2), xytext=(x0,4.2),
            arrowprops=dict(arrowstyle='-|>', color='crimson', lw=1.8))
ax.text(x0+2.0*np.tan(th_i), 6.35, '光束1：表面反射 $r_{01}$', fontsize=10, color='crimson')

# refracted ray to substrate interface and back (beam 2)
xb = xt + 2.2*np.tan(th_t)
ax.plot([xt, xb], [4.2, 2.2], color='teal', lw=1.8)
ax.plot([xb, xt], [2.2, 4.2], color='teal', lw=1.8, ls='--')
ax.annotate('', xy=(xt+3.4*np.tan(th_t), 7.2), xytext=(xt,4.2),
            arrowprops=dict(arrowstyle='-|>', color='teal', lw=1.8))
ax.text(xt+1.2*np.tan(th_t), 5.55, '光束2：界面反射 $r_{12}$\n（往返光程差 $\\Delta L=2nd\\cos\\theta_t$）',
        fontsize=10, color='teal')

# thickness d annotation
ax.annotate('', xy=(9.0,2.2), xytext=(9.0,4.2), arrowprops=dict(arrowstyle='<->', color='k', lw=1.4))
ax.text(9.12, 3.05, '$d$', fontsize=13)
# angle marks
ax.text(x0-0.75, 4.42, '$\\theta_t$', fontsize=11)
ax.text(x0-0.72, 4.02, '', fontsize=11)

ax.set_xlim(-0.3, 10.3); ax.set_ylim(0, 7.6)
ax.axis('off')
plt.tight_layout()
plt.savefig('/mnt/data20g/math-modeling/B2025/paper/fig_b0_geometry.png', dpi=200, bbox_inches='tight')
print('saved fig_b0_geometry.png')
EOF_MARKER_NOT_NEEDED = True
