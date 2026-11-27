#!/usr/bin/env python3
"""CUMCM LaTeX → Word (.docx): 国赛体例 + OMML 公式。

TikZ 流程图无法进 Word 矢量，会留「见 PDF 版」占位；正文、表、公式进 docx。
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, Twips

ROOT = Path("/mnt/data20g/math-modeling")
PANDOC = Path(os.environ.get("PANDOC", ROOT / "opt" / "pandoc"))
REF_DOC = ROOT / "skills" / "paper-writing-templates" / "templates" / "cumcm-word-reference.docx"
CN = "零一二三四五六七八九十"


def cn_num(n: int) -> str:
    if n <= 0:
        return str(n)
    if n <= 10:
        return CN[n]
    if n < 20:
        return "十" + (CN[n - 10] if n > 10 else "")
    if n < 100:
        tens, ones = divmod(n, 10)
        return CN[tens] + "十" + (CN[ones] if ones else "")
    return str(n)


def _set_run_font(run, ascii_name: str, east_asia: str, size_pt: float | None = None, bold=None):
    run.font.name = ascii_name
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.font.bold = bold
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = r.makeelement(qn("w:rFonts"), {})
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_name)
    rFonts.set(qn("w:hAnsi"), ascii_name)
    rFonts.set(qn("w:eastAsia"), east_asia)
    rFonts.set(qn("w:cs"), ascii_name)


def _style_font(style, ascii_name: str, east_asia: str, size_pt: float, bold=False):
    style.font.name = ascii_name
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        from docx.oxml import OxmlElement

        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_name)
    rFonts.set(qn("w:hAnsi"), ascii_name)
    rFonts.set(qn("w:eastAsia"), east_asia)
    rFonts.set(qn("w:cs"), ascii_name)


def build_reference_doc(path: Path) -> Path:
    """国赛 Word 参考文档：A4、2.5cm、宋体/黑体、1.5 倍行距、首行缩进 2 字。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)

    normal = doc.styles["Normal"]
    _style_font(normal, "Times New Roman", "宋体", 12, bold=False)
    pf = normal.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.first_line_indent = Cm(0.74)  # 约 2 个汉字
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)

    for name, size, center, indent, space_before, space_after, east in [
        ("Title", 22, True, 0, 0, 12, "黑体"),
        ("Heading 1", 16, True, 0, 18, 12, "黑体"),
        ("Heading 2", 14, False, 0, 12, 8, "黑体"),
        ("Heading 3", 12, False, 0, 8, 6, "黑体"),
    ]:
        try:
            st = doc.styles[name]
        except KeyError:
            continue
        _style_font(st, "Times New Roman", east, size, bold=True)
        st.paragraph_format.first_line_indent = Cm(indent)
        st.paragraph_format.space_before = Pt(space_before)
        st.paragraph_format.space_after = Pt(space_after)
        st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        if center:
            st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # seed paragraphs so pandoc picks styles
    t = doc.add_paragraph("国赛 Word 参考标题", style="Title")
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("一、问题重述", style="Heading 1")
    doc.add_paragraph("1.1 问题分析", style="Heading 2")
    doc.add_paragraph("1.1.1 问题特征", style="Heading 3")
    p = doc.add_paragraph("正文示例。首行缩进两字，1.5 倍行距，公式在正文中以 OMML 呈现。")
    p.style = doc.styles["Normal"]
    doc.save(path)
    return path


def _brace_arg(text: str, cmd: str) -> str | None:
    token = cmd + "{"
    i = text.find(token)
    if i < 0:
        return None
    i += len(token)
    depth = 1
    j = i
    while j < len(text) and depth:
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
        j += 1
    return text[i : j - 1]


def _find_xelatex() -> str:
    env = os.environ.get("XELATEX")
    if env and Path(env).exists():
        return env
    w = shutil.which("xelatex")
    if w:
        return w
    cand = Path.home() / ".TinyTeX/bin/x86_64-linux/xelatex"
    if cand.exists():
        return str(cand)
    raise SystemExit("找不到 xelatex，无法把流程图编进 Word")


def _crop_whitespace(src: Path, dst: Path, pad: int = 18) -> None:
    from PIL import Image
    import numpy as np

    img = Image.open(src).convert("RGB")
    arr = np.asarray(img)
    mask = np.any(arr < 248, axis=2)
    if not mask.any():
        img.save(dst, "PNG")
        return
    ys, xs = np.where(mask)
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0 = max(0, y0 - pad)
    x0 = max(0, x0 - pad)
    y1 = min(arr.shape[0], y1 + pad)
    x1 = min(arr.shape[1], x1 + pad)
    img.crop((x0, y0, x1, y1)).save(dst, "PNG")


