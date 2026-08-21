# -*- coding: utf-8 -*-
"""检查 NLM 版 txt 的表格区结构"""
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

t = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_final_NLM.txt', encoding='utf-8').read()
lines = t.split('\n')

# 找到 Tables 和 Figure Captions 位置
print('=== 总行数:', len(lines))

# 打印关键标记行号
for i, l in enumerate(lines):
    s = l.strip()
    if s in ('Tables', 'Figure Captions', 'References') or s.startswith('Table 1.') or s.startswith('Table 2.') or s.startswith('Table 3.') or s.startswith('Table 4.') or s.startswith('Figure 1.') or s.startswith('Figure 2.'):
        print('行 %d: %s' % (i, s[:80]))
