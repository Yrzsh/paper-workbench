# -*- coding: utf-8 -*-
"""A: 修正 Ref3 DOI + 正文插入 S3-S7 补充材料引用，生成修订版"""
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

src = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review.txt'
dst = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_A_revised.txt'

text = open(src, encoding='utf-8').read()
changes = []

# ---------- 1. 修正 Ref 3 DOI ----------
old_doi = 'doi:10.4103/2225-4110.106538'
new_doi = 'doi:10.1016/s2225-4110(16)30164-x'
if old_doi in text:
    text = text.replace(old_doi, new_doi)
    changes.append('Ref 3 DOI: 10.4103/2225-4110.106538 -> 10.1016/s2225-4110(16)30164-x')
else:
    changes.append('!! Ref 3 DOI 原文未找到，需手工核对')

# ---------- 2. 插入补充材料引用 ----------
def insert_after(anchor, suffix, label):
    global text
    idx = text.find(anchor)
    if idx < 0:
        changes.append('!! 未找到锚点: %s' % label)
        return
    insert_at = idx + len(anchor)
    # 若锚点后紧跟标点，插在标点前
    text = text[:insert_at] + suffix + text[insert_at:]
    changes.append('插入 %s 于: "...%s..."' % (label, anchor[:60]))

# S7 术语表 -> §1.2 命名约定句末（已有 "contexts." 句号，改为 contexts (S7).）
a = 'whereas O. sinensis is used for species-level, life-cycle, host-infection, and natural-complex contexts.'
if a in text:
    text = text.replace(a, 'whereas O. sinensis is used for species-level, life-cycle, host-infection, and natural-complex contexts (Supplementary Table S7).')
    changes.append('S7 引用插入 §1.2 命名约定句')
else:
    changes.append('!! S7 锚点未找到')

# S5 争议表 -> §3.6 退化争议句："remain premature. (15, 16)"
a = 'constitute established causes of degeneration in the target lineage therefore remain premature. (15, 16)'
if a in text:
    text = text.replace(a, 'constitute established causes of degeneration in the target lineage therefore remain premature. (15, 16; Supplementary Table S5)')
    changes.append('S5 引用插入 §3.6 退化争议句')
else:
    changes.append('!! S5 锚点未找到')

# S4 目标矩阵 -> §3.5 代谢靶点段末
a = 'but most remain associational. (21\u201324, 27\u201334, 70\u201372, 81, 87)'
if a in text:
    text = text.replace(a, 'but most remain associational. (21\u201324, 27\u201334, 70\u201372, 81, 87; Supplementary Table S4)')
    changes.append('S4 引用插入 §3.5 代谢靶点段末')
else:
    # 尝试半角连字符
    a2 = 'but most remain associational. (21-24, 27-34, 70-72, 81, 87)'
    if a2 in text:
        text = text.replace(a2, 'but most remain associational. (21-24, 27-34, 70-72, 81, 87; Supplementary Table S4)')
        changes.append('S4 引用插入 §3.5 (半角连字符版)')
    else:
        changes.append('!! S4 锚点未找到')

# S3 边界条件 -> §4.2 段末
a = 'Comparative studies can justify an experiment or prioritise a target, but they cannot be counted as completion in H. sinensis.'
if a in text:
    text = text.replace(a, 'Comparative studies can justify an experiment or prioritise a target, but they cannot be counted as completion in H. sinensis. (Supplementary Table S3)')
    changes.append('S3 引用插入 §4.2 段末')
else:
    changes.append('!! S3 锚点未找到')

# S6 报告清单 -> §4.4 段末
a = 'Claim-specific endpoints prevent valid mechanistic evidence from being dismissed while also preventing tools and associations from being overstated as production-ready breeding.'
if a in text:
    text = text.replace(a, 'Claim-specific endpoints prevent valid mechanistic evidence from being dismissed while also preventing tools and associations from being overstated as production-ready breeding. (Supplementary Table S6)')
    changes.append('S6 引用插入 §4.4 段末')
else:
    changes.append('!! S6 锚点未找到')

with open(dst, 'w', encoding='utf-8') as f:
    f.write(text)

print('已生成: %s' % dst)
print()
for c in changes:
    print(' -', c)
