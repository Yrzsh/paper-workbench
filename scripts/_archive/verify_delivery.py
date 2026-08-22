# -*- coding: utf-8 -*-
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

t = open(r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_全文对照.txt', encoding='utf-8').read()
print('交付文件长度:', len(t))
print('S4 次数:', len(re.findall('Supplementary Table S4', t)))
print('S5 次数:', len(re.findall('Supplementary Table S5', t)))
print('S3 次数:', len(re.findall('Supplementary Table S3', t)))
print('S6 次数:', len(re.findall('Supplementary Table S6', t)))
print('S7 次数:', len(re.findall('Supplementary Table S7', t)))
print('新 DOI:', '10.1016/s2225-4110(16)30164-x' in t)
print('旧 DOI 清除:', '10.4103/2225-4110.106538' not in t)
print('P1:', 'bacterially derived tryptophan' in t)
print('P2:', 'promoted blastospore-to-hypha transition' in t)
print('P3:', 'established direct links between these genes and' in t)
print('P4:', 'prolonged development' in t)

# 最终一致性：正文 S1-S8 引用数
body = t.split('References')[0]
print()
for i in range(1, 9):
    n = len(re.findall('Supplementary Table S%d' % i, body))
    print('S%d 正文引用: %d' % (i, n))