def compile_tikz_figures(tex: Path, out_dir: Path) -> list[dict]:
    """把每个 figure+tikzpicture 编成约 300dpi PNG，供 Word 嵌入。"""
    import fitz

    text = tex.read_text(encoding="utf-8")
    xelatex = _find_xelatex()
    out_dir.mkdir(parents=True, exist_ok=True)
    jobs = []
    pos = 0
    n = 0
    while True:
        a = text.find(r"\begin{figure}", pos)
        if a < 0:
            break
        b = text.find(r"\end{figure}", a)
        if b < 0:
            break
        b += len(r"\end{figure}")
        block = text[a:b]
        pos = b
        if r"\begin{tikzpicture}" not in block:
            continue
        n += 1
        t0 = block.find(r"\begin{tikzpicture}")
        t1 = block.find(r"\end{tikzpicture}") + len(r"\end{tikzpicture}")
        tikz = block[t0:t1]
        cap = _brace_arg(block, r"\caption") or f"图{n}"
        stem = f"word-fig-{n:02d}"
        work = out_dir / f"_{stem}"
        work.mkdir(exist_ok=True)
        src = work / "fig.tex"
        src.write_text(
            "\\documentclass{article}\n"
            "\\usepackage[UTF8,fontset=fandol]{ctex}\n"
            "\\usepackage[paperwidth=28cm,paperheight=18cm,margin=0.6cm]{geometry}\n"
            "\\usepackage{amsmath,amssymb,bm}\n"
            "\\usepackage{tikz}\n"
            "\\usetikzlibrary{arrows.meta,positioning,shapes.geometric,calc,fit,backgrounds}\n"
            "\\pagestyle{empty}\n"
            "\\begin{document}\n"
            "\\noindent\n"
            f"{tikz}\n"
            "\\end{document}\n",
            encoding="utf-8",
        )
        log = work / "xelatex.log"
        r = subprocess.run(
            [xelatex, "-interaction=nonstopmode", "-halt-on-error", "fig.tex"],
            cwd=work,
            capture_output=True,
            text=True,
            timeout=120,
        )
        pdf = work / "fig.pdf"
        if r.returncode != 0 or not pdf.exists():
            log.write_text((r.stdout or "") + "\n" + (r.stderr or ""), encoding="utf-8")
            raise SystemExit(f"TikZ 图 {n} 编译失败，见 {log}")
        # 第二次跑一遍，避免部分引用
        subprocess.run(
            [xelatex, "-interaction=nonstopmode", "fig.tex"],
            cwd=work,
            capture_output=True,
            timeout=120,
        )
        doc = fitz.open(pdf)
        page = doc[0]
        pix = page.get_pixmap(matrix=fitz.Matrix(3.5, 3.5), alpha=False)
        raw_png = out_dir / f"{stem}-raw.png"
        pix.save(str(raw_png))
        doc.close()
        png = out_dir / f"{stem}.png"
        _crop_whitespace(raw_png, png)
        raw_png.unlink(missing_ok=True)
        jobs.append({"n": n, "png": png, "caption": cap, "span": (a, b), "stem": stem})
        print(f"fig {n}: {png.name} {png.stat().st_size} bytes  {cap[:40]}", flush=True)
    return jobs


def preprocess_tex(src: Path, dst: Path, fig_dir: Path | None = None) -> None:
    text = src.read_text(encoding="utf-8")
    if fig_dir is not None:
        jobs = compile_tikz_figures(src, fig_dir)
        # 从后往前替换，避免位移
        for job in reversed(jobs):
            a, b = job["span"]
            cap = job["caption"].replace("\n", " ")
            repl = (
                "\\begin{figure}[H]\n\\centering\n"
                f"\\includegraphics[width=0.88\\textwidth]{{{job['png'].name}}}\n"
                f"\\caption{{{cap}}}\n"
                "\\end{figure}\n"
            )
            text = text[:a] + repl + text[b:]
    else:
        text = re.sub(
            r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}",
            r"\\par\\textit{【流程图编译失败】}\\par",
            text,
            flags=re.S,
        )
    text = re.sub(r"\\zihao\{-?\d+\}", "", text)
    text = re.sub(r"\\ctexset\{.*?\n\}", "", text, flags=re.S)
    text = text.replace(
        r"\documentclass[12pt,a4paper,UTF8,fontset=fandol]{ctexart}",
        r"\documentclass[12pt,a4paper]{article}",
    )
    text = text.replace(r"\usepackage{ctex}", "")
    text = text.replace(r"\usepackage{hyperref}", r"\usepackage[hidelinks]{hyperref}")
    text = text.replace(r"\tableofcontents", "")
    dst.write_text(text, encoding="utf-8")


