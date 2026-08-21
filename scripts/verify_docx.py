# -*- coding: utf-8 -*-
"""验证生成的 Word 文档"""
import sys, io, re
from docx import Document

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

doc = Document(r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_NLM引用版.docx')

# 1. 段落统计
paras = [p.text for p in doc.paragraphs if p.text.strip()]
print('段落数:', len(paras))
print('表格数:', len(doc.tables))
print()

# 2. 关键内容检查
full_text = '\n'.join(paras)
checks = {
    '标题 (Strain Improvement of Hirsutella sinensis...)': 'Strain Improvement of Hirsutella sinensis' in full_text,
    '新 DOI': '10.1016/s2225-4110(16)30164-x' in full_text,
    '旧 DOI 已清除': '10.4103/2225-4110.106538' not in full_text,
    'S3 引用': 'Supplementary Table S3' in full_text,
    'S4 引用': 'Supplementary Table S4' in full_text,
    'S5 引用': 'Supplementary Table S5' in full_text,
    'S6 引用': 'Supplementary Table S6' in full_text,
    'S7 引用': 'Supplementary Table S7' in full_text,
    'P1 语法': 'bacterially derived tryptophan' in full_text,
    'P3 表达': 'established direct links between these genes and' in full_text,
    'NLM 格式示例 (citation. (1–3, 9, 10))': bool(re.search(r'\.\s*\(\d[\d\s,–-]*,', full_text)) or 'contexts. (Supplementary' in full_text,
}
for label, ok in checks.items():
    print(('✓' if ok else '✗'), label)

# 3. 结构顺序检查
order = ['Abstract', 'Keywords', 'Statement of Significance', '1. Introduction',
         '2. Materials and Methods', '3. Results', '4. Discussion', '5. Conclusions',
         'Acknowledgments', 'Declarations', 'References']
pos = []
for h in order:
    idx = full_text.find(h)
    pos.append((h, idx))
print()
print('=== 结构顺序 ===')
ok_order = True
for i in range(len(pos) - 1):
    if pos[i][1] == -1 or pos[i+1][1] == -1 or pos[i][1] > pos[i+1][1]:
        print('✗ 顺序异常:', pos[i][0], '->', pos[i+1][0])
        ok_order = False
print('✓ 结构顺序正确' if ok_order else '✗ 结构顺序有问题')

# 4. 表格行列数验证
print()
print('=== 表格结构 ===')
expected = [('Table 1', 7, 4), ('Table 2', 16, 4), ('Table 3', 11, 5), ('Table 4', 7, 5)]
for t, exp_rows, exp_cols in zip(doc.tables, expected):
    r, c = len(t.rows), len(t.columns)
    status = '✓' if (r, c) == (exp_rows, exp_cols) else '✗'
    print('%s %s: %d 行 x %d 列 (期望 %d x %d)' % (status, exp_rows, t.rows[0].cells[0].text[:30], r, c, exp_rows, exp_cols))
