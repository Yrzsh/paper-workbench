# -*- coding: utf-8 -*-
"""最终完整性验证：docx 参考文献 90 条 + 关键结构"""
import sys, io, re
from docx import Document

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

doc = Document(r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_NLM引用版.docx')
paras = [p.text for p in doc.paragraphs]
full = '\n'.join(paras)

# 1. 参考文献条数
ref_start = None
for i, p in enumerate(paras):
    if p.strip() == 'References':
        ref_start = i
        break
refs = paras[ref_start+1:]
ref_nums = []
for p in refs:
    m = re.match(r'^\s*(\d+)\.\s', p)
    if m:
        ref_nums.append(int(m.group(1)))
print('参考文献条目: %d (期望 90)' % len(ref_nums))
missing = [n for n in range(1, 91) if n not in ref_nums]
print('缺失编号:', missing if missing else '无 ✓')

# 2. 编号连续性
print('编号范围:', min(ref_nums), '-', max(ref_nums) if ref_nums else '-')

# 3. 关键修改确认（正文中）
print()
print('=== 最终内容确认 ===')
checks = {
    'Ref 3 新 DOI': '10.1016/s2225-4110(16)30164-x' in full,
    'Ref 3 旧 DOI 不存在': '10.4103/2225-4110.106538' not in full,
    'S1-S8 全部被引用': all('Supplementary Table S%d' % i in full for i in range(1, 9)),
    'NLM 引用格式 (句点在括号后)': bool(re.search(r'\)\.\s', full)),
    '语言微调 P1': 'bacterially derived tryptophan' in full,
    '语言微调 P3': 'established direct links between these genes and' in full,
    '4 张表': len(doc.tables) == 4,
    '图注 2 条': full.count('Figure 1.') + full.count('Figure 2.') >= 2,
}
for k, v in checks.items():
    print(('✓' if v else '✗'), k)

# 4. 分页/结构标记
print()
print('=== 结构段落 ===')
for h in ['Abstract', 'Keywords', 'Statement of Significance', '1. Introduction',
          '5. Conclusions', 'Acknowledgments', 'Declarations', 'References',
          'Tables', 'Figures', 'Figure Captions']:
    print('  %-30s: %s' % (h, '✓' if h in [p.strip() for p in paras] else '✗'))
