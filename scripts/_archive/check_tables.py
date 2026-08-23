# -*- coding: utf-8 -*-
"""验证 Table 2/3/4 行列结构"""
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

lines = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_final_NLM.txt', encoding='utf-8').read().split('\n')

def check(title_line, next_titles):
    # 找到标题行，推断表格结束（到下一个 Table 标题或 Figure 或 Captions）
    start = title_line
    end = None
    for i in range(start + 1, len(lines)):
        s = lines[i].strip()
        if any(s.startswith(t) for t in next_titles):
            end = i
            break
    if end is None:
        end = len(lines)
    rows = [lines[i].strip() for i in range(start + 1, end) if lines[i].strip()]
    print('标题行 %d: %s' % (title_line, lines[title_line].strip()[:70]))
    print('  非空行数: %d (表头+N列×行数)' % len(rows))
    # 打印前 8 行和最后 6 行
    for r in rows[:8]:
        print('    |', r[:70])
    print('    ...')
    for r in rows[-6:]:
        print('    |', r[:70])
    print()

check(213, ['Table 3', 'Table 4', 'Figure'])
check(279, ['Table 4', 'Figure'])
check(331, ['Figure'])
