# -*- coding: utf-8 -*-
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

final = open(r'D:\桌面\综述\期刊要求\重订稿\重订稿_投稿前修订_全文对照.txt', encoding='utf-8').read()

checks = {
    '新 DOI (10.1016/s2225-4110(16)30164-x)': '10.1016/s2225-4110(16)30164-x' in final,
    '旧 DOI 已清除': '10.4103/2225-4110.106538' not in final,
    'S3 引用': '(Supplementary Table S3)' in final,
    'S4 引用': '(Supplementary Table S4)' in final,
    'S5 引用': '(Supplementary Table S5)' in final,
    'S6 引用': '(Supplementary Table S6)' in final,
    'S7 引用': '(Supplementary Table S7)' in final,
    'P1 语法修正': 'bacterially derived tryptophan' in final,
    'P2 搭配修正': 'promoted blastospore-to-hypha transition' in final,
    'P3 表达修正': 'established direct links between these genes and' in final,
    'P4 措辞修正': 'prolonged development' in final,
}

all_ok = True
for label, ok in checks.items():
    print(('✓' if ok else '✗ FAIL'), label)
    if not ok:
        all_ok = False

print()
print('== 全部通过 ==' if all_ok else '== 存在未通过项！==')
