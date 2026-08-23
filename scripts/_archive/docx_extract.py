# -*- coding: utf-8 -*-
"""提取 docx 纯文本（无 python-docx 依赖，直接解 XML）"""
import zipfile, re, sys, io, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def extract_docx_text(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read('word/document.xml').decode('utf-8', errors='replace')
    # 段落分隔
    xml = xml.replace('</w:p>', '\n')
    # 制表符
    xml = xml.replace('<w:tab/>', '\t')
    # 删除所有标签，保留文本
    text = re.sub(r'<[^>]+>', '', xml)
    # 清理多余空行
    lines = [l.rstrip() for l in text.split('\n')]
    return '\n'.join(lines)

if __name__ == '__main__':
    path = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    txt = extract_docx_text(path)
    if out:
        with open(out, 'w', encoding='utf-8') as f:
            f.write(txt)
        print('提取完成 ->', out, '字符数:', len(txt))
    else:
        print(txt[:3000])
