# -*- coding: utf-8 -*-
"""bug修复后的 Q3 / Q4 重跑（DE全局 + NM精化）"""
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np
from fastgeom import *
from scipy.optimize import differential_evolution, minimize

WHICH = sys.argv[1] if len(sys.argv) > 1 else 'q3'


def make_neg(uids, n_bombs_per_uid, dt):
    """uids: 无人机列表; n_bombs_per_uid: 每架弹数(同数)。共享theta,v。
    x = [th, v] + per-uid per-bomb (td, fu)"""
    n_dim = 2 + len(uids)*n_bombs_per_uid*2
    def unpack(x):
        th, v = x[0], x[1]
        rest = x[2:].reshape(len(uids), n_bombs_per_uid, 2)
        return th, v, rest
    def neg(x):
        th, v, rest = unpack(x)
        if not (70 <= v <= 140): return 100.
        ints = []
        for ui, uid in enumerate(uids):
            P0 = UAVS[uid]
            dh = np.array([np.cos(th), np.sin(th), 0.])
            tds = rest[ui,:,0]; fus = rest[ui,:,1]
            if (tds < -1e-9).any() or (fus < 0.2).any(): return 90.
            if not all(tds[i]+1 <= tds[i+1]+1e-9 for i in range(len(tds)-1)): return 80.
            if P0[2]-0.5*G*fus.max()**2 <= R_SMOKE: return 70.
            for td, fu in rest[ui]:
                drop = P0+dh*v*td
                det = drop+np.array([dh[0]*v*fu,dh[1]*v*fu,-0.5*G*fu**2])
                if det[2] <= R_SMOKE: return 60.
                ints += bomb_intervals(det, td+fu, 'M1', dt)
        return -union_length(ints)
    return neg, unpack


if WHICH == 'q3':
    neg, unpack = make_neg(['FY1'], 3, 0.02)
    bounds = [(np.pi-0.5, np.pi+0.5), (70, 140)] + \
             [(0., 12.), (0.3, 14.)]*3
    # 排序约束在neg里检查；bounds让td大致递增区间重叠即可
    res = differential_evolution(neg, bounds, seed=5, maxiter=150, popsize=30,
                                 tol=1e-3, polish=False, workers=1,
                                 updating='immediate')
    print('Q3 DE:', -res.fun)
    r = minimize(neg, res.x, method='Nelder-Mead',
                 options={'maxiter':3000,'xatol':1e-3,'fatol':1e-4})
    print('Q3 NM(dt=0.02):', -r.fun)

    neg_fine, _ = make_neg(['FY1'], 3, 0.004)
    r2 = minimize(neg_fine, r.x, method='Nelder-Mead',
                  options={'maxiter':4000,'xatol':5e-4,'fatol':1e-4})
    th, v, rest = unpack(r2.x)
    print(f'\n=== Q3 最终: {-r2.fun:.3f}s === th={np.degrees(th)%360:.2f}° v={v:.2f}')
    dh = np.array([np.cos(th),np.sin(th),0.])
    tot=[]
    for i,(td,fu) in enumerate(rest[0],1):
        drop=UAVS['FY1']+dh*v*td
        det=drop+np.array([dh[0]*v*fu,dh[1]*v*fu,-0.5*G*fu**2])
        ii=bomb_intervals(det,td+fu,'M1',dt=0.002)
        tot+=ii
        print(f'弹{i}: 投放{td:.3f}s 起爆{td+fu:.3f}s@({det[0]:.0f},{det[1]:.0f},{det[2]:.0f}) '
              f'区间{[(round(a,2),round(b,2)) for a,b in ii]}')
    print(f'总遮蔽: {union_length(tot):.3f}s')

elif WHICH == 'q4':
    # 三机各一枚，独立参数（不共享航向）
    uids = ['FY1','FY2','FY3']
    def neg_q4(x, dt=0.02):
        ints=[]
        for i,uid in enumerate(uids):
            th,v,td,fu = x[4*i:4*i+4]
            if not (70<=v<=140): return 100.
            P0=UAVS[uid]
            if fu<0.2 or td<0 or P0[2]-0.5*G*fu**2<=R_SMOKE: return 90.
            dh=np.array([np.cos(th),np.sin(th),0.])
            drop=P0+dh*v*td
            det=drop+np.array([dh[0]*v*fu,dh[1]*v*fu,-0.5*G*fu**2])
            if det[2]<=R_SMOKE: return 60.
            ints+=bomb_intervals(det,td+fu,'M1',dt)
        return -union_length(ints)

    bounds=[]
    for uid in uids:
        bounds+=[(0,2*np.pi),(70,140),(0.,18.),(0.3,20.)]
    res=differential_evolution(neg_q4,bounds,seed=9,maxiter=200,popsize=32,
                               tol=1e-3,polish=False,workers=1,updating='immediate')
    print('Q4 DE:', -res.fun)
    r=minimize(neg_q4,res.x,method='Nelder-Mead',
               options={'maxiter':5000,'xatol':5e-4,'fatol':1e-4})
    print('Q4 NM(dt=0.02):',-r.fun)

    def neg_fine(x):
        return neg_q4(x, dt=0.004)
    r2=minimize(neg_fine,r.x,method='Nelder-Mead',
                options={'maxiter':6000,'xatol':3e-4,'fatol':1e-4})
    print(f'\n=== Q4 最终: {-r2.fun:.3f}s ===')
    tot=[]
    for i,uid in enumerate(uids):
        th,v,td,fu=r2.x[4*i:4*i+4]
        P0=UAVS[uid]
        dh=np.array([np.cos(th),np.sin(th),0.])
        drop=P0+dh*v*td
        det=drop+np.array([dh[0]*v*fu,dh[1]*v*fu,-0.5*G*fu**2])
        ii=bomb_intervals(det,td+fu,'M1',dt=0.002)
        tot+=ii
        print(f'{uid}: th={np.degrees(th)%360:.1f}° v={v:.1f} 投放{td:.3f}s '
              f'起爆{td+fu:.3f}s@({det[0]:.0f},{det[1]:.0f},{det[2]:.0f}) '
              f'区间{[(round(a,2),round(b,2)) for a,b in ii]}')
    print(f'总遮蔽: {union_length(tot):.3f}s')
