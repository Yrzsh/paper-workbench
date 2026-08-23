# -*- coding: utf-8 -*-
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

text = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review.txt', encoding='utf-8').read()
body = text.split('References')[0]

for t in ['Supplementary Table S1', 'Supplementary Table S2', 'Supplementary Table S3', 'Supplementary Table S4',
          'Supplementary Table S5', 'Supplementary Table S6', 'Supplementary Table S7', 'Supplementary Table S8',
          'Table 1', 'Table 2', 'Table 3', 'Table 4', 'Figure 1', 'Figure 2']:
    n = len(re.findall(re.escape(t), body))
    print('%s : %d 次' % (t, n))