def run_pandoc(tex: Path, out: Path, ref: Path, resource: Path) -> None:
    if not PANDOC.exists():
        raise SystemExit(f"pandoc not found: {PANDOC}")
    cmd = [
        str(PANDOC),
        str(tex),
        "-f", "latex",
        "-t", "docx",
        "-o", str(out),
        "--reference-doc", str(ref),
        "--resource-path", str(resource) + ":" + str(resource / "figures"),
        "--toc",
        "--toc-depth", "2",
        "--standalone",
    ]
    subprocess.run(cmd, check=True)


def postprocess_docx(path: Path) -> None:
    """一级标题加「一、」；东亚字体；正文缩进。"""
    doc = Document(path)
    h1_i = 0
    h2_i = 0
    for p in doc.paragraphs:
        style_name = p.style.name if p.style is not None else ""
        raw = (p.text or "").strip()
        if raw == "Abstract":
            if p.runs:
                p.runs[0].text = "摘要"
                for r in p.runs[1:]:
                    r.text = ""
            else:
                p.add_run("摘要")
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            for run in p.runs:
                _set_run_font(run, "Times New Roman", "黑体", size_pt=16, bold=True)
            continue
        if style_name == "Heading 1":
            raw = p.text.strip()
            # 跳过目录项/Abstract 当一级时
            if raw in ("Abstract", "Contents", "目录", "摘要"):
                continue
            h1_i += 1
            prefix = f"{cn_num(h1_i)}、"
            if not raw.startswith(prefix) and not re.match(r"^[一二三四五六七八九十百]+、", raw):
                if p.runs:
                    p.runs[0].text = prefix + (p.runs[0].text.lstrip() if p.runs[0].text else raw)
                    for r in p.runs[1:]:
                        # 避免重复整段
                        pass
                    # if first run wasn't full text, rebuild
                    full = "".join(r.text or "" for r in p.runs)
                    if not full.startswith(prefix):
                        p.runs[0].text = prefix + raw
                        for r in p.runs[1:]:
                            r.text = ""
                else:
                    p.add_run(prefix + raw)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            h2_i = 0
        elif style_name == "Heading 2":
            h2_i += 1
            raw = p.text.strip()
            prefix = f"{h1_i}.{h2_i} "
            if h1_i and raw and not re.match(r"^\d+\.\d+", raw):
                if p.runs:
                    p.runs[0].text = prefix + (p.runs[0].text or raw)
                    full = "".join(r.text or "" for r in p.runs)
                    if not full.startswith(prefix):
                        p.runs[0].text = prefix + raw
                        for r in p.runs[1:]:
                            r.text = ""
            p.paragraph_format.first_line_indent = Cm(0)
        elif style_name in ("Heading 3", "Title"):
            p.paragraph_format.first_line_indent = Cm(0)
        elif style_name in ("Normal", "First Paragraph", "Body Text"):
            if p.paragraph_format.first_line_indent is None or p.paragraph_format.first_line_indent == 0:
                txt = (p.text or "").strip()
                if txt:
                    p.paragraph_format.first_line_indent = Cm(0.74)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE

        east = "黑体" if style_name in ("Heading 1", "Heading 2", "Heading 3", "Title") else "宋体"
        for run in p.runs:
            _set_run_font(
                run,
                "Times New Roman",
                east,
                size_pt=None,
                bold=True if style_name.startswith("Heading") or style_name == "Title" else None,
            )
            if style_name in ("Heading 1", "Heading 2", "Heading 3", "Title"):
                try:
                    from docx.shared import RGBColor

                    run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
                except Exception:
                    pass

    _style_tables(doc)
    _center_captions(doc)
    _scale_images(doc)
    doc.save(path)


def _set_border(el, edge: str, sz: str = "8", val: str = "single") -> None:
    from docx.oxml import OxmlElement

    b = OxmlElement(f"w:{edge}")
    b.set(qn("w:val"), val)
    b.set(qn("w:sz"), sz)
    b.set(qn("w:space"), "0")
    b.set(qn("w:color"), "000000")
    el.append(b)


