# -*- coding: utf-8 -*-
"""验证两个新生成的 docx"""
import sys, io
from docx import Document

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

for path, label in [
    (r'D:\桌面\综述\期刊要求\重订稿\修改对照清单.docx', '修改对照清单'),
    (r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_全文_兼容版.docx', '全文兼容版'),
]:
    doc = Document(path)
    paras = [p.text for p in doc.paragraphs if p.text.strip()]
    print('==== %s ====' % label)
    print('段落数:', len(paras), '| 表格数:', len(doc.tables))
    print('前 3 段:', [p[:50] for p in paras[:3]])
    print('后 3 段:', [p[:50] for p in paras[-3:]])
    # 检查总字数
    full = '\n'.join(paras)
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                full += ' ' + c.text
    print('总字数(约):', len(full.split()))
    print()
