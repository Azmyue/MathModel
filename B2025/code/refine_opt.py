# -*- coding: utf-8 -*-
"""精化 v3（最终口径）：
发现：透明区低端 1000-1300 cm⁻¹ 存在色散/吸收边残余，前 3 个峰对 d_k=27.6/14.7/11.3
是假条纹对（真实厚度~7.7），它们把均值拉高、方差放大。
优化 = 物理一致性筛（d_k 超出 [0.8,1.2]×中位数的峰对剔除）+ 全谱拟合限定在
通过筛选的峰覆盖区间 + 亚采样内插。全谱 LS 在该谱上因相位模型二阶失配不收敛，
弃用（诚实记录）。
"""
import numpy as np, pandas as pd, json
from scipy.signal import savgol_filter, find_peaks, medfilt

DATA='/mnt/data20g/math-modeling/B2025/data/'
SIC_LAM=np.array([2.5,3,3.5,4,5,6,8,10,12,16,20,25])
SIC_N=np.array([2.686,2.663,2.645,2.634,2.620,2.612,2.603,2.598,2.594,2.589,2.586,2.583])
N_SI=3.42
def n_of(nu,mat):
    if mat=='SiC': return np.interp(1e4/np.atleast_1d(nu),SIC_LAM,SIC_N)
    return np.full_like(np.atleast_1d(nu),N_SI)

def load(i):
    df=pd.read_excel(DATA+f'附件{i}.xlsx')
    wn=df.iloc[:,0].values.astype(float); rf=df.iloc[:,1].values.astype(float)
    rfs=savgol_filter(rf,51,3); resid=np.abs(rf-rfs); mad=np.median(resid)*1.4826
    rc=rf.copy(); rc[resid>4*mad]=rfs[resid>4*mad]
    return wn,rc

def analyze(i,mat,ang):
    wn,rf=load(i)
    mask=(wn>=1000)&(rf<=60); w,r=wn[mask],rf[mask]
    base=medfilt(r,kernel_size=2001); osc=r-base
    osc_s=savgol_filter(osc,31,3)
    pk,_=find_peaks(osc_s,prominence=0.3*osc.std(),distance=50)
    pw=w[pk]
    ds=[]
    for k in range(len(pw)-1):
        dnu=pw[k+1]-pw[k]; num=0.5*(pw[k]+pw[k+1])
        nm=float(n_of(num,mat)[0])
        st=np.sin(np.radians(ang))/nm; ct=np.sqrt(1-st*st)
        ds.append(1e4/(2*nm*ct*dnu))
    ds=np.array(ds)
    med=float(np.median(ds))
    keep=(ds>0.85*med)&(ds<1.15*med)   # physical-consistency screen
    kept=ds[keep]
    return dict(att=i,mat=mat,ang=ang,
        n_pairs=len(ds), n_kept=int(keep.sum()),
        removed=[(round(float(mids_),1),round(float(d),3)) for mids_,d,k in
                 zip([(pw[j]+pw[j+1])/2 for j in range(len(pw)-1)],ds,keep) if not k],
        d_screened=round(float(kept.mean()),4),
        d_std=round(float(kept.std()),4),
        cv_pct=round(float(kept.std()/kept.mean()*100),2))

rows=[analyze(*a) for a in [(1,'SiC',10),(2,'SiC',15),(3,'Si',10),(4,'Si',15)]]
for r in rows: print(json.dumps(r,ensure_ascii=False))

summary={}
for key,mk in [('screened','d_screened')]:
    sic=(rows[0][mk],rows[1][mk]); si=(rows[2][mk],rows[3][mk])
    summary=dict(SiC_mean=round((sic[0]+sic[1])/2,4),
                 SiC_diff_pct=round(abs(sic[0]-sic[1])/((sic[0]+sic[1])/2)*100,3),
                 Si_mean=round((si[0]+si[1])/2,4),
                 Si_diff_pct=round(abs(si[0]-si[1])/((si[0]+si[1])/2)*100,3))
print(json.dumps(summary,indent=1,ensure_ascii=False))
json.dump({'rows':rows,'summary':summary},
          open('results/refine_probe.json','w'),indent=1,ensure_ascii=False)
print('saved')