def _style_tables(doc) -> None:
    """国赛三线表：顶线、表头下线、底线；无竖线、无底纹；拉满版心。"""
    from docx.oxml import OxmlElement
    from docx.shared import RGBColor

    for table in doc.tables:
        tbl = table._tbl
        tblPr = tbl.tblPr
        if tblPr is None:
            tblPr = OxmlElement("w:tblPr")
            tbl.insert(0, tblPr)
        for tag in ("tblBorders", "tblW", "jc"):
            for old in tblPr.findall(qn(f"w:{tag}")):
                tblPr.remove(old)
        tblW = OxmlElement("w:tblW")
        tblW.set(qn("w:w"), "5000")
        tblW.set(qn("w:type"), "pct")
        tblPr.append(tblW)
        jc = OxmlElement("w:jc")
        jc.set(qn("w:val"), "center")
        tblPr.append(jc)
        borders = OxmlElement("w:tblBorders")
        _set_border(borders, "top", "18")
        _set_border(borders, "bottom", "18")
        _set_border(borders, "left", "0", "nil")
        _set_border(borders, "right", "0", "nil")
        _set_border(borders, "insideH", "0", "nil")
        _set_border(borders, "insideV", "0", "nil")
        tblPr.append(borders)
        nrows = len(table.rows)
        for ri, row in enumerate(table.rows):
            for cell in row.cells:
                tc = cell._tc
                tcPr = tc.get_or_add_tcPr()
                for old in tcPr.findall(qn("w:tcBorders")):
                    tcPr.remove(old)
                for old in tcPr.findall(qn("w:shd")):
                    tcPr.remove(old)
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "auto")
                tcPr.append(shd)
                tcBorders = OxmlElement("w:tcBorders")
                _set_border(tcBorders, "left", "0", "nil")
                _set_border(tcBorders, "right", "0", "nil")
                _set_border(tcBorders, "insideH", "0", "nil")
                _set_border(tcBorders, "insideV", "0", "nil")
                if ri == 0:
                    _set_border(tcBorders, "top", "18")
                    _set_border(tcBorders, "bottom", "12")
                elif ri == nrows - 1:
                    _set_border(tcBorders, "top", "0", "nil")
                    _set_border(tcBorders, "bottom", "18")
                else:
                    _set_border(tcBorders, "top", "0", "nil")
                    _set_border(tcBorders, "bottom", "0", "nil")
                tcPr.append(tcBorders)
                if ri == 0:
                    for p in cell.paragraphs:
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        for run in p.runs:
                            run.bold = True
                            run.font.color.rgb = RGBColor(0, 0, 0)


def _center_captions(doc) -> None:
    from docx.shared import RGBColor

    paras = list(doc.paragraphs)
    fig_i = 0
    tab_i = 0
    for idx, p in enumerate(paras):
        name = p.style.name if p.style is not None else ""
        txt = (p.text or "").strip()
        has_drawing = bool(p._p.xpath(".//*[local-name()='drawing']"))
        # 图：含图的段落下一段多为题注
        if has_drawing and idx + 1 < len(paras):
            nxt = paras[idx + 1]
            ntxt = (nxt.text or "").strip()
            if ntxt and len(ntxt) < 120 and not ntxt.startswith("一、"):
                fig_i += 1
                prefix = f"图{fig_i}  "
                if not ntxt.startswith("图"):
                    if nxt.runs:
                        nxt.runs[0].text = prefix + (nxt.runs[0].text or ntxt)
                    else:
                        nxt.add_run(prefix + ntxt)
                nxt.alignment = WD_ALIGN_PARAGRAPH.CENTER
                nxt.paragraph_format.first_line_indent = Cm(0)
                for run in nxt.runs:
                    run.font.color.rgb = RGBColor(0, 0, 0)
        # 表题：紧挨表格前的短标题，或 Table/图 字样
        if txt.startswith(("Figure", "Table", "图", "表")) or "Caption" in name:
            if p.runs:
                p.runs[0].text = (p.runs[0].text or "").replace("Figure", "图").replace("Table", "表")
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            for run in p.runs:
                run.font.color.rgb = RGBColor(0, 0, 0)

    # 表格：题注通常在表前一段
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    body = doc.element.body
    tab_i = 0
    prev = None
    for child in list(body):
        tag = child.tag.split("}")[-1]
        if tag == "tbl":
            if prev is not None and prev.tag.split("}")[-1] == "p":
                # map to paragraph
                for p in doc.paragraphs:
                    if p._p is prev:
                        raw = (p.text or "").strip()
                        if raw and len(raw) < 80:
                            tab_i += 1
                            if not raw.startswith("表"):
                                if p.runs:
                                    p.runs[0].text = f"表{tab_i}  " + (p.runs[0].text or raw)
                                else:
                                    p.add_run(f"表{tab_i}  " + raw)
                            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                            p.paragraph_format.first_line_indent = Cm(0)
                            for run in p.runs:
                                run.font.color.rgb = RGBColor(0, 0, 0)
                        break
        prev = child


