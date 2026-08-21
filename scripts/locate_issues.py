# -*- coding: utf-8 -*-
"""定位 -ize 拼写位置 & S3-S7 引用插入锚点"""
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

text = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review.txt', encoding='utf-8').read()

print('=== -ize 出现的 4 处上下文 ===')
for m in re.finditer(r'\b\w+iz(?:e|ed|ing|es)\w*\b', text):
    ctx = text[max(0, m.start()-70):m.end()+70].replace('\n', ' ')
    print('  ...%s...' % ctx)
    print()

print('=== 补充材料引用插入锚点 ===')
anchors = [
    ('S7 术语表', 'This boundary is especially important because geographic differentiation, mating-type variation'),
    ('S3 边界条件', 'Each comparative paragraph should therefore answer four questions'),
    ('S4 目标矩阵', 'Polysaccharide studies implicate phosphoglucomutase'),
    ('S6 报告清单', 'An improved-strain claim should be matched to the route by which the strain was obtained'),
    ('S5 争议表', 'Claims that mating-type alterations or repetitive-sequence changes constitute established causes of degeneration'),
]
for label, frag in anchors:
    idx = text.find(frag)
    if idx >= 0:
        line_no = text[:idx].count('\n') + 1
        print('%s -> 行 %d' % (label, line_no))
        print('   原文: ...%s...' % text[idx:idx+130].replace('\n', ' '))
    else:
        print('%s -> 未找到锚点!' % label)
    print()
