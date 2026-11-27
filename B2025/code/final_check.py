# -*- coding: utf-8 -*-
"""2025B 终检：摘要双指标/加粗/渐进词/文件名/图表/数字交叉一致"""
import sys, re, glob
sys.path.insert(0, '/home/ubuntu/.hermes/hermes-agent/venv/lib/python3.11/site-packages')
import pymupdf

P = '/mnt/data20g/math-modeling/B2025/paper/'
doc = pymupdf.open(P + 'main.pdf')
print('pages:', doc.page_count)

# 1) 摘要双指标
p1 = doc[0].get_text()
d = doc[0].get_text('dict')
ymax = max(b['bbox'][3] for b in d['blocks'])
fill = ymax / 842 * 100
print(f'摘要填充率: {fill:.0f}% | 关键词在p1: {"关键词" in p1}')

# 2) 加粗数据
bolds = []
for b in d['blocks']:
    for l in b.get('lines', []):
        for s_ in l['spans']:
            if 'Bold' in s_['font'] and s_['text'].strip() and s_['text'].strip() not in ('摘', '要', '关键词：'):
                bolds.append(s_['text'].strip())
print('p1 加粗片段:', bolds)

# 3) 渐进词 + 文件名泄漏（tex源）
bad = ['首先', '其次', '再次', '然后', '接着', '.xlsx', '.json', '.py']
hits = []
for f in glob.glob(P + 'sections/*.tex'):
    s = open(f).read()
    for w in bad:
        if w in s:
            hits.append((f.split('/')[-1], w))
print('违禁词残留:', hits or '无')

# 4) 图表统计
figs = sum(open(f).read().count('includegraphics') for f in glob.glob(P+'sections/*.tex'))
tabs = sum(open(f).read().count(r'\begin{table}') for f in glob.glob(P+'sections/*.tex'))
img_dist = [(p+1, len(doc[p].get_images())) for p in range(doc.page_count) if doc[p].get_images()]
print(f'图: tex引用{figs} / PDF嵌入{sum(n for _,n in img_dist)} (页{[p for p,_ in img_dist]}) | 表: {tabs}')

# 5) 数字交叉一致
full = '\n'.join(doc[p].get_text() for p in range(doc.page_count))
for k in ["7.83", "7.71", "7.95", "3.37", "3.38", "3.365", "3.379", "3.09", "0.42", "243.5", "438"]:
    print(k, full.count(k), end=' | ')
print()
