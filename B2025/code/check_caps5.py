# -*- coding: utf-8 -*-
"""check all captions: label+title same line, centered, title <=10ch"""
import pymupdf
doc = pymupdf.open('/mnt/data20g/math-modeling/B2025/paper/main.pdf')
print('pages:', len(doc))
for pi, page in enumerate(doc):
    w = page.rect.width
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            if (t.startswith('图') or t.startswith('表')) and len(t) > 2 and t[1].isdigit() and len(t) < 30:
                cx = (l['bbox'][0] + l['bbox'][2]) / 2
                ok = abs(cx - w/2) < 3
                print(f"p{pi+1} {'OK ' if ok else 'OFF'} {len(t)}ch: {t!r}")
