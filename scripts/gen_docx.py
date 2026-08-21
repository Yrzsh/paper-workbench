# -*- coding: utf-8 -*-
"""NLM 修订版全文 -> 结构化 Word 文档（含真实表格、期刊标准结构）"""
import sys, io, re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

SRC = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_final_NLM.txt'
DST = r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_NLM引用版.docx'

lines = open(SRC, encoding='utf-8').read().split('\n')

# ---------- 定位分节 ----------
def find_line(prefix, start=0):
    for i in range(start, len(lines)):
        if lines[i].strip().startswith(prefix):
            return i
    return None

i_refs = find_line('References')
i_tables = find_line('Tables', i_refs)
i_t1 = find_line('Table 1.', i_tables)
i_t2 = find_line('Table 2.', i_t1)
i_t3 = find_line('Table 3.', i_t2)
i_t4 = find_line('Table 4.', i_t3)
i_fig = find_line('Figure 1.', i_t4)   # 图占位行
i_caps = find_line('Figure Captions', i_fig)

# 图占位行与 Captions 之间可能有 Figure 2. 行
fig_lines = []
for i in range(i_t4, i_caps):
    s = lines[i].strip()
    if s.startswith('Figure ') and len(s) < 20:
        fig_lines.append(i)

# ---------- 建文档 ----------
doc = Document()

# 默认样式：正文 Times New Roman 12pt，双倍行距
style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(12)
style.paragraph_format.line_spacing = 2.0
# 东亚字体映射
from docx.oxml.ns import qn
rpr = style.element.get_or_add_rPr()
rfonts = rpr.get_or_add_rFonts()
rfonts.set(qn('w:eastAsia'), '宋体')

def add_para(text, bold=False, italic=False, align=None, size=None, space_after=6):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    return p

def add_heading(text, size=14):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(size)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    return p

def add_table(rows_data, col_widths=None):
    """rows_data: list of list of str"""
    ncols = max(len(r) for r in rows_data)
    t = doc.add_table(rows=len(rows_data), cols=ncols)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ri, row in enumerate(rows_data):
        for ci in range(ncols):
            cell = t.cell(ri, ci)
            txt = row[ci] if ci < len(row) else ''
            cell.text = ''
            p = cell.paragraphs[0]
            run = p.add_run(txt)
            run.font.size = Pt(10)
            if ri == 0:
                run.bold = True
            p.paragraph_format.line_spacing = 1.0
    if col_widths:
        for ci, w in enumerate(col_widths):
            for ri in range(len(rows_data)):
                t.cell(ri, ci).width = Inches(w)
    return t

# ============ 1. 封面页 ============
add_para('Manuscript for *Critical Reviews in Biotechnology*', italic=True, size=12, align='center')
add_para('')
add_para(lines[1].strip(), bold=True, size=15, align='center')  # 标题
add_para('')
add_para('[COMPLETE BEFORE SUBMISSION: author names, affiliations, countries, institutional email addresses, ORCID iDs, and corresponding-author details]', italic=True, size=10, align='center')
add_para('')
# 字数行
for l in lines[2:5]:
    s = l.strip()
    if s.startswith('Approximate') or s.startswith('Approx'):
        add_para(s, size=10)
add_para('')
add_para('Article type: Critical Review', size=11)
add_para('Word count: 7,778 words (text, references, and tables/figures at 250 words each); within the 12,000-word limit', size=11)
doc.add_page_break()

# ============ 2. Abstract ============
add_heading('Abstract')
i_abs = find_line('Abstract')
i_kw = find_line('Keywords', i_abs)
abstract_txt = ' '.join(l.strip() for l in lines[i_abs+1:i_kw] if l.strip())
add_para(abstract_txt)

# ============ 3. Keywords ============
add_heading('Keywords')
kw_txt = lines[i_kw].strip()
if kw_txt.startswith('Keywords'):
    kw_txt = kw_txt[len('Keywords'):].strip().lstrip(':').strip()
add_para(kw_txt)

