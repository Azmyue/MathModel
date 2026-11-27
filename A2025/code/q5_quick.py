
import sys
sys.path.insert(0, '/mnt/data20g/math-modeling/A2025/code')
import numpy as np, json
from fastgeom import *
from scipy.optimize import minimize

tab = json.load(open('/mnt/data20g/math-modeling/A2025/results/single_bomb_table.json'))

def neg_relay(x, uid, mid):
    th, v = x[0], x[1]
    dets = x[2:].reshape(3, 2)
    if not (70 <= v <= 140): return 100.
    P0 = UAVS[uid]
    tds = dets[:,0]-dets[:,1]
    if (tds < -1e-9).any(): return 90.
    if not all(tds[i]+0.999 <= tds[i+1]+1e-9 for i in range(2)): return 80.
    if P0[2] - 0.5*G*dets[:,1].max()**2 <= R_SMOKE: return 70.
    dh = np.array([np.cos(th), np.sin(th), 0.])
    ints = []
    for (t_det, fu) in dets:
        drop = P0 + dh*v*(t_det-fu)
        det = drop + np.array([dh[0]*v*fu, dh[1]*v*fu, -0.5*G*fu**2])
        if det[2] <= R_SMOKE: return 60.
        ints += bomb_intervals(det, t_det, mid, dt=0.02)
    return -union_length(ints)

out={}
for uid, mid in [('FY3','M3'),('FY4','M1'),('FY5','M3'),('FY4','M2'),('FY3','M2'),('FY5','M2')]:
    s = tab[f'{uid}|{mid}']
    th0,v0,t0,f0 = s['theta'],s['v'],s['t_drop']+s['fuse'],s['fuse']
    best=(0.,None)
    for seed in range(4):
        rng=np.random.default_rng(seed)
        tds=np.sort(rng.uniform(max(f0+0.5,t0-8), min(t0+18,MISSILE_T_HIT[mid]-2), 3))
        fus=np.clip(rng.uniform(f0-1.5,f0+2.5,3),1,12)
        x0=np.array([th0+rng.normal(0,0.05), v0]+[val for pair in zip(tds,fus) for val in pair])
        r=minimize(neg_relay,x0,args=(uid,mid),method='Nelder-Mead',
                   options={'maxiter':1200,'fatol':1e-3})
        if -r.fun>best[0]: best=(-r.fun,r.x)
    if best[1] is not None:
        out[f'{uid}|{mid}']={'eff':float(best[0]),'x':best[1].tolist()}
        print(f'{uid}->{mid}: {best[0]:.3f}s', flush=True)
    else:
        print(f'{uid}->{mid}: 无可行', flush=True)

json.dump(out, open('/mnt/data20g/math-modeling/A2025/results/q5_relays_quick.json','w'), indent=1)
print('done')
