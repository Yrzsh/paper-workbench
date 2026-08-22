# -*- coding: utf-8 -*-
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

rev = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_A_revised.txt', encoding='utf-8').read()

print('=== 验证修改 ===')
print('1. 旧 DOI 是否清除:', '否（仍存在！）' if '10.4103/2225-4110.106538' in rev else '是')
print('2. 新 DOI 是否就位:', '是' if '10.1016/s2225-4110(16)30164-x' in rev else '否')
body = rev.split('References')[0]
for t in ['Supplementary Table S1', 'Supplementary Table S2', 'Supplementary Table S3', 'Supplementary Table S4',
          'Supplementary Table S5', 'Supplementary Table S6', 'Supplementary Table S7', 'Supplementary Table S8']:
    print('   %s 正文引用: %d 次' % (t, len(re.findall(re.escape(t), body))))

# 确认插入位置上下文
print()
print('=== 插入上下文抽查 ===')
for frag in ['Supplementary Table S7', 'Supplementary Table S5', 'Supplementary Table S4',
             'Supplementary Table S3', 'Supplementary Table S6']:
    idx = body.find(frag)
    if idx >= 0:
        print('  ...%s...' % body[max(0, idx-70):idx+35].replace('\n', ' '))
        print()
