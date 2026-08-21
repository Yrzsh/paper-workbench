# -*- coding: utf-8 -*-
"""从主综述文本提取 DOI 列表"""
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

text = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review.txt', encoding='utf-8').read()

# 参考文献区（从 "References" 后开始）
ref_section = text.split('References')[1] if 'References' in text else ''
# 截到 Tables 之前
ref_section = ref_section.split('Tables')[0]

dois = re.findall(r'doi:\s*([0-9]{2}\.\S+?)(?:\s|$)', ref_section)
seen = []
for d in dois:
    d = d.rstrip('.,)')
    if d not in seen:
        seen.append(d)

print('共提取 DOI 数:', len(seen))
for i, d in enumerate(seen, 1):
    print('%3d. %s' % (i, d))

with open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/refs/dois.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(seen))
