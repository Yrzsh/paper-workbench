# -*- coding: utf-8 -*-
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

t = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_AB_final.txt', encoding='utf-8').read()
print('S4 出现次数:', len(re.findall('Supplementary Table S4', t)))
print('S5 出现次数:', len(re.findall('Supplementary Table S5', t)))
print('S3 出现次数:', len(re.findall('Supplementary Table S3', t)))
print('S6 出现次数:', len(re.findall('Supplementary Table S6', t)))
print('S7 出现次数:', len(re.findall('Supplementary Table S7', t)))
print()
for tag in ['Supplementary Table S4', 'Supplementary Table S5']:
    for m in re.finditer(re.escape(tag), t):
        i = m.start()
        print(tag, '->', '...%s...' % t[max(0,i-60):i+40].replace('\n', ' '))
        print()
