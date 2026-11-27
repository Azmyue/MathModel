# -*- coding: utf-8 -*-
"""诊断全谱拟合失配：自由振幅+相位偏移的线性化最小二乘"""
import numpy as np, pandas as pd
from scipy.signal import savgol_filter, find_peaks, medfilt
from scipy.optimize import minimize_scalar

df = pd.read_excel('data/附件1.xlsx')
wn = df.iloc[:,0].values.astype(float); rf = df.iloc[:,1].values.astype(float)
mask=(wn>=1000)&(rf<=60); w,r = wn[mask], rf[mask]
base = medfilt(r, kernel_size=2001)
osc = (r-base)/base
osc_s = savgol_filter(osc,31,3)
pk,_ = find_peaks(osc_s, prominence=0.3*osc.std(), distance=50)
pw = w[pk]
print("first peaks:", pw[:5], "| median period:", round(float(np.median(np.diff(pw))),2))

SIC_LAM = np.array([2.5,3,3.5,4,5,6,8,10,12,16,20,25])
SIC_N   = np.array([2.686,2.663,2.645,2.634,2.620,2.612,2.603,2.598,2.594,2.589,2.586,2.583])
def n_of(nu): return np.interp(1e4/nu, SIC_LAM, SIC_N)

st = np.sin(np.radians(10))/n_of(w); ct=np.sqrt(1-st*st)

def sse(d):
    ph = 4*np.pi*n_of(w)*d*ct*w
    M = np.vstack([np.cos(ph), np.sin(ph), np.ones_like(ph)]).T
    coef,_,_,_ = np.linalg.lstsq(M, osc, rcond=None)
    resid = M@coef - osc
    return float(resid@resid)

res = minimize_scalar(sse, bounds=(7.0,9.0), method='bounded', options={'xatol':1e-8})
print("full-spectrum LS (free amp/phase/offset): d =", round(float(res.x),4), "um")

# grid check around
for d in [7.6,7.7,7.77,7.83,7.95]:
    print(d, "->", round(sse(d),2))
