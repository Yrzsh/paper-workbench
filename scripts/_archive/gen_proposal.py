# -*- coding: utf-8 -*-
"""整理选题预申请：符合 CRIB 期刊指南的正式提案（≤2 页 A4 Word）+ 预批邮件草稿"""
import sys, io, os
from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

OUT = r'D:\桌面\综述\期刊要求\重订稿'

# ---------- 数据来源：proposal.txt (问题修订版) 结构 + 第二版的 major figure 行 ----------
proposal = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/proposals/proposal.txt', encoding='utf-8').read()
lines = [l.strip() for l in proposal.split('\n') if l.strip()]

# 按结构切分
title = 'Strain Improvement of Hirsutella sinensis: Direct Evidence, Comparative Lessons, and Biotechnological Priorities'
abstract = lines[lines.index('Abstract (250-word limit)') + 1]
sig = lines[lines.index('Statement of Significance (100-word limit)') + 1]
rationale_start = lines.index('Rationale, scope, and distinction from previous reviews')
sections_start = lines.index('Proposed main sections')
refs_start = lines.index('Key recent references indicating breadth and balance')
expertise_start = lines.index('Author expertise')
rationale = ' '.join(lines[rationale_start + 1:sections_start])
main_sections = lines[sections_start + 1]
refs = lines[refs_start + 1:expertise_start]
expertise = ' '.join(lines[expertise_start + 1:])

# ---------- 词数核算 ----------
def wc(s):
    return len([w for w in s.split() if w.strip()])

print('标题词数:', wc(title), '(期刊限制 ≤15)')
print('摘要词数:', wc(abstract), '(期刊限制 250)')
print('重要性声明词数:', wc(sig), '(期刊限制 100)')
print('近期文献条数:', len(refs), '(期刊要求 5-10)')
print()

# ---------- 生成正式提案 Word（紧凑 A4） ----------
doc = Document()
# 页边距：窄边距控制两页内
for sec in doc.sections:
    sec.top_margin = Cm(1.6)
    sec.bottom_margin = Cm(1.6)
    sec.left_margin = Cm(1.8)
    sec.right_margin = Cm(1.8)

style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(10.5)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.line_spacing = 1.15
rpr = style.element.get_or_add_rPr()
rfonts = rpr.get_or_add_rFonts()
rfonts.set(qn('w:eastAsia'), '宋体')

def para(text, bold=False, italic=False, size=None, align=None, before=0, after=4):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    return p

def heading(text):
    return para(text, bold=True, size=11, before=8, after=4)

# 页眉标题
para('Topic Proposal for Pre-Approval — *Critical Reviews in Biotechnology*', italic=True, size=10, align='center')
para('Proposed article type: Critical Review', size=10, align='center')
para('')

# 标题
para('Tentative title (12 of 15 words):', bold=True, size=10.5)
para(title, bold=True, size=12, after=6)

# 作者信息（期刊要求：姓名/隶属/居住国/机构邮箱/ORCID）
para('Authors, affiliations, countries of residence, institutional email addresses, and ORCID iDs:',
     bold=True, size=10.5)
para('[COMPLETE BEFORE SENDING — list every author]', italic=True, size=10)

# 摘要
heading('Abstract (222 of 250 words)')
para(abstract, size=10.5)

# 重要性声明
heading('Statement of Significance (85 of 100 words)')
para(sig, size=10.5)

# 理由与范围
heading('Rationale, scope, and distinction from previous reviews')
para(rationale, size=10.5)

# 拟议章节
heading('Proposed main sections')
para(main_sections, size=10.5)

# 近期文献
heading('Key recent references indicating breadth and balance (8 of 5-10; published 2024-2026)')
for ref in refs:
    para(ref, size=10, after=3)

# 主要图
heading('Proposed major figure (optional, 300 dpi)')
para('Material boundaries and intervention points from authenticated isolate to production transfer.', size=10.5)

# 作者专长
heading('Author expertise (required by journal guidelines)')
para(expertise, size=10.5)

