# -*- coding: utf-8 -*-
"""验证生成的 Word 文档（修正版）"""
import sys, io, re
from docx import Document

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

doc = Document(r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_NLM引用版.docx')

paras = [p.text for p in doc.paragraphs if p.text.strip()]
full_text = '\n'.join(paras)
print('段落数:', len(paras), '| 表格数:', len(doc.tables))

# 1. NLM 格式实际检查：找几处引用上下文
print()
print('=== NLM 引用格式抽查 ===')
for frag in ['Natural production is constrained', 'This boundary is especially important',
             'remain premature', 'most remain associational']:
    idx = full_text.find(frag)
    if idx >= 0:
        seg = full_text[idx:idx+260].replace('\n', ' ')
        print('  ...%s...' % seg[:250])
        print()

# 统计括号引用前后字符
ref_re = re.compile(r'\(((?:\d[\d\s,\u2013\u2014;]*|Supplementary Table S\d+))\)')
before_paren_ok = 0
after_paren_ok = 0
total = 0
for m in ref_re.finditer(full_text):
    total += 1
    j = m.start() - 1
    while j >= 0 and full_text[j] in ' \t':
        j -= 1
    if j >= 0 and full_text[j] == '.':
        before_paren_ok += 1
    k = m.end()
    while k < len(full_text) and full_text[k] in ' \t':
        k += 1
    if k < len(full_text) and full_text[k] == '.':
        after_paren_ok += 1

print('括号引用总数: %d' % total)
print('括号前是句点(不合NLM): %d' % before_paren_ok)
print('括号后是句点(符合NLM): %d' % after_paren_ok)

# 2. 表格结构（修正解包）
print()
print('=== 表格结构 ===')
for i, t in enumerate(doc.tables, 1):
    r, c = len(t.rows), len(t.columns)
    hdr = t.rows[0].cells[0].text[:35] if t.rows else ''
    print('Table %d: %d 行 x %d 列 | 表头首格: %s' % (i, r, c, hdr))
    # 打印第二行看数据是否分对
    if len(t.rows) > 1:
        print('   第2行: ' + ' | '.join(c.text[:22] for c in t.rows[1].cells))
