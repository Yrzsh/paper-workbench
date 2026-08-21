# -*- coding: utf-8 -*-
"""扫描正文所有括号引用的标点位置模式"""
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import sys as _sys
SRC = _sys.argv[1] if len(_sys.argv) > 1 else r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\reviews\main_review_AB_final.txt'
text = open(SRC, encoding='utf-8').read()
body = text.split('References')[0]

# 找所有括号引用及其前后标点
ref_re = re.compile(r'\(((?:[\d\s,\u2013\u2014;]|Supplementary Table S\d+)+)\)')
positions = []
for m in ref_re.finditer(body):
    ctx = body[max(0, m.start()-15):m.end()+15].replace('\n', ' ')
    positions.append((ctx, m.group(1)))

print('总引用数:', len(positions))

# 统计前一个字符的类别
before_char = {}
patterns = []
for ctx, num in positions:
    full = body[body.find(ctx[:15]):]  # 粗略
    # 直接看引用前的字符
    idx = body.find('(' + num + ')')
    if idx < 0:
        continue
    ch_before = body[idx-1] if idx > 0 else ''
    ch_after = body[idx + len(num) + 2] if idx + len(num) + 2 < len(body) else ''
    before_char[ch_before] = before_char.get(ch_before, 0) + 1
    patterns.append((ch_before, ch_after, num[:30]))

print('引用前字符分布:')
for k, v in sorted(before_char.items(), key=lambda x: -x[1]):
    print('  %r: %d' % (k, v))

print()
print('=== 非句点前的引用（需单独检查）===')
for ch_before, ch_after, num in patterns:
    if ch_before != '.':
        print('  前%r 后%r | %s' % (ch_before, ch_after, num))

print()
print('=== 引用后不是句点/行尾的（检查是否句中引用）===')
for ch_before, ch_after, num in patterns:
    if ch_before == '.' and ch_after not in ('.', ' ', ''):
        print('  前%r 后%r | %s' % (ch_before, ch_after, num))
