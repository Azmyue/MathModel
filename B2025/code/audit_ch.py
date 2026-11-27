# -*- coding: utf-8 -*-
"""审计：各章起止页 + 每章图数"""
import pymupdf, re
doc = pymupdf.open('/mnt/data20g/math-modeling/B2025/paper/main.pdf')
chapters=['红外干涉测厚共享基座模型','问题一模型建立及求解','问题二模型建立及求解',
          '问题三模型建立及求解','碳化硅多光束影响的评估与消除']
found={}
for pi,page in enumerate(doc):
    t=page.get_text()
    for ch in chapters:
        if ch in t and ch not in found:
            found[ch]=pi+1
order=sorted(found.items(), key=lambda x:x[1])
for i,(ch,p) in enumerate(order):
    end = order[i+1][1]-1 if i+1<len(order) else len(doc)
    print(f"{ch}: p{p}–{end} ({end-p+1}页)")
print('total:', len(doc))