def _scale_images(doc) -> None:
    """插图拉到约版心宽，保持比例，避免缩成邮票。"""
    target = Cm(15.2)
    for shape in doc.inline_shapes:
        try:
            w = shape.width
            h = shape.height
            if not w or not h:
                continue
            if w < target:
                ratio = float(target) / float(w)
                shape.width = int(w * ratio)
                shape.height = int(h * ratio)
            elif w > target:
                ratio = float(target) / float(w)
                shape.width = int(target)
                shape.height = int(h * ratio)
        except Exception:
            continue


def _unlock_and_compat(path: Path) -> None:
    """去掉只读/修订，写成 Word 可直接改的兼容文档。"""
    from zipfile import ZipFile, ZIP_DEFLATED
    from lxml import etree

    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    tmp = path.with_suffix(".docx.unlock")
    with ZipFile(path, "r") as zin, ZipFile(tmp, "w", ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/settings.xml":
                root = etree.fromstring(data)
                for tag in (
                    "documentProtection",
                    "writeProtection",
                    "revisionView",
                    "trackRevisions",
                ):
                    for el in root.findall(f"w:{tag}", ns):
                        parent = el.getparent()
                        if parent is not None:
                            parent.remove(el)
                compat = root.find("w:compat", ns)
                if compat is None:
                    compat = etree.SubElement(root, qn("w:compat"))
                for el in list(compat):
                    if el.tag.endswith("compatSetting") and el.get(qn("w:name")) == "compatibilityMode":
                        compat.remove(el)
                setting = etree.SubElement(compat, qn("w:compatSetting"))
                setting.set(qn("w:name"), "compatibilityMode")
                setting.set(qn("w:uri"), "http://schemas.microsoft.com/office/word")
                setting.set(qn("w:val"), "15")
                data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
            zout.writestr(item, data)
    tmp.replace(path)


def convert(tex: Path, out: Path | None = None, force: bool = False) -> Path:
    tex = tex.resolve()
    if out is None:
        out = tex.with_suffix(".docx")
    out = out.resolve()
    if out.exists() and not force:
        raise SystemExit(
            f"已有 Word 稿 {out}（可能含你的手工修改）。\n"
            f"交稿以 docx 为准，直接用 WPS/Word 打开改。\n"
            f"若确定用 tex 整份重出，加 --force。"
        )
    if not REF_DOC.exists():
        build_reference_doc(REF_DOC)
    with tempfile.TemporaryDirectory(prefix="tex2docx-") as tmp:
        tmp_p = Path(tmp)
        work = tmp_p / "work"
        work.mkdir()
        preprocess_tex(tex, work / "paper.tex", fig_dir=work)
        fig = tex.parent / "figures"
        if fig.is_dir():
            shutil.copytree(fig, work / "figures", dirs_exist_ok=True)
        tmp_out = work / "out.docx"
        run_pandoc(work / "paper.tex", tmp_out, REF_DOC, work)
        shutil.copy2(tmp_out, out)
    postprocess_docx(out)
    _unlock_and_compat(out)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="国赛 LaTeX → Word（格式+OMML 公式）")
    ap.add_argument("tex", nargs="?", help="paper.tex")
    ap.add_argument("-o", "--out", help="输出 docx，默认同目录 paper.docx")
    ap.add_argument("--force", action="store_true", help="覆盖已有 docx（会丢掉你在 Word 里的修改）")
    ap.add_argument("--rebuild-ref", action="store_true", help="重建 Word 参考文档")
    args = ap.parse_args(argv)
    if args.rebuild_ref or not REF_DOC.exists():
        build_reference_doc(REF_DOC)
        print(f"reference: {REF_DOC}")
        if not args.tex:
            return 0
    if not args.tex:
        ap.error("需要 paper.tex")
    out = Path(args.out) if args.out else None
    path = convert(Path(args.tex), out, force=args.force)
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
