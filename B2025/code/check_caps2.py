# -*- coding: utf-8 -*-
"""check caption line centering properly: find the full line containing the title text"""
import pymupdf
doc = pymupdf.open('/mnt/data20g/math-modeling/B2025/paper/main.pdf')
titles = ['四组实测反射光谱','三层结构双光束干涉几何','模型预言与实测对照','去包络与条纹峰检测',
          '逐峰对局部厚度序列','多光束必要性判据','双光束与 Airy 模型对比']
for pi, page in enumerate(doc):
    w = page.rect.width
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            for title in titles:
                if t == title or (title.startswith(t) and len(t) > 4):
                    cx = (l['bbox'][0] + l['bbox'][2]) / 2
                    ok = abs(cx - w/2) < 3
                    print(f"p{pi+1} '{t}' {len(t)}ch {'OK' if ok else 'OFF'}")
