# -*- coding: utf-8 -*-
"""生成：1) 带修订对照表的 docx；2) 最简样式全文 docx"""
import os, sys, io, re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

OUT = r'D:\桌面\综述\期刊要求\重订稿'
SRC = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_final_NLM.txt'

# ============ A. 修订对照说明文档 ============
docA = Document()
style = docA.styles['Normal']
style.font.name = 'Arial'
style.font.size = Pt(11)

def pA(text, bold=False, italic=False, size=None):
    p = docA.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    return p

pA('《中国被毛孢菌株改良综述》投稿前修订 — 修改对照清单', bold=True, size=16)
pA('目标期刊: Critical Reviews in Biotechnology | 修订日期: 2026-08-11', italic=True, size=10)
pA('')
pA('说明: 本清单列出版本间全部实质性修改（语言微调与格式修订）。' , size=10)
pA('')

changes = [
    ('#1', '参考文献 3 的 DOI 错误', '参考文献列表 Ref 3',
     'doi:10.4103/2225-4110.106538\n(无效, HTTP 404)',
     'doi:10.1016/s2225-4110(16)30164-x\n(Crossref 已验证正确)',
     'Critical'),
    ('#2', '补充材料 S7 引用', '§1.2 命名约定段末',
     '...and natural-complex contexts.',
     '...and natural-complex contexts (Supplementary Table S7).',
     '重要'),
    ('#3', '补充材料 S5 引用', '§3.6 退化争议段',
     '...therefore remain premature. (15, 16)',
     '...therefore remain premature. (15, 16; Supplementary Table S5)',
     '重要'),
    ('#4', '补充材料 S4 引用', '§3.5 代谢靶点段末',
     '...but most remain associational. (21–24, 27–34, 70–72, 81, 87)',
     '...but most remain associational. (21–24, 27–34, 70–72, 81, 87; Supplementary Table S4)',
     '重要'),
    ('#5', '补充材料 S3 引用', '§4.2 比较真菌段末',
     '...cannot be counted as completion in H. sinensis.',
     '...cannot be counted as completion in H. sinensis. (Supplementary Table S3)',
     '重要'),
    ('#6', '补充材料 S6 引用', '§4.4 声明分级段末',
     '...as production-ready breeding.',
     '...as production-ready breeding. (Supplementary Table S6)',
     '重要'),
    ('#7', '语言微调 (语法)', '§3.3.1',
     'bacterial-derived tryptophan',
     'bacterially derived tryptophan',
     '轻微'),
    ('#8', '语言微调 (动词搭配)', '§3.3.1',
     'increased blastospore-to-hypha transition',
     'promoted blastospore-to-hypha transition',
     '轻微'),
    ('#9', '语言微调 (表达精确)', '§3.4.3',
     'Deletion of OsMep2, OsCph1, and OsPes1 directly linked selected genes to polarised growth...',
     'Deletion of OsMep2, OsCph1, and OsPes1 established direct links between these genes and polarised growth...',
     '轻微'),
    ('#10', '语言微调 (措辞)', '§1.1',
     'environmental pressure, long development, and limited availability',
     'environmental pressure, prolonged development, and limited availability',
     '轻微'),
    ('#11', 'NLM 引用格式', '全文 35 处',
     '句点在括号前: "...materials. (11–16)"',
     '句点在括号后: "...materials (11–16)."',
     '格式'),
]

table = docA.add_table(rows=1, cols=6)
table.style = 'Table Grid'
hdr = table.rows[0].cells
for i, h in enumerate(['#', '修改项', '位置', '原文', '修订后', '级别']):
    hdr[i].text = ''
    r = hdr[i].paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(9)

for row in changes:
    cells = table.add_row().cells
    for i, val in enumerate(row):
        cells[i].text = ''
        r = cells[i].paragraphs[0].add_run(val)
        r.font.size = Pt(9)

pA('')
pA('注: 另有一处格式提醒——期刊采用 NLM 引用系统，引用格式为 (1)、(2, 3)、(4–6)、(7, 9, 10, 12–14)，引用超出句尾标点（#11 已全部修正）。', size=10, italic=True)

pathA = os.path.join(OUT, '修改对照清单.docx')
docA.save(pathA)
print('已生成:', pathA, os.path.getsize(pathA))

