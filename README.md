# Paper Workbench — 论文写作审查全流程工作台

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

> **可选依赖 DSH Agent**：若本机已安装 [DSH](https://github.com/)（端口 3080），AI 生成会优先委托给 Agent 以利用技能系统；未安装时自动回退到 OpenAI 兼容直连 LLM，工作台完全独立可用。

> **定位声明**：工作台定位 = **AI 干 80% 体力活、人守 20% 核心判断**的效率倍增器——检索/搭架/起草/渲染/润色/排版/拆审稿意见交给工作台，方向取舍/故事线/学术观点/图表结论/术语把关/投稿核对/回复策略由人守住。可投稿的文章 = 人的判断 + AI 的体力；AI 是效率倍增器，不是自动出稿机。分工总纲（环节级分工表 + 八步人工判断点）唯一权威源在 `flow.md`「总纲」节，本文件不复制表格。


引擎目录: ~/.dsh/papers/workbench/ (本目录)
委托纪律: 核心纪律(契约锁定/引文池/表格程序化渲染/摘要后置/图表路由)已内联到 staged_gen.gen_delegate 委托提示词,不再依赖 ~/.dsh/skills/ 下的技能文件(原 paper-pipeline/paper-staged-gen 技能引用已下线)
Agent 预设: dsh_bridge 从 ~/.dsh/settings.yaml 的 agent-presets.default 动态解析(逐行解析不依赖 yaml 库;文件缺失/解析失败时回退硬编码预设;evolution 预设已下线)
子代理并行会话池: dsh_bridge 内置会话池 acquire_session/release_session/pool_status(容量 POOL_CAPACITY=4, 长期复用不每任务新建, 池状态落盘 .dsh_workbench_pool.json), 供 parallel_gen 波内并发取用
期刊知识库: ~/.dsh/papers/awesome-journal-skills/ (743 期刊,按需读取)

## 组成
- wb.py — 状态机引擎(纯 Python 标准库,零依赖)
- staged_gen.py — 分批生成管线(契约先行+分段生成+段间门禁; 设计见《分批生成方案》)
- Web「分批生成」面板 — 项目详情页段级进度/动作按钮(/api/gen/status, /api/gen/action)
- figure_origin.py — Origin COM 绘图桥（COM+LabTalk 驱动 Origin 2019b 出图）+ origin_mcp_server.py（MCP 服务 origin-figure）
- figure_pptx.py — PPT 绘图路由（python-pptx 程序化绘制示意图/流程图 → PowerPoint COM 导出高清 PNG；源 PPTX 可二次编辑）
- figure_router.py — 绘图三路确定性分发（data→matplotlib/NPG；schematic→PPT 路由；origin→Origin COM）；CLI --json 与 Web POST /api/figure/render
- figure_styles.py — 统一科研配色（ggsci NPG/AAAS、Okabe-Ito、Paul Tol）与 matplotlib 出版级预设
- templates/ — 6 阶段产物模板(21 个,含 article/review/thesis 类型变体与 CSL 样式)
- checklists/ — 6 阶段检查清单(review 阶段含审查流水线 8 步)
- workbench_mcp.py — **跨生态 MCP 服务**(stdio):任何支持 MCP 的 agent(Claude Code/Cursor/Codex/Qoder/TRAE/DSH)注册后可自主调用全部工作台工具与 500+ 学术技能;所有工具调用写入 data/tool_ledger.jsonl 台账,process_audit 比对产物修改时间暴露"绕过工具链的直接修改"
- register_mcp.py — 一键注册/注销 paper-workbench MCP 到本机各 agent 生态(Qoder/Cursor/Codex 自动写入,Claude Code/TRAE 打印配置片段)
- runner.py — 任务派发层(方案B):收到写论文指令生成八步任务书(flow.md 协议),派发给 dsh/claude/codex 执行者;强制检索/门禁/绘图/导出走工作台 MCP(防阳奉阴违),全程台账留痕
- subagent_writer.py — 经 dsh 子代理会话的可选章节写作通道(任务卡派发+输出协议回收+同套段级门禁,子代理产出无信任豁免;派发台账 draft/orchestration/dispatch-log.jsonl;入口 `generate section --via subagent`)
- integration_qc.py — 整合质检(纯机械/确定性,零 LLM):引用首现确定性重编号/契约术语归一报告/衔接缺口定点补丁清单;CLI `python integration_qc.py <项目> [--apply-refs] [--json]`,报告写入 manuscript/qc_report.json
- parallel_gen.py — 依赖图驱动的并行分段写作: dependency_graph 拓扑分波(_topo_waves, 环依赖降级末波)+波内会话池并发+尾部摘要锚点注入下游任务卡+失败降级 staged_gen.gen_section 单体路径; 入口 `wb.py generate parallel [--concurrency N] [--timeout S]`（会话池在 dsh_bridge, 容量 4）
- web/ — 桌面风格本地 Web UI + API(项目/技能/数据分析/AI 助手)
  - server.py — HTTP 服务(默认 8123)
  - index.html — 桌面风格前端
  - charts.py — 数据图表(matplotlib PNG,缺失自动 SVG)
  - ai_client.py — OpenAI 兼容 API 客户端

## 跨生态 MCP 服务(任何 agent 自主调用, 2026-08-23)

工作台核心能力与 ~/.dsh/skills 下 500+ 学术技能已封装为标准 MCP 服务,
不再绑定 DSH 委托管道——任何 agent 注册后即可:

    # 一键注册(Qoder/Cursor/Codex 自动写入配置; Claude Code/TRAE 打印片段)
    python register_mcp.py

核心工具:`search_skills`(按任务搜技能,中文 query 亦可)/`read_skill`/`record_skill_use`
/`quality_check`/`mechanical_fix`/`used_refs`/`lang_check`/`figure_render`(三路绘图路由)
/`export_docx`/`process_audit`/`ledger_query`/`list_projects`/`project_status`。

**防"阳奉阴违"机制**:所有工具调用记录台账(data/tool_ledger.jsonl);
`process_audit` 比对稿件修改时间与台账——修改晚于最近 quality_check 判
P1(unverified_edit),晚于一切后处理工具判 P0(bypassed_toolchain),
近 7 天活跃修改但零技能登记判 P2(no_skill_engagement)。工具纪律详见
本仓库 flow.md「工具纪律」节。

## 快速开始

    python wb.py init "大语言模型多智能体协作机制研究" --journal "Nature Machine Intelligence"
    python wb.py next      # 看当前阶段要做什么
    python wb.py check research 1   # 完成一项勾一项
    python wb.py stage journal      # 产物齐全后推进
    python wb.py review-book        # 审查阶段: 生成任务工作簿

## 状态机

    research → journal → framework → draft → review → submit

## 审查流水线(review 阶段,8 步)

1. verify-claims — Claim-证据映射审计
2. verify-citations + nature-ref-verifier — 引用真实性逐条核验
3. stats-reporting-audit — 统计报告审计
4. simulate-reviewers / nature-reviewer / paper-reviewer — 模拟审稿 2-3 视角
5. refactor-structure / reflect-paper — 结构与叙事审计
6. nature-polishing / polish-prose — 语言润色与 AI 味去除
7. 对应期刊 submission skill / preflight-check — 格式 preflight
8. check-originality — 原创性检查

问题按 P0(学术诚信/致命)/P1(强烈建议)/P2(润色)分级,全部 P0/P1 关闭后进入 submit。

## 所有命令

    python wb.py init "方向" [--journal 期刊] [--dir 父目录] [--lang zh|en] [--type article|letter|review]
    python wb.py status | next | summary | doctor
    python wb.py stage <research|journal|framework|draft|review|submit> [--force]
    python wb.py new <stage>
    python wb.py check <stage> <n> [--uncheck]
    python wb.py recommend "研究方向" [--dir 项目目录]
    python wb.py review-book     # 生成审查任务工作簿(8 步)
    python wb.py review-auto     # 半自动执行可代码化的审查步骤(引用核验/统计审计/原创性/格式/结构/PaperSpine),产物写入 review/*.md 并汇总进 tasks.md
    python wb.py import 稿件.docx|.pdf   # 导入外部稿件 → manuscript/imported_*.md
    python wb.py generate init            # 分批生成: 初始化 draft/ 结构
    python wb.py generate contract [--ai] # 生成契约(范围/大纲/图表契约/引文分配/术语), 人工锁定
    python wb.py generate section --sid S1 [--via normal|subagent] [--dry-run|--accept]  # 分段生成(段级门禁+重试); --via subagent 经 dsh 子代理会话派发(产出无信任豁免,同套门禁),不传则 ai_client 直连原路径不变
    python wb.py generate parallel [--concurrency N] [--timeout S]  # 并行分段写作: 依赖图拓扑分波+会话池(容量4)并发+摘要锚点+失败降级单体路径(前置同 section: 契约必须已锁定)
    python wb.py generate status          # 段级进度
    python wb.py generate assemble        # 拼装(自动按契约插入已渲染表格、前置摘要产物)
    python wb.py generate tables          # S7: 渲染 draft/tables/*.json → 标准管道表(校验后插入)
    python wb.py generate tables --extract [--src 文件]  # 从现有稿件提取管道表 → JSON(迁移)
    python wb.py generate tables --gen --tid "Table 1"   # 委托 AI 按契约产行数据 JSON
    python wb.py generate abstract [--dry-run]  # S6: 摘要后置生成(基于各段摘要)+论断对齐校验
    python wb.py generate delegate        # 三期: 委托 DSH Agent 编排全流程(核心纪律内联在委托提示词,不依赖技能文件)
    python wb.py litmap "方向" [--dir 项目目录]   # 选题文献地图(可选前置增强,不计入门禁);模块实现为独立文件 litmap.py,wb.py 薄委托注册
    python wb.py rebuttal [--dir 项目目录]        # 审稿回复逐条草稿(可选增强,不计入门禁;策略与语气由人定);模块实现为独立文件 rebuttal.py,wb.py 薄委托注册
    python integration_qc.py <项目> [--apply-refs] [--json]  # 整合质检(机械/确定性,默认只报告不写盘; 引用重编号为确定性代码禁止 LLM)

任意目录运行需 --dir <项目路径>;未指定时自动发现 ~/.dsh/papers 下的唯一项目。

## 目录维护约定（2026-08-22 精简后）

- **一次性脚本归档**：仅为单个项目/单次调试服务的脚本（`apply_*`/`parse_*`/`debug_*`/`diag_*` 等）放 `scripts/_archive/`，不进 `README` 或 `AGENTS.md`；参数化、可跨项目复用的检查脚本留在 `scripts/` 顶层。
- **禁用 .bak 备份**：本目录是 git 仓库，历史快照一律走 `git commit`；修改前需要快照时先提交（或打标签），不再产生 `*.bak*` 文件。
- **新工具优先独立模块**：新增能力优先写成独立模块（如 `refs_pipeline.py`），通过 `wb.py`/`toolbox.py` 注册命令接入，避免继续膨胀单体文件。


## 开源工具箱（toolbox.py）

统一封装多个开源工具，供 CLI / Web / Harness 子代理调用：

- 文献检索：OpenAlex、arXiv、Crossref(429/5xx 自动指数退避重试)
- DOI 元数据：Crossref；arXiv 预印本 DOI(10.48550)自动走 arXiv API 二次核验
- BibTeX 解析与核验：bibtexparser + Crossref + arXiv
- 引用收窄：used-refs 从正文 [n] 引用反推参考文献使用清单(候选池 → 最终引用表)
- 数据分析与图表：pandas + matplotlib + seaborn

## 引文管线（refs_pipeline.py，2026-08-22 开源集成）

基于 habanero（CrossRef 官方客户端）+ citeproc-py + pybtex 的参考文献核验/修复/格式化管线：

    python refs_pipeline.py fix framework/references.md [--apply] [--report PATH]  # 全量核验+标题反查修复
    python refs_pipeline.py format framework/references.md --style crib            # CSL 渲染(数字制)
    python refs_pipeline.py verify framework/references.md                          # 只读核验
    python wb.py refs-fix framework/references.md [--apply]                         # 等价入口
    python toolbox.py format-refs framework/references.md --style crib              # 等价入口

- `fix` 默认预览模式：生成 `review/ref-fixes.md` 修订报告；`--apply` 写回 bibtex 块
- `--style crib` 映射到 Taylor & Francis NLM 数字制 CSL（CRIB 无专属样式）；首次使用自动从 Zotero 样式库/GitHub API 下载到 `templates/csl/`
- 依赖见 `web/requirements.txt`（habanero / citeproc-py / pybtex）

示例：

    python toolbox.py search "大语言模型 多智能体" --sources openalex,arxiv,crossref,pubmed --limit 20
    python toolbox.py build-refs "protoplast fusion fungi" --out framework/references.md --append framework/references.md
    python toolbox.py fetch 10.1038/nature14539
    python toolbox.py verify-bib framework/references.md
    python toolbox.py used-refs 项目目录 [--write]   # 正文 [n] 引用反推使用清单,收窄候选池
    python toolbox.py format-refs framework/references.md --style springer-numeric
    python toolbox.py audit-stats manuscript/main.md
    python toolbox.py originality manuscript/main.md --corpus .
    python toolbox.py cn2bib cnki题录.txt --out 中文文献.bib   # CNKI 导出的 GB/T 7714 题录 → BibTeX
    python toolbox.py export manuscript/main.md --format latex
    python data2paper.py fill .            # 自动扫描 data/ 生成 Results 统计、图表、统计表，并按 framework/figures.md 规划插入正文
                                           # 表按规划识别: 方差分析类规划自动生成 ANOVA 表(F/p/η²);同源同分组表去重;重跑幂等刷新(HTML 注释标记块)

## Web 桌面端功能

- 项目工作台:建项目、推荐期刊、阶段状态、检查点勾选(清爽圆点列表,整行可点)、产物查看、项目信息收集（intake.md，先问清楚再搭框架）;URL 带 `?sel=项目路径` 可直达项目详情
- 质量诊断:运行质量门禁后逐条显示 严重级 + 问题定位(文件:行号)+ 一键修复(可自动修:Data Availability / Figure Legends / 图表填充 / 引用收窄清单;需人工的「定位」切到可视化预览,直接在渲染后的稿件中标明问题所在段落/表格/代码块,红色高亮+左侧竖条+闪烁提示)
- 可视化预览:不用导出，直接查看项目进度、自动生成的图表、稿件 Markdown 渲染预览
- 技能管理:列出 ~/.dsh/skills 下技能,可启用/禁用
- 数据分析:粘贴 CSV/JSON,生成柱状/折线/散点/饼图/箱线图/小提琴图/直方图/面积图/热力图(PNG,缺 matplotlib 时 SVG)
- AI 助手:配置 OpenAI 兼容 API(Base URL/Key/Model),自由对话、AI 生成阶段产物、一键自动完成当前阶段
- AI 工具箱模式:自由对话勾选「🔧 工具箱模式」后,AI 自动调用 文献检索/参考文献生成/质量门禁/统计审计/DOI 核验/数据统计 6 个真实工具再回答(函数调用式 Agent),调用记录随回复展示
- 设置:工作台信息；侧边栏可一键切换深色/浅色主题

启动 Web:双击 `web/start-workbench.bat`,或 `python web/server.py`。

## 打包独立 exe（桌面版）

```bash
python build_exe.py    # PyInstaller 打包 → dist/PaperWorkbench/PaperWorkbench.exe
```

- onedir 模式,含 Python 运行时 + 全部依赖(matplotlib/pandas/scipy/pypandoc/pywebview 等),双击即用,无需本机 Python。
- 打包后引擎自动切换:run_wb 函数直调、模板从资源目录读取、最近项目记录写用户目录。

## 质量体系（小修目标）

- `quality_rules.md` — 从 nature-writing / write-scientific-manuscript / polish-prose / simulate-reviewers / nature-reviewer 等核心 skill 提炼的写作与审稿准则。
- `skill_routing.md` — 技能路由规则，避免多套写作/审稿风格冲突。
- `lessons.md` — 每次实战后的经验沉淀。
- 质量门禁：`python toolbox.py quality-check <项目目录>`，P0/P1 清零后才允许进入 submit；会检查占位符、图表规划、参考文献数量（默认 ≥80，常见 80-120）与近 5 年占比。
- 门禁同时输出 0-100 打分卡（P0=-30/P1=-10/P2=-3；≥90 可投 / 70-89 小修 / 50-69 大修 / <50 不可投），Web 工具箱页直接显示。
- 质量收敛历史：显式质检（CLI `quality-check` / Web「运行质量检查」）自动追加打分到 `<项目>/review/quality-history.json`（保留 50 条），首页项目卡绘制 0→可投 收敛趋势线。
- `build-refs` 支持自动多轮补取（不足目标数时加大 limit 重试，最多 3 轮）、近 5 年优先且同档按被引次数排序、高相关条目（标题与检索词匹配 ≥2）标注 `% 高相关`。
- `wb.py stage submit` 会先自动跑质量门禁，存在 P0/P1 时默认拒绝推进（可用 `--force` 显式跳过）。
- Web 工具箱页也提供“质量门禁”按钮。
- 冒烟测试：`python smoke_test.py`（本地验证编译、状态机、图表、质量门禁、数据填稿、Web API）。

## 桌面版

- 启动器: `启动桌面版.bat`（带控制台） / `启动桌面版-无控制台.bat`
- 或命令行: `python desktop.py`
- 依赖: `pip install pywebview`（已安装）
- 效果: 打开独立桌面窗口，内置本地 Web 工作台，关闭窗口自动停止服务