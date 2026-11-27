# -*- coding: utf-8 -*-
"""check: is the caption line '图1␣␣四组实测反射光谱' one line? label may be separate line"""
import pymupdf
doc = pymupdf.open('/mnt/data20g/math-modeling/B2025/paper/main.pdf')
page = doc[4]
for b in page.get_text('dict')['blocks']:
    for l in b.get('lines', []):
        t = ''.join(s['text'] for s in l['spans']).strip()
        if t.startswith('图1') or '四组实测' in t:
            cx = (l['bbox'][0] + l['bbox'][2]) / 2
            print(f"line={t[:26]!r} center={cx:.1f} (page mid={page.rect.width/2:.1f})")
