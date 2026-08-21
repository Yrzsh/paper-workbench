# -*- coding: utf-8 -*-
"""字数核算：正文词数 + 表格/图折算（对照 12000 词限制）"""
import re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import sys as _sys
SRC = _sys.argv[1] if len(_sys.argv) > 1 else r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data\reviews\main_review_final_NLM.txt'
t = open(SRC, encoding='utf-8').read()

def wc(s):
    return len([w for w in s.split() if w.strip()])

# 正文（References 之前，不含摘要之前的前言部分？期刊"正文"指 Introduction 到 Conclusions）
body = t.split('References')[0]
body_wc = wc(body)

# 参考文献
refs = t.split('References')[1].split('Tables')[0]
refs_wc = wc(refs)

# 表格区 + 图注区
tables_part = t.split('Tables')[1] if 'Tables' in t else ''
captions_part = tables_part.split('Figure Captions')[1] if 'Figure Captions' in tables_part else ''
tables_txt = tables_part.split('Figure Captions')[0] if 'Figure Captions' in tables_part else tables_part
tables_wc = wc(tables_txt)
captions_wc = wc(captions_part)

# 期刊折算：4 表 + 2 图 × 250 字
table_figure_credit = (4 + 2) * 250

print('=== 字数核算 ===')
print('正文（含摘要/声明/致谢/声明段）:', body_wc)
print('参考文献:', refs_wc)
print('表格文本:', tables_wc, '| 图注:', captions_wc)
print()
print('期刊规则: 正文+参考文献+表格图（每表每图计250词）<= 12000')
total_by_rule = body_wc + refs_wc + table_figure_credit
print('按期刊规则折算总计: %d + %d + %d = %d' % (body_wc, refs_wc, table_figure_credit, total_by_rule))
print('剩余空间:', 12000 - total_by_rule)
print()
print('实际文本总词数(不加折算):', wc(t))
print('标题词数:', wc(t.split('\n')[1]) if len(t.split('\n')) > 1 else '?')
title = [l for l in t.split('\n') if l.strip() and 'COMPLETE' not in l][0].strip()
print('标题:', title, '| 词数:', wc(title))
