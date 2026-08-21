# -*- coding: utf-8 -*-
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

lines = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_final_NLM.txt', encoding='utf-8').read().split('\n')

def find_line(prefix, start=0):
    for i in range(start, len(lines)):
        if lines[i].strip().startswith(prefix):
            return i
    return None

i_t4 = find_line('Table 4.', 0)
i_fig = find_line('Figure 1.', i_t4)
i_caps = find_line('Figure Captions', i_fig)
print('i_t4 =', i_t4)
print('i_fig =', i_fig, '| 行内容:', repr(lines[i_fig].strip()) if i_fig else None)
print('i_caps =', i_caps)

print()
print('=== 区间 [%d, %d) 的非空行 ===' % (i_t4 + 1, i_fig))
cnt = 0
for i in range(i_t4 + 1, i_fig):
    s = lines[i].strip()
    if s:
        cnt += 1
        print('%4d| %s' % (i, s[:60]))
print('非空行总数:', cnt)
