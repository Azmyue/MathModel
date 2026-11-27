# -*- coding: utf-8 -*-
import pymupdf
doc = pymupdf.open('/mnt/data20g/math-modeling/B2025/paper/main.pdf')
titles = ['四组实测反射光谱','三层结构双光束干涉几何','模型预言与实测对照','去包络与条纹峰检测',
          '逐峰对局部厚度序列','多光束必要性判据','双光束与 Airy 模型对比']
found = 0
for pi, page in enumerate(doc):
    w = page.rect.width
    for t in titles:
        rects = page.search_for(t)
        if rects and len(t) <= 12:
            r = rects[0]
            cx = (r.x0 + r.x1) / 2
            ok = abs(cx - w/2) < 3
            print(f"p{pi+1} '{t}' {len(t)}ch {'OK' if ok else 'OFF'}")
            found += 1
print('checked', found, 'titles')
