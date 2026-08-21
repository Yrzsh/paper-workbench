# -*- coding: utf-8 -*-
"""交付：复制最终修订版到用户目录 + 生成修改说明"""
import shutil, sys, io, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

outdir = r'D:\桌面\综述\期刊要求\重订稿'
os.makedirs(outdir, exist_ok=True)

# 1. 最终修订版全文
src = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_AB_final.txt'
dst = os.path.join(outdir, '重订稿_投稿前修订_全文对照.txt')
shutil.copy2(src, dst)
print('已复制最终修订版 ->', dst)
print('  文件大小: %d 字节' % os.path.getsize(dst))

# 2. 修改说明
content = """# 投稿前修订说明（Critical Reviews in Biotechnology）

**日期**: 2026-08-11
**对象**: 《中国被毛孢菌株改良综述_问题修订版.docx》正文
**性质**: 首投稿前修订（此前审稿为 AI 模拟，未实际投出）

---

## 一、必须修改（内容/完整性）

### 1. 参考文献 3 的 DOI 错误
- 原文: `doi:10.4103/2225-4110.106538`（HTTP 404，无效）
- 改正: **`doi:10.1016/s2225-4110(16)30164-x`**
- 说明: Lo HC, et al. 2013, J Tradit Complement Med（Crossref 已核实标题/期刊/作者均匹配）

### 2. 补充材料 S3–S7 未在正文引用（T&F 要求补充材料必须在正文中显式引用）
已插入 5 处引用（见修订版全文）：
| 补充表 | 插入位置 | 修改后文本 |
|---|---|---|
| S7 术语表 | §1.2 命名约定句末 | `...natural-complex contexts (Supplementary Table S7).` |
| S5 争议表 | §3.6 退化争议句 | `...remain premature. (15, 16; Supplementary Table S5)` |
| S4 目标矩阵 | §3.5 代谢靶点段末 | `...81, 87; Supplementary Table S4)` |
| S3 边界条件 | §4.2 段末 | `...completion in H. sinensis. (Supplementary Table S3)` |
| S6 报告清单 | §4.4 段末 | `...production-ready breeding. (Supplementary Table S6)` |

### 3. 图表仍是占位符
- 目录已有 Figure_1_600dpi.tif/jpg 与 Figure_2_600dpi.tif/jpg 成品图
- 投稿前需: 插入图片到 `[Insert Figure 1/2 near here]` 位置、核对图注编号、检查 600dpi 分辨率
- 建议用 `[Insert Table 1-4 near here]` 位置插入 4 张表格

### 4. 声明部分占位符（投稿前必须填完）
- 作者姓名/单位/国家/机构邮箱/ORCID/通讯作者
- CRediT 作者贡献、基金、利益冲突、数据可得性
- 注意: 利益冲突需披露与 Ref 84-86 的作者合作/共著关系（如有）

---

## 二、建议修改（语言微调，已在修订版全文应用）

| 位置 | 原文 | 修订 | 理由 |
|---|---|---|---|
| §3.3.1 | bacterial-derived tryptophan | **bacterially derived** tryptophan | 副词修饰分词，语法规范 |
| §3.3.1 | increased blastospore-to-hypha transition | **promoted** blastospore-to-hypha transition | 动词搭配更自然 |
| §3.4.3 | Deletion of ... directly linked selected genes to ... | **established direct links between these genes and** ... | 表达更精确 |
| §1.1 | long development | **prolonged development** | 避免与前句 life cycle 重复 |

---

## 三、格式提醒（建议但可选）

1. **引用格式**: 正文当前用圆括号 `(1–3, 9, 10)`；T&F Vancouver 规范用方括号 `[1-3]`。投稿系统可能自动处理，但建议按期刊模板统一。**共 37 处圆括号引用。**
2. **参考文献作者格式不一致**: Ref 1 全列 6 位作者，Ref 15/21/22/38/90 等用 `X, et al.`。T&F Vancouver 要求列前 6 位后加 et al.，建议统一。
3. **摘要词数**: 222/250 ✓（限制内）
4. **Statement of Significance**: 85/100 ✓（限制内）
5. **拼写**: 全文英式 -ise 统一 ✓（optimise/characterise/stabilise 等一致）
6. **词数**: 8,382 词 + 表格/图约 9,500 词，符合 CRIB 综述体量 ✓
7. **检索时效**: 检索截止 2026-07-14，今天已 2026-08-11。投稿前请按补充材料 S1 提示重跑检索并记录（作者在 S1 中已自行注明此要求）。

---

## 四、引用审计结果（Crossref 逐一验证）

- 90 条参考文献: 编号连续性 100% 完整（无缺失/重复/悬空）✓
- 60 个 DOI: 59 个验证通过 ✓，1 个修正（Ref 3，见上）
- 抽查无 DOI 文献（Ref 33/41/48/49）: 全部真实存在 ✓
- 2026 年新文献（Ref 87 Liu 2026 / Ref 90 Khalid 2026）: 真实存在 ✓

---

## 五、文件清单

- `重订稿_投稿前修订_全文对照.txt` — 含全部修改的修订版全文
- 本说明 — 修改清单与核对表
- 原 docx 未改动（请在 Word 中按本说明 + 对照文本应用修改）
"""
md_path = os.path.join(outdir, '投稿前修订说明.md')
with open(md_path, 'w', encoding='utf-8') as f:
    f.write(content)
print('已生成修改说明 ->', md_path)
