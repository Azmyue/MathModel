# -*- coding: utf-8 -*-
"""诊断2：为什么全谱LS不收敛到峰值法结果？
检查：在 d=7.705（峰值法）处，模型相位在实测峰位上是否取极大。
若不是整周模糊问题，则可能是色散/角度项导致相位随波数的二阶失配。
"""
import numpy as np, pandas as pd
from scipy.signal import savgol_filter, find_peaks, medfilt

df = pd.read_excel('data/附件1.xlsx')
wn=df.iloc[:,0].values.astype(float); rf=df.iloc[:,1].values.astype(float)
mask=(wn>=1000)&(rf<=60); w,r=wn[mask],rf[mask]
base=medfilt(r,kernel_size=2001); osc=r-base
osc_s=savgol_filter(osc,31,3)
pk,_=find_peaks(osc_s,prominence=0.3*osc.std(),distance=50)
pw=w[pk]

SIC_LAM=np.array([2.5,3,3.5,4,5,6,8,10,12,16,20,25])
SIC_N=np.array([2.686,2.663,2.645,2.634,2.620,2.612,2.603,2.598,2.594,2.589,2.586,2.583])
def n_of(nu): return np.interp(1e4/nu,SIC_LAM,SIC_N)

d=7.705
nm=n_of(w); st=np.sin(np.radians(10))/nm; ct=np.sqrt(1-st*st)
phase=4*np.pi*nm*d*ct*w  # radians
idx=np.searchsorted(w,pw)
ph_at_pk=phase[idx]/(2*np.pi)
print("phase(cycles) at measured peaks:")
for p,k in zip(pw,ph_at_pk): print(f"  nu={p:8.1f} phase={k:10.3f}")
# if these are near integers -> model matches peaks at this d
diffs=ph_at_pk-np.round(ph_at_pk)
print("max |phase - integer| =", round(float(np.max(np.abs(diffs))),4))
# effective period check: is delta linear in nu? group delay:
gd=np.diff(phase[idx])/(2*np.pi*np.diff(pw))
print("effective cycles per cm^-1 between peaks:", np.round(gd,4))