# ============ 4. Statement of Significance ============
add_heading('Statement of Significance')
i_sig = find_line('Statement of Significance', i_kw)
i_sec1 = find_line('1. Introduction', i_sig)
sig_txt = ' '.join(l.strip() for l in lines[i_sig+1:i_sec1] if l.strip())
add_para(sig_txt)

# ============ 5. 正文 ============
body_end = i_refs
body_lines = lines[i_sec1:body_end]

# 移除正文中的图表占位符行，记录插入位置
section_buf = []
i = 0
while i < len(body_lines):
    l = body_lines[i]
    s = l.strip()
    # 段落级占位符跳过
    if s.startswith('[Insert Figure') or s.startswith('[Insert Table'):
        i += 1
        continue
    # 标题（如 "1. Introduction"、"1.1 xxx"、"2. Materials and Methods"）
    if re.match(r'^\d+(\.\d+)*\.?\s+\S', s) and len(s) < 90:
        add_heading(s, size=13 if s.count('.') >= 1 and not s[0:3].isdigit() else 13)
        # 简单: 一级标题 13pt 加粗；二级标题 12.5
        # 重建上一段来调整字号不方便，这里统一用 13pt 加粗
    else:
        section_buf.append(l)
    i += 1

# 输出正文剩余段落
for l in section_buf:
    s = l.strip()
    if s:
        add_para(s)

# ============ 6. Acknowledgments ============
i_ack = find_line('Acknowledgments', i_refs)
if i_ack is not None:
    add_heading('Acknowledgments')
    i_decl = find_line('Declarations', i_ack)
    for l in lines[i_ack+1:i_decl]:
        if l.strip():
            add_para(l.strip())

# ============ 7. Declarations ============
i_decl = find_line('Declarations', i_refs)
if i_decl is not None:
    add_heading('Declarations')
    for l in lines[i_decl+1:i_refs]:
        s = l.strip()
        if s:
            add_para(s, size=11)

# ============ 8. References ============
doc.add_page_break()
add_heading('References')
for l in lines[i_refs+1:i_tables]:
    s = l.strip()
    if s:
        add_para(s, size=11, space_after=4)

# ============ 9. Tables（真实 Word 表格） ============
doc.add_page_break()

def parse_table(title_idx, next_idx):
    """解析标题行后的 表头行 + 数据行"""
    title = lines[title_idx].strip()
    rows = []
    for i in range(title_idx + 1, next_idx):
        s = lines[i].strip()
        if not s:
            continue
        # 跳过 "Figures" 分节标题行和图片占位行
        if s == 'Figures' or (s.startswith('Figure ') and len(s) < 20):
            continue
        rows.append(s)
    return title, rows

def build_table(title_idx, next_idx, ncols, col_widths):
    title, flat = parse_table(title_idx, next_idx)
    add_para(title, bold=True, size=12, space_after=8)
    # flat[0:ncols] = 表头, 其余按 ncols 分组
    header = flat[:ncols]
    data = flat[ncols:]
    rows = [header]
    for k in range(0, len(data), ncols):
        rows.append(data[k:k+ncols])
    add_table(rows, col_widths)
    add_para('')

build_table(i_t1, i_t2, 4, [1.6, 2.3, 1.7, 1.7])
build_table(i_t2, i_t3, 4, [1.6, 1.9, 1.9, 1.9])
build_table(i_t3, i_t4, 5, [1.3, 1.4, 1.7, 1.5, 1.4])
build_table(i_t4, i_fig, 5, [0.7, 1.5, 2.1, 1.5, 1.5])  # 结束于 Figure 占位行，避免混入图片行

# ============ 10. Figures 占位 ============
doc.add_page_break()
add_heading('Figures')
for fl in fig_lines:
    s = lines[fl].strip()
    add_para(s, bold=True, size=12)
    num = s.replace('Figure ', '').replace('.', '').strip()
    add_para('[Insert figure image here. File available: Figure_%s_600dpi.tif/jpg]' % num, italic=True, size=10)

# ============ 11. Figure Captions ============
add_heading('Figure Captions')
for l in lines[i_caps+1:]:
    s = l.strip()
    if s:
        add_para(s, size=11)

doc.save(DST)
print('已生成 Word 文档:', DST)
import os
print('文件大小:', os.path.getsize(DST))
