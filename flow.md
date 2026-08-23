# 论文写作八步编排协议（flow.md）

> 工作台的标准编排路径。任何 agent 用工作台写作，必须走这条流程；每一步有明确的
> 输入 → 动作 → 工具 → 门禁 → 输出 → 推进条件。流程与 `wb.py` 六阶段状态机、
> `staged_gen` 分段生成管线一一对应。
> 版本：2026-08-23（用户确认的八步流程 + 断点①②补齐）

## 总览

```
①确定方向 → ②确定期刊 → ③检索文献 → ④确定框架
→ ⑤文献↔章节匹配 → ⑥skill 分段写作 → ⑦逻辑校验 → ⑧拼装审核
```

推进总原则：**每步门禁通过才进下一步**；断点①（skill 方法论）在 ⑥ 内联强制，
断点②（逻辑一致性）在 ⑦ 半自动校验。

---

## ① 确定方向

- **输入**：研究方向一句话（可含目标期刊/中英文/类型）
- **动作**：`wb.py init "方向" [--journal J] [--lang zh|en] [--type review|article]`
- **工具**：wb.py（状态机）
- **门禁**：项目目录 + state.json 创建成功
- **输出**：`<papers>/<slug>/`（含空模板）
- **推进条件**：方向已澄清（Phase 0 四问：方向/期刊/语言/类型）

## ② 确定期刊

- **输入**：研究方向 + 候选期刊意愿
- **动作**：期刊调研——`journal` 阶段
- **工具**：`literature_search` / `web_search` / `web_extract`（查 author guidelines）
- **门禁**：`journal/chosen.md` 已生成（含 CRIB 要求：字数/参考文献格式/图表规范）
- **输出**：`journal/chosen.md` + `journal/shortlist.md`
- **推进条件**：目标期刊确定，其要求已写入 chosen.md

## ③ 检索文献

- **输入**：研究方向 + 期刊范围
- **动作**：多源检索 → 去重 → DOI 核验 → 生成文献池
- **工具**：`literature_search`（OpenAlex/arXiv/Crossref/PubMed）、`build_references`、
  `fetch_doi`、`web_search`（灰色文献/中文库验证）
- **门禁**：文献池 `framework/references.md` ≥ 期刊要求条数；近 5 年占比 ≥ 40%
  （同行评议条目口径）；每篇含 DOI/作者/年份
- **输出**：`framework/references.md` + `research/search-log.md`（可复现检索记录）
- **推进条件**：检索覆盖与文献池达标，检索日志可复现

## ④ 确定框架

- **输入**：文献池 + 期刊范文结构
- **动作**：按期刊范文拆解结构 → 生成逐节框架 + 图表规划
- **工具**：`read_skill`（读期刊 skill / study-exemplars）
- **门禁**：`framework/outline.md`（每节目标/要点/字数）+ `framework/figures.md` 规划完整
- **输出**：`framework/outline.md` / `framework/figures.md`
- **推进条件**：框架与图表规划经用户确认

## ⑤ 文献↔章节匹配

- **输入**：文献池 + 框架大纲
- **动作**：`generate contract`——生成契约，含引文分配表（每条文献 → 支撑章节）
- **工具**：`generate contract`（可 `--ai` 起草）
- **门禁**：**契约锁定**（S0 人工检查点，不可跳过）；引文分配覆盖全部文献池
- **输出**：`draft/contract.md`（范围/大纲/图表契约/引文分配/术语）
- **推进条件**：契约已锁定 → 段落生成才放行

## ⑥ skill 分段写作

- **输入**：锁定契约 + 文献池 + 章节方法论
- **动作**：逐段 `generate section --sid Sx`
- **工具**：`generate section`（工作台组装 prompt：契约范围 + 文献池 + 写作约束 +
  **本节方法论内联**——按章节类型自动注入 Results/Discussion/Methods/Intro 论证纪律）
- **门禁**：段级五件套——机械检查 / 引文⊆分配池(P1) / 字数预算 / 引用密度 / 段落主题句
  - 失败分级：L0 规则修复(0 token) → L1 定点修补(~1/10 token) → L2 整段重写(保底)
  - `--accept` 必须带 `--reason`（唯一旁门已留痕）
- **输出**：`draft/sections/<sid>-*.md`
- **推进条件**：全部段落 `done`（门禁通过或带理由接受）

## ⑦ 确定逻辑合理

- **输入**：全部已完成段落
- **动作**：逻辑一致性校验——跨章节矛盾 / 段间衔接 / 过度宣称
- **工具**：`generate assemble` 内置 `_assemble_logic_check`
  （跨章节矛盾 P0：引言 vs 正文矛盾断言；段间衔接 P2：相邻段首句无过渡；
  过度宣称 P1：结论强度超出证据）
- **门禁**：逻辑校验**提示**（不硬拦截——启发式，人工确认；P0 跨章节矛盾必须修复）
- **输出**：`manuscript/main.md` + 逻辑校验提示清单
- **推进条件**：P0 跨章节矛盾已修复，其余提示已人工评估

## ⑧ 拼装审核

- **输入**：逻辑校验通过的 `manuscript/main.md`
- **动作**：全量审查——`review-auto`（引用核验/统计/原创性/格式/结构/PaperSpine/
  学术规范）+ 模拟审稿（simulate-reviewers）
- **工具**：`quality_check`（全量门禁 30+ 规则）、`mechanical_fix`、`export_docx`
- **门禁**：P0/P1 全部关闭；`process_audit` clean；质量分达期刊可投线
- **输出**：`submit/cover-letter.md` + `export/manuscript.docx` + `review/final-report.md`
- **推进条件**：门禁 P0/P1=0，投稿材料齐备

---

## 断点①：skill 方法论内联（⑥ 强制，不依赖 agent 自觉）

`build_section_prompt` 按章节类型自动内联方法论条款（而非让 agent 去 read_skill）：
- Results → 证据→结论分级、因果断言须有对照、不把相关当因果
- Discussion → 四段式（发现→对比→局限→展望）、预判审稿人反对意见
- Methods → 可复现性、统计方法说明
- Intro → 漏斗结构、事实后跟引用
- 默认 → evidence-claim 分级、段落主题句先行

## 断点②：逻辑一致性校验（⑦ 半自动）

`_assemble_logic_check` 在 assemble 拼装后自动执行，返回 warnings：
- 跨章节矛盾（P0，词库已扩展单复数形式，toolbox E39 兜底）
- 段间衔接（P2，相邻段首句无衔接词/关键词重复 ≥3 处）
- 过度宣称（P1，复用 overstatement_check）

## 工具纪律（叠加在工作台 MCP 之上）

- 检索必须走工具（literature_search/web_search），禁止凭记忆编造文献
- 写作前 search_skills + read_skill + record_skill_use（台账留痕）
- 修改后必须 quality_check 复检（process_audit 抓未验证修改）
- 图表 figure_render、导出 export_docx，禁止手写绕过
