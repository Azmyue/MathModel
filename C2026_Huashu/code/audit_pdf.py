import fitz # PyMuPDF
from pathlib import Path
import re

pdf_path = "/mnt/data20g/math-modeling/C2026_Huashu/paper/main.pdf"
doc = fitz.open(pdf_path)
print(f"Total Pages: {len(doc)}")

# Page 1 (Abstract audit)
p1 = doc[0]
text_p1 = p1.get_text()
print("--- Page 1 text snippet ---")
print(text_p1[:400])
print("...")
print(text_p1[-400:])

print("\n--- Key checks on Page 1 ---")
print("Has '摘' and '要':", '摘' in text_p1 and '要' in text_p1)
print("Has '关键词':", '关键词' in text_p1)

# Check page allocation across sections
print("\n--- Section page breakdown ---")
for i, page in enumerate(doc):
    t = page.get_text()
    headings = re.findall(r'([一二三四五六七八九十]+、[^\n]+)', t)
    if headings:
        print(f"Page {i+1}: {headings}")
    subheadings = re.findall(r'(\d+\.\d+\s+[^\n]+)', t)
    if subheadings:
        print(f"Page {i+1} (sub): {subheadings[:3]}")
