# -*- coding: utf-8 -*-
"""检查正文引用编号与参考文献列表的连续性"""
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

text = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review.txt', encoding='utf-8').read()

# 参考文献区
ref_section = text.split('References')[1].split('Tables')[0]
# 提取参考文献编号（行首的 "1. "、"42. " 等）
ref_ids = []
for line in ref_section.split('\n'):
    m = re.match(r'^\s*(\d+)\.\s', line)
    if m:
        ref_ids.append(int(m.group(1)))

print('参考文献编号:', len(ref_ids), '个, 范围:', min(ref_ids) if ref_ids else '-', '-', max(ref_ids) if ref_ids else '-')
missing = [i for i in range(1, 91) if i not in ref_ids]
print('缺失编号:', missing if missing else '无')
print('重复编号:', [x for x in set(ref_ids) if ref_ids.count(x) > 1] or '无')

# 正文中的引用编号（(1-3, 9, 10) 这种形式）
body = text.split('References')[0]
cites = re.findall(r'\(([\d,\s\u2013-]+)\)', body)
cited_nums = set()
for c in cites:
    # 拆解
    for part in c.split(','):
        part = part.strip()
        if not part:
            continue
        if '\u2013' in part or '-' in part:  # 区间
            a, b = re.split(r'[\u2013-]', part)
            try:
                for n in range(int(a), int(b) + 1):
                    cited_nums.add(n)
            except ValueError:
                pass
        else:
            try:
                cited_nums.add(int(part))
            except ValueError:
                pass

print('正文引用到的编号数:', len(cited_nums))
uncited = [i for i in ref_ids if i not in cited_nums]
print('在列表但正文未引用:', uncited if uncited else '无')
bad = [n for n in sorted(cited_nums) if n not in ref_ids]
print('正文引用但不在列表:', bad if bad else '无')
