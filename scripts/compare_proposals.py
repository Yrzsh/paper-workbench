# -*- coding: utf-8 -*-
"""对比两份预申请文本"""
import sys, io, difflib

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

a = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/proposals/proposal.txt', encoding='utf-8').read()
b = open(r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/proposals/proposal_big.txt', encoding='utf-8').read()

print('=== 重订稿"问题修订版" (proposal.txt) ===')
print('字符数:', len(a), '| 段落:', len([l for l in a.split('\n') if l.strip()]))
print()
print('=== 期刊要求目录 (proposal_big.txt) ===')
print('字符数:', len(b), '| 段落:', len([l for l in b.split('\n') if l.strip()]))
print()

# 找两版的差异（逐段）
def paras(t):
    return [l.strip() for l in t.split('\n') if l.strip()]

pa, pb = paras(a), paras(b)
print('=== 第一版独有的段落 ===')
for l in pa:
    if l not in pb:
        print('  >', l[:100])
print()
print('=== 第二版独有的段落 ===')
for l in pb:
    if l not in pa:
        print('  >', l[:100])
