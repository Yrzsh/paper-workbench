# -*- coding: utf-8 -*-
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

p = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_final_NLM.txt'
t = open(p, encoding='utf-8').read()

for frag in ['81, 87; Supplementary Table S4)', '15, 16; Supplementary Table S5)']:
    idx = t.find(frag)
    print('---', frag)
    while idx >= 0:
        print('  ...%s...' % t[max(0, idx-55):idx+50].replace('\n', ' '))
        idx = t.find(frag, idx + 1)
    print()