docx_path = os.path.join(OUT, 'CRIB选题预申请_整理版.docx')
doc.save(docx_path)
print('已生成提案 Word:', docx_path, os.path.getsize(docx_path), '字节')

# ---------- 预批邮件草稿 ----------
email = r"""# 给主编的选题预批邮件草稿

**To**: eiccritreviewbiotech@gmail.com
**Attn**: Dr. Lahiru Jayakody, Editor-in-Chief, *Critical Reviews in Biotechnology*
**Subject**: Topic Proposal for Pre-Approval — Strain Improvement of *Hirsutella sinensis* (Critical Review)

---

Dear Dr. Jayakody,

We are writing to request pre-approval of the topic for a critical review we wish to submit to *Critical Reviews in Biotechnology*, in accordance with the journal's proposal-based pre-review policy.

**Title**: Strain Improvement of *Hirsutella sinensis*: Direct Evidence, Comparative Lessons, and Biotechnological Priorities

**Why this review, and why now**: Artificial cultivation and fermentation of Chinese cordyceps (*Ophiocordyceps sinensis* / cultured *Hirsutella sinensis* isolates) depend on authenticated, stable, and industrially suitable strains. The relevant literature is expanding rapidly — including recent reports on Agrobacterium-mediated transformation, endogenous promoter toolboxes, and targeted gene deletion in the target lineage (2024–2026). However, no existing review has systematically separated findings demonstrated directly in the target lineage from comparative fungal precedent and prospective strategies. Our claim-level audit across 15 evidence domains directly addresses this gap and provides a biotechnology roadmap.

**Scope**: The review has a strong biotechnology rather than medical focus and will not evaluate clinical efficacy. It covers strain authentication, enabling genetic tools (ATMT, insertional mutagenesis, promoter/reporter), strain-improvement interventions (screening, mutagenesis, protoplast fusion, CRISPR, controlled crossing), metabolic targets, stability/degeneration, and preservation/release.

**Distinction from previous reviews in the journal**: It complements the 2019 review on artificial cultivation of Chinese cordyceps and the 2025 review on product authenticity/geographic traceability by focusing specifically on the evidence chain for heritable strain improvement.

**Manuscript status**: The manuscript itself is still being prepared; per the journal's guidelines we are submitting this proposal only, not a completed manuscript. The proposal (2 pages A4) is attached, including abstract (222 words), statement of significance (85 words), proposed sections, and 8 key recent references (2024–2026, all with DOIs).

**Author qualification**: 【填写作者在该领域的专长与代表性工作——若为附件参考文献中的原创作者请注明，例如："The authors have first-hand research experience in H. sinensis/O. sinensis cultivation, transformation, and functional genetics, including original work in ... (Refs ...)"】

**Author details**: 【逐一列出姓名、单位、居住国、机构邮箱、ORCID】

We would be grateful for your assessment of the proposed topic and for any guidance regarding its fit with the journal's upcoming coverage.

Thank you for your time and consideration.

Yours sincerely,

【通讯作者姓名】
【单位】
【机构邮箱】

---

**发送前检查清单**
- [ ] 附件为提案页（≤2 页 A4），**不是**完成稿
- [ ] 标题 ≤15 词（当前 12 词 ✓）
- [ ] 摘要 ≤250 词（当前 222 词 ✓）
- [ ] 重要性声明 ≤100 词（当前 85 词 ✓）
- [ ] 文献 5-10 条、近 2-5 年、带 DOI（当前 8 条 2024-2026 ✓）
- [ ] 作者信息完整（姓名/单位/居住国/机构邮箱/ORCID）
- [ ] 作者专长与资格声明已填写
- [ ] （可选）附 300 dpi 主要图
"""
email_path = os.path.join(OUT, '给主编的预批邮件_草稿.md')
with open(email_path, 'w', encoding='utf-8') as f:
    f.write(email)
print('已生成邮件草稿:', email_path)
