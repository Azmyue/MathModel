# -*- coding: utf-8 -*-
"""diagnose: print caption line bbox vs page width"""
import pymupdf
doc = pymupdf.open('/mnt/data20g/math-modeling/B2025/paper/main.pdf')
page = doc[4]
w = page.rect.width
print('page width:', w)
for b in page.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        t = ''.join(s['text'] for s in l['spans']).strip()
        if '四组实测反射光谱' in t:
            cx = (l['bbox'][0] + l['bbox'][2]) / 2
            print(repr(t[:30]), '| bbox x0,x1:', round(l['bbox'][0],1), round(l['bbox'][2],1), '| center:', round(cx,1))
