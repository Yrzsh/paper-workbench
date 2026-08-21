# -*- coding: utf-8 -*-
"""生成 cover letter 模板 + 更新交付文件"""
import shutil, sys, io, os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

outdir = r'D:\桌面\综述\期刊要求\重订稿'

# ---------- 1. NLM 版修订全文交付 ----------
src = r'C:\Users\北岸\.zcode\workspace\default\paper-workbench\data/reviews/main_review_final_NLM.txt'
dst = os.path.join(outdir, '重订稿_投稿前修订_全文对照_NLM引用版.txt')
shutil.copy2(src, dst)
print('已交付 NLM 版 ->', dst)

# ---------- 2. Cover letter 模板 ----------
cover = r"""# Cover Letter 模板 — Critical Reviews in Biotechnology

> **重要前提（期刊硬性要求）**: CRIB 在未经主编预批的情况下直接拒稿。**必须先**将"选题提案"发邮件给主编
> Lahiru Jayakody 博士（eiccritreviewbiotech@gmail.com）获得主题批准后，才能投稿；cover letter 中必须声明已获预批。
> 本模板中【】为需你填写的内容。

---

**Date**: 【提交日期】

**To**: The Editor-in-Chief
Critical Reviews in Biotechnology

**Subject**: Pre-approved review proposal — "Strain Improvement of Hirsutella sinensis: Direct Evidence, Comparative Lessons, and Biotechnological Priorities"

Dear Dr. Jayakody,

We are pleased to submit our critical review, entitled "Strain Improvement of Hirsutella sinensis: Direct Evidence, Comparative Lessons, and Biotechnological Priorities", for consideration for publication in *Critical Reviews in Biotechnology*.

**1. Pre-approval statement (required)**
We confirm that the review topic was pre-approved by the Editor-in-Chief in correspondence dated 【预批日期】, in accordance with the journal's pre-approval policy. This submission therefore follows the required proposal-based pre-review process.

**2. Novelty and significance (100-word statement, concise)**
This critical review provides the first claim-centred evidence audit of strain improvement in *Hirsutella sinensis*/*Ophiocordyceps sinensis*, systematically separating direct target-lineage evidence from comparative fungal precedent and prospective strategies across 15 defined evidence domains. Unlike earlier reviews focused on cultivation or natural products, it identifies where genetic causality, stability, reproducibility, and application-level validation remain incomplete, and translates this audit into a practical biotechnology roadmap. The review is directly relevant to the journal's biotechnology readership and to Chinese cordyceps cultivation and fermentation industries.

**3. Author expertise (required: demonstrate qualification)**
【此处填写作者在该领域的科研经历：例如——
- 通讯作者长期从事冬虫夏草/中国被毛孢的菌株选育与发酵研究，在【期刊】发表相关论文【X】篇；
- 团队成员在 ATMT 遗传转化、功能基因验证、菌株稳定性与保藏方面具有第一手实验经验；
- 本综述检索截止 2026 年 7 月 14 日，覆盖 PubMed/Web of Science/Scopus/CNKI，并已核验全部阴性技术状态声明。】
(This manuscript was written and edited by the authors; the final English text has been checked by a native scientific English speaker.)

**4. Author details**
Corresponding author: 【姓名】
Affiliation: 【单位】
Country of residence: 【国家】
Institutional email: 【机构邮箱】
ORCID: 【ORCID ID】
All authors: 【逐一列出姓名/单位/国家/机构邮箱/ORCID】

**5. Suggested reviewers (at least 8; experts in the field, no conflicts of interest)**
Note: Recommended reviewers are listed here only in the cover letter, because ScholarOne now provides a single field only for opposed reviewers (i.e., those you do NOT want to review).

1. 【姓名】— 【大学/机构】 — 【email】 — Expertise: 【如 Ophiocordyceps sinensis genetics / 菌株退化】
2. 【姓名】— 【大学/机构】 — 【email】 — Expertise: 【如 Cordyceps militaris CRISPR editing】
3. 【姓名】— 【大学/机构】 — 【email】 — Expertise: 【如 真菌遗传转化 ATMT】
4. 【姓名】— 【大学/机构】 — 【email】 — Expertise: 【如 冬虫夏草人工培育与发酵】
5. 【姓名】— 【大学/机构】 — 【email】 — Expertise: 【如 虫草菌代谢工程】
6. 【姓名】— 【大学/机构】 — 【email】 — Expertise: 【如 真菌菌株稳定性与保藏】
7. 【姓名】— 【大学/机构】 — 【email】 — Expertise: 【如 昆虫病原真菌分子生物学】
8. 【姓名】— 【大学/机构】 — 【email】 — Expertise: 【如 药用真菌基因组与组学】

*Suggested candidates to consider (from the manuscript's cited experts; verify current affiliation/email before use):*
- Prof. 【如 Liu Xingzhong】, Institute of Microbiology, Chinese Academy of Sciences (Hirsutella/Ophiocordyceps taxonomy & cultivation)
- Prof. 【如 Han Richou】, 【单位】(OsMep2/OsCph1/OsPes1 deletion, J Econ Entomol 2024)
- Prof. 【如 Dong Caihong】, 【单位】(mycelial-block ATMT & promoter toolbox, Sci Hortic 2026)
- Prof. 【如 Wang Chengshu】, CAS Center for Excellence in Molecular Plant Sciences (entomopathogenic fungi genomics)
- Prof. 【如 St. Leger / Wang】, (entomopathogen biology)
- Prof. 【如 单位负责人】... (MDPI 2024 ATMT H. sinensis)

【注意：提供真实姓名时必须核实其当前单位与邮箱，并确认不存在利益冲突（例如不得建议共同作者、导师/学生、近期合作者）。】

**6. Opposed reviewers (ScholarOne 单独栏填写，不写在信中)**
【在投稿系统 "opposed reviewers" 栏填写你希望回避的评审人姓名，如与 Refs 84–86 作者有合作关系者或其他利益相关方。】

**7. Manuscript details**
- Article type: Critical Review
- Word count: 7,778 words (journal-equivalent: text + references + 4 tables + 2 figures, at 250 words each), within the 12,000-word limit
- Keywords: Hirsutella sinensis; Ophiocordyceps sinensis; strain improvement; fungal biotechnology; ATMT; genome editing; strain stability; evidence gaps
- Supplementary Information: Supplementary Tables S1–S8 (online-only, not counted in the word limit)
- Figures: 2 figures (600 dpi TIFF/JPG, meeting the 300 dpi colour/600 dpi greyscale requirements)
- Competing interests: 【None / 按实填写，尤其注意 Ref 84–86 相关合作】

**8. Declarations**
- This manuscript has not been published previously and is not under consideration elsewhere.
- All authors have read and approved the submitted version.
- 【如有基金：本工作受【基金号】资助。】

We confirm that no part of this review has been submitted to or published in any other venue, and that the pre-approval requirement has been satisfied.

Thank you for your consideration. We look forward to your response.

Sincerely,

【通讯作者姓名】
【单位】
【邮箱】
【电话（可选）】
"""
md = os.path.join(outdir, 'Cover_Letter_模板.md')
with open(md, 'w', encoding='utf-8') as f:
    f.write(cover)
print('已生成 cover letter 模板 ->', md)