# ============ B. 最简样式全文 docx（高兼容） ============
docB = Document()
# 不做任何样式定制，用 Word 默认样式，最大兼容性

lines = open(SRC, encoding='utf-8').read().split('\n')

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
i_fig = find_line('Figure 1.', i_t4)
i_caps = find_line('Figure Captions', i_fig)

def addp(text, bold=False, italic=False, size=None):
    p = docB.add_paragraph()
    r = p.add_run(text)
    if bold: r.bold = True
    if italic: r.italic = True
    if size: r.font.size = Pt(size)
    return p

# 封面
addp(lines[1].strip(), bold=True, size=14)
addp('[作者信息待补充: 姓名/单位/国家/机构邮箱/ORCID]', italic=True, size=9)
addp('')

def emit_section(start, end, heading_mode='para'):
    """start..end 之间逐行输出"""
    for l in lines[start:end]:
        s = l.strip()
        if not s:
            continue
        if re.match(r'^\d+(\.\d+)*\.\s', s) and len(s) < 90:
            addp(s, bold=True)
        elif s == 'Abstract' or s == 'Keywords' or s.startswith('Statement of Significance'):
            addp(s, bold=True)
        else:
            addp(s)

# Abstract
i_abs = find_line('Abstract', 0)
i_kw = find_line('Keywords', i_abs)
addp('Abstract', bold=True)
for l in lines[i_abs+1:i_kw]:
    if l.strip():
        addp(l.strip())

# Keywords
addp('Keywords', bold=True)
for l in lines[i_kw:i_kw+2]:
    if l.strip() and not l.strip().startswith('Statement'):
        addp(l.strip())

# Statement of Significance
i_sig = find_line('Statement of Significance', i_kw)
i_sec1 = find_line('1. Introduction', i_sig)
addp('Statement of Significance', bold=True)
for l in lines[i_sig+1:i_sec1]:
    if l.strip():
        addp(l.strip())

# 正文
for l in lines[i_sec1:i_refs]:
    s = l.strip()
    if not s:
        continue
    if s.startswith('[Insert Figure') or s.startswith('[Insert Table'):
        addp(s, italic=True, size=9)
    elif re.match(r'^\d+(\.\d+)*\.?\s', s) and len(s) < 90:
        addp(s, bold=True)
    else:
        addp(s)

# References
addp('References', bold=True)
for l in lines[i_refs+1:i_tables]:
    if l.strip():
        addp(l.strip(), size=9)

# Tables
addp('Tables', bold=True)
def add_tbl(title_idx, next_idx, ncols):
    title = lines[title_idx].strip()
    addp(title, bold=True)
    flat = []
    for i in range(title_idx+1, next_idx):
        s = lines[i].strip()
        if s and s != 'Figures' and not (s.startswith('Figure ') and len(s) < 20):
            flat.append(s)
    hdr = flat[:ncols]
    data = flat[ncols:]
    t = docB.add_table(rows=1, cols=ncols)
    t.style = 'Table Grid'
    for ci, h in enumerate(hdr):
        r = t.rows[0].cells[ci].paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(9)
    for k in range(0, len(data), ncols):
        row = data[k:k+ncols]
        cells = t.add_row().cells
        for ci in range(ncols):
            txt = row[ci] if ci < len(row) else ''
            r = cells[ci].paragraphs[0].add_run(txt)
            r.font.size = Pt(9)
    addp('')

add_tbl(i_t1, i_t2, 4)
add_tbl(i_t2, i_t3, 4)
add_tbl(i_t3, i_t4, 5)
add_tbl(i_t4, i_fig, 5)

# Figures
addp('Figures', bold=True)
for i in range(i_t4, i_caps):
    s = lines[i].strip()
    if s.startswith('Figure ') and len(s) < 20:
        addp(s, bold=True)
        num = s.replace('Figure ', '').replace('.', '').strip()
        addp('[在此插入图: 文件 Figure_%s_600dpi.tif]' % num, italic=True, size=9)

# Captions
addp('Figure Captions', bold=True)
for l in lines[i_caps+1:]:
    if l.strip():
        addp(l.strip(), size=10)

pathB = os.path.join(OUT, '重订稿_投稿前修订_全文_兼容版.docx')
docB.save(pathB)
print('已生成:', pathB, os.path.getsize(pathB))
