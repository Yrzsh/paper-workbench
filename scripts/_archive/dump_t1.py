# -*- coding: utf-8 -*-
"""打印各表格区原始行，确定列数与数据行"""
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

lines = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_final_NLM.txt', encoding='utf-8').read().split('\n')

def dump(start, end, label):
    print('==== %s (行 %d-%d) ====' % (label, start, end))
    for i in range(start, end):
        l = lines[i].strip()
        if l:
            print('%4d| %s' % (i, l[:95]))
    print()

# Table 1: 183 标题, 表头 184-187, 数据 188-211
dump(183, 213, 'Table 1')
