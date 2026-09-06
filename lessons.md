# Paper Workbench Lessons（实战经验）

> 每次跑完一轮自动写稿/审稿后，把可复用的教训追加到这里。

## 2026-08-16
- **无数据时禁止强结论**：v0.1 在摘要写“fusants showed improved...”，被 3 个审稿人同时判为 P0。修复：改为 protocol / study design，明确 “No experimental data are presented”。
- **“首次/空白”必须系统检索**：只查 OpenAlex/arXiv/Crossref 不够，审稿人会要求中英文数据库；references.md 需补中文文献。
- **Windows 编码坑**：子代理读 UTF-8 文件可能按 GBK 解析，出现 em dash/±/× 乱码。规避：显式 UTF-8；英文稿用 hyphen 代替 em dash。
- **图/表编号要提前对齐**：规划了 Figure 1 / Table 1 但正文没引用，审稿人必挑。
- **参考文献按首次出现顺序编号**：跳号会被审稿人视为不规范。
- **数据自动填稿是刚需**：用户最痛的是实验数据 → Results/图表/统计；data2paper.py 已实现基础版。


## 2026-08-20
- **审计报告本身也会有错**：2026-08-19 的 workbench-audit.html 把已实现的 `dsh_bridge.py`、`/api/agent/delegate` 路由、`dsh-workbench-embed` npm 包全部判为"缺失/不存在"，导致几乎按"方案A 重建委托管道"做无用功。修复前用 grep + read 实地核对代码后才纠正。规则：审计结论必须代码级核验，不能照单全收。
- **真问题只有一条**：`ai_client.generate_artifact`（日常 AI 生成路径）仍走直连 LLM，绕过 DSH Agent。已修复为：DSH 在线且 `ai.use_dsh_delegate=True` 时优先 `dsh_bridge.delegate_task`，失败回退 `chat()`。这样 Agent 能读项目文件、调用 paper-workbench / paper-pipeline 技能系统，生成深度提升。
- **委托路径不是文件而是 JSON-RPC**：架构是 `Web → server.py → dsh_bridge.py → HTTP POST 127.0.0.1:3080 → DSH Agent`，不需要 `~/.dsh/agent-tasks/` 目录。后续不要再尝试创建那个目录作为"修复"。
- **新增配置项**：`app_config.json` 的 `ai` 节增加 `use_dsh_delegate`（默认 true）和 `dsh_delegate_timeout`（默认 600s）；`/api/ai/settings` GET 返回 `use_dsh_delegate / dsh_delegate_timeout / dsh_available` 三个字段，前端可在 AI 助手页开关。
- **代码围栏剥离**：Agent 回复常被 ```markdown ... ``` 围栏包裹，新增 `_strip_code_fence()` 剥掉围栏只留正文，避免写入产物文件时出现围栏残留。


## 2026-08-20 (review-gap-report E31–E45)
- **背景**：在真实跑一篇 *Hirsutella sinensis* 育种综述时，人工审稿两轮发现 15 项工作台未自动检出的问题（E31–E45）。这些问题属于**内容逻辑/学术规范**层面，而非格式/机械层面。
- **已实现检查函数**（追加到 toolbox.py，注册到 quality_check 第 14 节 + review-auto 第 7 步）：
  - `cross_species_inference_check` (E31, P0)：跨物种推断无限定语
  - `title_content_match_check` (E32, P1)：标题物种段落占比 < 40% 而近缘物种 > 40%
  - `systematic_review_claim_check` (E33, P0)：自称系统综述但 Methods 缺检索日期/数据库/检索式/纳排标准/筛选流程
  - `citation_count_consistency_check` (E34a, P1)：正文引用数 vs 文末条目数差值 > 2
  - `same_author_year_suffix_check` (E34b, P1)：同年同第一作者多篇需 a/b/c 后缀
  - `overstatement_check` (E35, P1)：first/directly transferable/guaranteed/breakthrough/strain improvement 误用
  - `review_depth_check` (E36, P1/P2)：有产量数据但无单位换算/稳定性/工业放大讨论
  - `roadmap_timeline_check` (E37/E45, P2)：时间表无依据，跨物种时间外推加重点提示
  - `latex_residue_check` (E38a/E44, P1)：`\textit{}`/`\cite{}`/花括号残留
  - `bom_check` (E38b, P2)：文件首字节 BOM
  - `cross_section_contradiction_check` (E39, P0)：同一技术在引言 vs 正文矛盾断言
  - `species_taxonomy_check` (E40, P1)：*H. sinensis* 与 *O. sinensis* 当作不同物种
  - `table_content_consistency_check` (E41, P0)：表格标 Established 但正文无对应实验报道
  - `pathway_attribution_check` (E42, P0)：Cns1-Cns4/purA 未标注物种来源
  - `citation_suffix_sync_check` (E43, P1)：文末有后缀但正文引用无后缀
- **设计原则**：所有检查函数遵循 toolbox 现有约定——接收 md_text（部分再接收 ref_entries），返回 list[dict]，不修改正文只报告问题；单项检查异常不影响其他项（academic_norm_check 用 try/except 包裹）。
- **物种/通路归属数据**：在 toolbox.py 顶部维护 `SPECIES_RELATIONS` 和 `PATHWAY_ATTRIBUTION` 字典，后续可扩展为外部 YAML。
- **接入点**：`quality_check()` 第 14 节统一调用 `academic_norm_check(text, ref_entries)`；`wb.py cmd_review_auto` 第 7 步生成 `review/academic-norm.md`，按 P0/P1/P2 分组展示并汇总进 `review/tasks.md`。
- **教训**：内容逻辑层面的检查比格式检查更难自动化，必须基于真实稿件审稿反馈持续积累——本批 15 项全部来自 *H. sinensis* 综述两轮人工审稿，而非凭空设计。

## 2026-08-20 (误报修复 + CRIB 补实 + 分离/接回往返)
- **质量门禁四类误报（真实稿件回归暴露）**：
  1. `systematic_review_claim` 命中参考文献标题里的 "systematic review" 与否定了的声称（"rather than a ... systematic review"）→ 只在 References 之前的正文找声称 + 前向 80 字符否定窗口。
  2. `cross_species_inference` 限定语表太窄，把已妥善 hedged 的段落（"not an established..."、"have not been shown to cause"、"Comparative C. militaris studies"）报成 P0 → 扩充否定/比较类限定模式。
  3. `citation_count_consistency` / `same_author_year_suffix` 只认 (Author, Year) 与 [n]；数字风格 (1--3, 9) 全部漏数 → 新增 `_citation_style` 风格识别与 `_numeric_citation_groups` 解析。
  4. 数字引用解析的坑：区间分隔符 `--`（双连字符）要支持；括号内可带尾注 `(21--24; Supplementary Table S4)`，只取开头编号序列；`\d{1,3}(?!\d)` 防止把 (2019) 年份当引用号。
- **chosen.md 必须做实**：本地期刊快照多为 Cloudflare 拦截页；用 Crossref API + 可核验二手指南摘要补实 CRIB 要求（NLM 编号制、编号置标点外、摘要≤250 词、关键词 6-10、正文 7000-8000 词）。投稿前仍需对照官方 ibty.pdf 复核。
- **文献时效性要"加真文献"**：近 5 年占比 33%→40% 靠新增 10 篇 2022-2026 文献（Crossref DOI 逐条核验后入库，见 data/_verified_new_refs.json）；正文插入保持编号按首次出现顺序递增；recency 门禁读的是 `framework/references.md` 候选池——终稿参考文献与池必须同步。
- **架构往返教训**：本日上午曾把工作台分离到 ZCode 工作区（paper-engine/），下午按用户要求接回 dsh。结论：工作台基座保持在 `~/.dsh/papers/workbench`（AI 生成依赖 DSH Agent 委托读项目文件/调技能，这是生成深度来源），不要再做整体搬迁；跨环境共享改进用文件级同步，不用目录级搬迁。
- **检查规则落地后必须用"已妥善处理的真实稿件"回归一遍**——否则把审稿人不会挑的问题报成 P0。本次 H. sinensis 综述 0 分（不可投）→ 97 分（可投/小修）：约 26 分来自误报修复，约 11 分来自 chosen.md/时效性补实。

## 2026-08-21 (A. niger 综述翻车复盘与质量重构)
- **翻车实证**：flash 档跑 *A. niger* 综述，state.json 全程 `stage->xxx [force:未填原因]` 硬闯贡献/数据/质量三道门禁，最终 91 分"可投"放行 83 处问题：`;;`、双句号、缺字段文献、章节归类错误（kojic acid/xylitol 塞进酶产品节）、引文与论述错配、Georgia/Arial 混排。根因四条：流水线脚本无脑附加 `--force`；委托中等模型的写作提示词缺句子/引用纪律与主线锚定；机械错误零拦截；导出无样式模板。
- **门禁收紧**：wb.py 新增 draft→review 文本质量门禁（mechanical_check + citation_context_check）；skip 集合移除 narrative_figorder 恢复图表顺序审查；`--force` 必须带具体 `--reason`，否则拒绝。paper-pipeline SKILL.md 中间阶段禁止 force，仅末阶段可 force 且必须带理由。
- **提示词与档位**：build_stage_prompt 的 draft/review 段新增——句子纪律（≤35 词/句、摘要 ≤250 词、禁连标点）、主线锚定（每节首句声明与主题关系、外围文献用桥接句）、引用纪律（风格唯一、禁空挂、禁虚构编号、禁 `;;`）、章节归属（代谢产物禁入酶/工具节、GRAS 必须带限定语）；review 段要求 P0/P1 必须来自工具真实输出。新增 `ai.tier`（flash/frontier）：flash 档追加产出前自检表指令，frontier 档不加；判定失败默认 flash（安全侧）。**职责边界**：实际模型由 settings.yaml:agent-default-model 决定，frontier 档需用户手动切换为 deepseek-v4-pro；工作台只管策略差异，不做越权模型路由（呼应 2026-08-20 委托管道教训）。
- **新检查函数**（toolbox.py，均注册进 academic_norm_check/quality_check）：mechanical_check/mechanical_fix（CLI：`toolbox.py mechanical[-fix] <file> [--dry-run]`）、reference_completeness_check、citation_context_check、section_scope_check、figure_numbering_check、submission_preflight_check、overstatement_check 的 GRAS 扩展。**新检查一律先 P1 观察、经真实稿件回归清零误报后才提级 P0**（reference_completeness 已分级：核心著录字段（author/year/title）缺失 P1；形态字段（volume/number/pages/DOI）缺失 P2 观察期，待误报清零与来源策略解决后再提级）。
- **导出层**：/api/export docx 现已传入 templates/reference.docx（TNR 12pt/1.5 倍行距/左对齐/标题分层/图注 keep-with-next/页脚页码），导出前走 mechanical_fix 在同目录生成消毒副本（副本必须与 main.md 同目录，否则 _rewrite_image_paths 相对图片基点错）。**pandoc 路径坑**：点开头目录段（如 .dsh）前的反斜杠会被 pandoc 吞掉致丢图；且 pandoc 3.9 对 file:/// URI 中的非 ASCII 路径段（如中文用户目录）百分号编码后不解码、fetch 失败同样丢图——_rewrite_image_paths 最终改为**绝对正斜杠路径（无 scheme，中文原样）**，2026-08-21 含 .dsh 段路径嵌图端到端验证成功。charts.py 新增图表常量区（TNR serif、最小字号 10、pad_inches 0.2、Okabe-Ito 色板），SVG 右侧裁切已修。
- **中文句界坑**：citation_context_check 初版用 `[^.;!?]*` 切句，中文正文（`。`结尾）的窗口被整段吞没致上下文失真；句界已扩为 `.!?;。！？；`（`_iter_sentences` 参数化，默认行为不变）。中文稿检查类函数切句必须覆盖全角标点。
- **回归集路径**：H. sinensis 97 分定稿回归项目在 `C:\Users\北岸\.dsh\papers\Hirsutella-sinensis-菌株改良综述`（注意：不在 workbench 子目录下）。QA 复核实测：该项目 figure_numbering 无命中（Table 首现序列 1,2,3,4 有序，此前报的 Table 乱序 P1 不成立）；该检查对乱序/跳号样本的捕获已由合成用例验证。原则不变：新检查提级 P0 前须用真实稿件回归。
- **成本纪律**：阶段产物 checkpoint（已达标产物跳过重生成）与节级定点返修已写入 paper-pipeline 协议，禁止整篇重写。

## 2026-08-21（二）图表混合路由与 UI 增强
- **路由判定规则与 figures.md 三列契约**：figures.md 每图一行必填三列——`绘制`（自动判定|自动绘图|生图|文字图注）、`关键视觉`、`兜底`。判定规则：有真实数据源→自动绘图；无数据的概念/框架/机制示意图且关键视觉明确→生图（第三方生图 API，未配置自动降级文字图注）；其余→文字图注。执行命令 `python data2paper.py figures <project> [--mode auto|all] [--ids 图1,图3]`，只写 data/charts 与 data/figures、不碰正文，正文回填走既有 fill 流程；生图产物附披露句 "Illustration generated with an AI image model."（期刊合规），sha1 缓存去重控制 API 成本。
- **降级链**：imagegen 失败 → 有数据源则退回近似图（自动绘图兜底）→ 无数据源则文字图注；任何一级都不得为凑图编造数据。
- **SPSS 拒绝理由**：无可靠程序化接口；GUI/OLE 自动化脆弱且商业授权脆弱；生成的脚本不可跨机复现。故 SPSS 等桌面软件一律不参与自动绘图。
- **进度可视化选 3s 轮询而非 SSE/WebSocket**：标准库 http.server 做长连接（SSE/WebSocket）需自行管理连接生命周期与心跳，成本高于收益；轮询实现简单、断开自愈、3s 粒度对本场景够用。
- **旧项目兼容**：旧项目 figures.md 无三列时，parse zip 机制天然兼容——缺省按自动判定处理，不强制迁移。
- **imagegen 复用既有 imagegen_bridge.py**（配置节 `image`），不另建适配层，避免双份桥接逻辑漂移。


## 2026-08-22（HS 项目 11 条 P1 清零 + 三条开源链路集成）
- **严格标题比较是误报之源**：`_fuzzy_equal` 原来只做"去空白全等/包含"，大小写差异、CrossRef 标题里的 `<i>/<scp>` 标签、中文括注（冬蟲夏草）、en-dash、声调符号全部误判为标题不匹配——HS 项目 10 条引用 P1 的真实根因。强化后容忍：小写化 + 去 HTML + 去非 ASCII + Jaccard/序列相似度 ≥0.80 兜底；`year_ok` 对 CrossRef 瞬时未返回年份不再判不匹配。
- **标题反查排序不保证稳定**：同一批条目预览轮命中、`--apply` 轮可能落空（CrossRef 检索排序波动）。纪律：apply 后必须全量复验兜底；落空条目带候选标题人工补。
- **ACS 补充材料 DOI 陷阱**：标题反查可能命中 `10.1021/xxx.s001`（supporting info），落库前去掉 `.s001` 后缀并用主 DOI 复核标题。
- **BibTeX 标题含逗号必须加花括号**：否则解析把标题截断、后半句污染 journal 字段（ref47 教训）。
- **CrossRef 作者元数据两类脏数据**：中文姓名拉丁化带声调符号（Wāng/Wáng）、family/given 颠倒（"Jiaojiao, Zhang"）。自动应用后抽查作者字段，必要时手工规整。
- **ENTRYTYPE 修复要在块定位前做**：`@type` 在条目块外，块内替换永远不生效；先全文替换 `@article{key` → `@book{key` 再定位。
- **引用编号外置的替换陷阱**：`(grp). → \2\1\3` 交换会保留原空格位置产出 `word .(refs)`；正确做法按 `(\s)(grp)([.!?])` → `\2\1\3` 二次修正为 `word. (refs)`，并检查 ` \.` 残留。
- **LanguageTool 对拉丁学名拼写误报严重**（658/866），语言检查只做信息性报告、不进门禁；真实语法问题靠规则白名单去噪后人工过一遍即可。
- **CRIB 投稿流程硬知识**：未经主编预批直接拒稿——先发 ≤2 页提案到 eiccritreviewbiotech@gmail.com（主编 Jayakody/Stewart），获批后投 ScholarOne（mc.manuscriptcentral.com/BBTN）；推荐审稿人 ≥8 位只写 cover letter，系统只设 opposed reviewers 栏。
- **S 表空洞引用是投稿硬伤**：正文引用 Supplementary Table S1-S8 但补充材料缺 S8（作者签名核对表）——已列入 submit/checklist.md 补建项。
- **精简纪律有效**：一次性脚本归档 `scripts/_archive/`、新能力独立模块（refs_pipeline/lang_check/ai_screen）经 CLI 注册接入，smoke_test 26/26 通过。
- **删除前必须独立验证备份**：清理 28 个 .bak 时打包动作在只读沙箱中失败、删除却照常执行，快照内容丢失（.bak 不受 git 追踪）。教训：备份/打包/删除不能放在同一条命令里，每步独立验证；凡不受版本管理追踪的文件，删除前必须确认副本真实存在。

### 补充（同日 13:00）：Web 服务进程不会热加载工作台代码
- 修改 `toolbox.py`/`server.py` 后，运行中的 `web/server.py`（pythonw 自启动，端口 8123）仍用启动时加载的旧模块，首页评分按旧逻辑实时计算——曾因此显示 85 分而非 91 分。
- 纪律：凡改动被 Web 服务 import 的模块，改完必须重启服务（原自启动命令：`pythonw.exe server.py 8123`，工作目录 `web/`）；排查评分不一致时先对比「进程启动时间」与「文件修改时间」。
- 附带发现：同一端口可能存在多个 server 进程（后启动者绑不上端口但进程仍在），杀进程要按「端口实际 OwningProcess」定位，而不是随便挑一个同名进程。

### 补充（同日）：分批生成第一期落地
- `staged_gen.py` + `wb.py generate`（init/contract/section/status/assemble）：契约先行（范围/大纲/图表契约/引文分配/术语），契约未锁定时段落生成被硬拦截（S0 人工检查点不可绕过）。
- 段级门禁三件套：mechanical_check 复用 + 引文范围 ⊆ 分配池（幻觉引用段级拦截）+ 字数预算 ±20%；失败带清单自动重试。
- 设计纪律：表格不允许模型手写排版（S7 程序化渲染，二期）；图必须按契约内嵌（防止再出"图堆文末"事故）。
- 验证方式：干跑（--dry-run 出 prompt 不调模型）+ 合成文本门禁单测，不烧 API 也能回归链路。

### 补充（同日）：分批生成第二期落地
- S7 程序化表格：`generate tables`（JSON→管道表，校验列数/空行/缺字段，单元格 | 转义、换行转分号）；`--extract` 可把存量稿件的管道表无损迁移为 JSON（HS 4 张表往返验证 6x4/15x4/9x5/6x5 全对）；`--gen` 委托 AI 只产行数据——排版永远由渲染器负责。
- S6 摘要后置：`generate abstract` 基于各段压缩摘要（标题+首句）生成，不用全文；对齐校验（显著词命中率 ≥50% + 词数上限）拦截"摘要引入正文没有的论断"。
- assemble 升级：按契约「插入段」把渲染表格追加到对应段末尾、摘要产物前置；找不到插入段时明示待人工定位。
- 段级写作约束同步收紧：表格严禁手写（一期还允许手写管道表，二期起完全程序化）。

### 补充（同日）：分批生成第三期落地
- `paper-staged-gen` 技能部署至 ~/.dsh/skills/：编排协议（S0→S8 序列 + 五条纪律），`generate delegate` 把"当前进度+下一步指令"组装后委托 DSH Agent；Agent 离线时优雅降级提示手动执行。
- Web 集成：`/api/gen/status`（段级状态+表格/摘要/契约）与 `/api/gen/action`（8 个动作统一入口）；项目详情页新增「分批生成」卡片（段级进度徽章 + 动作按钮）。
- 补丁教训：幂等判断不能用"文件中是否出现函数名"——新注入的 JS 块自身含该函数名，导致 refreshDetail 挂载步骤被误跳过；幂等判断必须锚定到"被修改位置的上下文"。
- 委托测试用小 timeout（20s）即可验证受理；真实编排建议 ≥1800s。

### 补充（同日）：Origin MCP 接入
- 本机为 Origin 2019b（非官方 originpro 要求的 2021+），故不用 originpro，直接 COM+LabTalk 封装 `figure_origin.py`。
- 实测可靠的 LabTalk：`newbook` / `wcol(n)[i]=v` 逐格写数 / `wcol(n)[L]$="轴标题"`（列 Long Name 自动作轴标题）/ `plotxy iy:=(col(1),col(2)) plot:=201/202` / `expgraph type:=png filename:=... path:=...`。
- 坑1：`layer.x.title.text=` 返回 True 但不生效；`legend hide` 会被渲染成 "hide" 文本污染图——轴标题改用列 Long Name，图例保留默认。
- 坑2：Origin 2019b 的 `Dispatch` 每次拉新实例、`GetActiveObject` 复用不可靠 → 用**模块级单例**保证进程内最多一个实例。
- MCP 服务 `origin-figure`（origin_mcp_server.py，FastMCP stdio），工具 origin_status/origin_plot_xy/origin_plot_spec，已注册到 mcp.json。

### 补充（同日）：8123 双绑定导致工作台"选不了项目"
- 症状：DSH 内工作台项目列表显示但点击无反应；纯净浏览器正常。
- 根因：两个 server.py 进程同时绑定 8123——Windows 上 HTTPServer 的 `allow_reuse_address=1`（SO_REUSEADDR）
  允许第二个进程重复绑定同一端口不报错，新连接被随机分发到两个进程（请求劫持），页面交互异常。
  抢占者是自启动孤儿进程（pythonw，父进程已退出），DSH CLI 拉起的正式服务反成"第二绑定者"。
- 修复：清理孤儿进程保留 DSH 服务；`server.py` 启动前加 `_port_serving()` 探测，已有服务则友好退出。
- 教训：**诊断"页面部分功能失灵"先查端口监听者数量**（`Get-NetTCPConnection -LocalPort <port> -State Listen`
  应只有一个）；Windows 下 Python HTTP 服务重复启动不会报端口占用，必须自检。

### 补充（同日）：CRIB 育种综述全流程复盘与优化
**本次真实出错的环节与防护（重要）：**
1. **引文号坍缩**：从 NLM 清单提取 DOI 用 `10\.[^\s.]+` 会在点号处截断（如 10.1371/journal），
   多条文献共享截断 DOI → 实体映射合并 → 引文从 99 坍缩到 69。**防护：DOI 提取必须锚定句点结尾
   （`10\.\S+?\.\s*$`），映射层一律用完整 DOI 作稳定键。**
2. **重建链丢修改**：从分节草稿重建 main.md 时，之前轮次对正文的补丁全部丢失（锚点失效）。
   **防护：正文级补丁写成幂等脚本（带存在性标记检查）；或补丁即时回写分节草稿。**
3. **瞬态网络失败被当真问题**：CrossRef 超时产生假 P1。**防护：带退避重试 3–4 次再判定失败。**
4. **多轮重编号风险叠加**：重编号应只在定稿时做一次，且基于实体（DOI）追踪，而非号→号链式映射。
5. **补丁脚本语法损坏**：写文件工具偶发把字符串内 `\n` 展开成真实换行 → 语法错误。
   **防护：执行前 `ast.parse` 校验；拼接用 `chr(10)`。**
**绘图优化（用户反馈驱动）：**
- Figure 配色统一走 `figure_styles.py`（ggsci NPG 等开源科研色板），禁用 matplotlib 默认色。
- 示意图/流程图改走 **PPT 绘图路由**（figure_pptx.py：python-pptx 绘制 → PowerPoint COM 导出），
  源 PPTX 存档，导师/用户可直接二次编辑——示意图质量显著高于 matplotlib 手绘。

### 补充（2026-08-23）：技能注入与绘图路由自主决策改造
- 旧注入形同虚设：只注入字母序前 40 个技能名（全是 aaai/acl/acs），nature-*/scientific-writing 全部缺席，内容不注入。
- 改造一：阶段→技能白名单 + 名称+描述注入（解析 SKILL.md frontmatter，失败回退仅名称）。断言：draft/review 关键技能 8/8 命中。
- 改造二：figure_router.py 确定性三路分发（不依赖 AI 判断）；示意图必须存档源 PPTX；Origin 不可达时明确报错建议回退，不静默。
- 改造三：paper-figure-routing 技能（~/.dsh/skills/）让 DSH Agent 可按 description 自主发现路由决策树。
- 改造四：gen_delegate 委托指令附阶段建议技能清单（复用阶段映射，失败回退静态清单）。


## 2026-08-23（导师审稿驱动的修稿 + 工作台加固与精简）
- **"单独过/全量挂"未必是状态污染**：冒烟 [8] 全量稳定失败,前一会话归因为 [10b] 污染 [8]——实证为三重巧合：dashboard_data() 每请求全量跑 quality_check（随项目数线性, 秒级）× 测试用 1s 超时高频轮询制造被放弃请求的堆积雪崩（越轮询越慢, 永远无法在 1s 内完成）× 固定端口 8199 被中断会话的孤儿服务占用（防双实例保护让新进程静默退出）。修复：dashboard 30s TTL 缓存 + 防狗 pile 锁（缓存命中 7ms）；测试改空闲端口 + 单次长超时探测。**诊断"页面/接口偶发慢"先看无缓存全量计算 + 短超时轮询的组合**。
- **池同步陷阱（再犯预警兑现）**：正文编号按首现顺序重排后 framework/references.md 池若不同步重生成, citation 一致性检查立刻误报。纪律：**重排编号 = 必须重生成池**（从稿内 References 节提取, NLM→BibTeX）。
- **中文/专利文献解析三坑**：(1) "(Chinese)" 标注排在 DOI 之后, 不先剥离会破坏 DOI 尾部锚定;(2) "China patent application XXX" 比 "China patent XXX" 多一个词, 专利正则要兼容;(3) 书籍可以有 DOI, @book 判定不能要求"无 DOI"。
- **时效门禁分母原则**：近5年占比按同行评议条目（article/journal/inproceedings）计算——专利/书籍是审稿要求纳入的历史证据, 不承担文献时效性预期, 计入分母会把"补证据"误判为"文献陈旧"。
- **审稿意见 → 工作台检查的正向转化**：新增 species_italics_consistency（同一学名斜体/正体并存, 只报并存避免把普通短语误判为学名）、empty_citation、citation_first_appearance_order（P2 观察）、manuscript_ref_list_sync（稿内自洽, 与池层互补）。回归：HS 82 分 0 P1, A. niger 91 分无回归。
- **Crossref 批量补全要过三道闸**：.s001 补充材料 DOI 陷阱（再次命中×2）; 作者名脏数据（全大写姓氏/声调符号/family-given 颠倒）; 缩写格式统一（'X. Y.'→'XY', 与稿件既有 NLM 风格一致）。自动应用后必须逐条抽查。
- **精简纪律执行**：21 个已完成使命的一次性脚本归档 scripts/_archive/（保留 9 个 AGENTS.md 引用的参数化脚本）; 删除可再生测试产物（data/charts+tables 20 个）、零引用的 web/autotest.html 与孤儿模板 cn-refs.md/figures-review.md; origin_mcp_server.py 因 DSH 正在运行（MCP 已注册）保留。删除前全部经 grep 引用核查, git 即备份。


## 2026-08-23（二）跨生态 MCP 化：工作台成为所有 agent 的公共设施
- **需求本质**：用户要求任何 agent 写作时都能自主调用全部技能与工具, 且不许"阳奉阴违"（自己手写一遍骗过质量门禁）。两个子问题：可发现性（agent 怎么知道有什么技能/工具）与可验证性（怎么证明真用了）。
- **方案：统一 MCP 服务**（workbench_mcp.py, FastMCP stdio, 13 个工具）。MCP 是协议级强制——agent 要结果就必须真发起 tool call, server 端执行并留痕, 这是"防阳奉阴违"的机制基础; 且 Claude Code/Cursor/Codex/Qoder/TRAE/DSH 全支持。register_mcp.py 一键注册（Qoder/Cursor/Codex 自动写配置, 与 origin-figure 并存不冲突）。
- **技能自主选择链**：search_skills（中文任务词→英文关键词扩展, 索引 ~/.dsh/skills 全部 534 个技能的 frontmatter, 按 mtime 失效缓存）→ read_skill（读全文自动记台账）→ record_skill_use（登记）。实测「润色」精准命中 polish-prose/nature-polishing/scientific-prose-style。
- **过程审计三规则**（process_audit, 产物 mtime vs 台账）：修改晚于最近 quality_check → P1 unverified_edit; 晚于一切后处理工具 → P0 bypassed_toolchain; 近 7 天活跃修改但零技能登记 → P2 no_skill_engagement。实测：模拟绕过被正确判 suspect+P0。口径原则：不禁止 agent 写字（LLM 生成本来就是它的工作）, 只强制关键处理链（门禁复检/机械修复/图表/导出/技能登记）走工具留痕。
- **FastMCP 坑**：call_tool 返回形态不稳定（list[TextContent] 或 (content, structured) 元组）, 消费端要两种都兼容; @mcp.tool() 装饰后无 .fn 属性, 测试走 mcp.call_tool 异步路径; stdio 模式下 stdout 属于协议, 模块级 stderr 包装后测试脚本不可再包（asyncio 关闭时 I/O closed file 崩溃）。
- **冒烟 28/28**：新增 [11] MCP 端到端断言（工具注册数 + 中文技能搜索命中）。台账/索引缓存进 .gitignore（本地运行时数据）。


## 2026-08-23（三）MCP 全量工具暴露（27 工具, 覆盖检索/文献池/写作/绘图/收口）
- **工具面全盘点**：toolbox 25 个 CLI 子命令 + refs_pipeline 3 个 + AnySearch 2 个。分层暴露原则：检索/文献/写作规范/去AI味/导入单列工具; data-gate/refs-ledger/contribution-check 等已被 quality_check 聚合调用, 不单独暴露; chart 被 figure_render 三路路由取代。
- **AnySearch 是 MCP-over-HTTP**（api.anysearch.com/mcp, 需 app_config.json key）, 非本机 MCP server。web_search/web_extract 封装它的 search/extract 函数。
- **坑1: 字符串字面量转义**——补丁脚本用三重引号包 Python 源码时, 源码里的 `\n` 会被真实换行切断字符串。修复: 写文件后必 ast.parse 校验, 发现问题按 repr 定位再补丁。
- **坑2: 函数名核对**——ai_client 聊天工具里的 data_stats 在 toolbox 里实际叫 stats_csv。MCP 封装必须逐函数核对真实签名, 不能按聊天工具 schema 猜。
- **冒烟 31/31**：[11] 断言扩展到 27 工具注册 + literature_search 真实返回文献 + data_stats 统计正确。新增工具全部真调验证过（非空壳）。


## 2026-08-23（四）分段生成加固 + token 优化（四方案实施）
- **方案 A 收死 --accept**：--accept 必须带 --reason，理由写入 gen_state(sections[].bypassed/reason)。CLI 层拒绝 + 状态层留痕，堵住分段模式唯一旁门。
- **方案 B 门禁五件套**：+引用密度(单段>8 引用组=reference dumping, P2, 来源导师审稿 M1) +段落首句主题句(两段以上首句不含标题关键词→P2, 阈值故意设 2 段避免单段误报)。
- **方案 C delegate 技能校验**：gen_delegate 解析 DSH 会话 tool_calls, 检查是否含 read_skill/含 SKILL.md 的 shell 调用与 wb.py/generate 引擎调用, 无则返回 warnings。
- **方案 D 分级重试 L0/L1/L2**：机械类→toolbox.mechanical_fix 本地修复(0 token); 局部类→_l1_patch 只发违规句上下文定点修补(~1/10 token, 上限 2 次); 结构性→整段重写但 prompt 用 re.sub 去旧修正指令(修复"越重试越贵"的累积膨胀)。**关键: 所有修补后全量重跑 gate_section(本地 0 token), 质量不降级。**
- **预算下探设计**：给模型的 budget 应为契约×0.9(模型天然写超), 门禁上限按 ×1.1 判。这是 token 优化的源头(少触发字数类重试)。
- **补丁脚本三重引号转义坑(再犯)**: 用三重引号写含正则的 Python 源码时, `\s`/`\n` 会变真实字符——写文件后必须 ast.parse + 功能级实测(不能只靠语法通过, 正则逻辑错误 ast 查不出)。本次主题句正则就是被 \n 展开, 靠功能测试暴露。
- **测试用例设计**: 阈值型检查(如 misses>=2)必须用恰好跨阈值的用例, 单段文本测不出来会被误判"没生效"。
- 冒烟 36/36: [12] 段级门禁五件套 + --accept 收死断言。


## 2026-08-23（五）停机反思 + MCP 工具面精简（27→17）
- **复盘结论**：工作台机制（MCP/台账/审计/门禁）是"格式质量"方向，早已饱和；论文质量提升靠"内容工作"（检索核验/证据补入）。连续加机制是"用周边忙碌掩盖核心停滞"的工程陷阱。用户点破后停机，做减法。
- **精简依据**：台账数据证明全部调用均为测试留痕、无真实 agent 使用——工具的价值只能靠"用户点名需求 + 价值推断"判断，不能靠"暴露了就算能力"。
- **27→17**：删 10 个（used_refs/lang_check/list_projects/project_status/cn2bib/fix_references/audit_statistics/data_stats/ai_screen/humanize），保留用户点名的三类（检索含 anysearch、写作技能链、origin/ppt 绘图）+ 门禁/导出/诚信/导入/审计。删工具不删能力——被删的仍可 CLI 调用。
- **区间删除函数块的 off-by-one 坑**：按行区间删"@mcp.tool()+def"块时，相邻函数的 @mcp.tool() 装饰行会被上一个删除区间的终点判定误吃（originality 丢了装饰行没被注册，冒烟 missing={'originality'} 暴露）。**修法：删除后必须 list_tools() 实列工具数核对，不能只看语法。**
- 冒烟 35/35。纪律沉淀：精简也要带验证，删除类改动比新增更需实测。


## 2026-08-23（六）八步流程固化 + 断点①②补齐（内容质量导向）
- **用户流程确认**：八步编排（①方向→②期刊→③检索→④框架→⑤文献↔章节→⑥skill 分段写作→⑦逻辑合理→⑧拼装审核）。六步已具备，断点两处：⑥ skill 方法论未内联、⑦ 逻辑校验薄弱。
- **断点① skill 方法论内联**：不依赖 agent 自觉 read_skill，而是 build_section_prompt 按章节类型（Results/Discussion/Methods/Intro/通用）自动内联方法论条款——Results→证据分级+因果须对照；Discussion→四段式+预判审稿人；Methods→可复现；Intro→漏斗+禁空挂。**这是"内容质量"方向的正确解法：方法论强制进生成上下文，而非依赖自觉。**
- **断点② assemble 逻辑校验**：_assemble_logic_check 在拼装后自动跑——跨章节矛盾(P0)/段间衔接(P2)/过度宣称(P1)。关键教训：toolbox E39 的 affirm 词库只认复数("have been applied")，单数("has been applied")漏检——自实现时补全单复数形式 + toolbox 兜底。
- **流程固化 flow.md**：八步协议每步标注 输入→动作→工具→门禁→输出→推进条件；SKILL.md 注入协议引用。**"流程要清楚"的落地 = 把流程写成可检查的文档协议，而不是靠各人理解。**
- **启发式阈值设计**：段间衔接 weak>=3 需要 ≥4 段才触发——阈值型检查测试必须用跨阈值用例（上轮教训复用）。启发式校验只做提示不硬拦截（避免误伤），P0 跨章节矛盾才强制修复。
- 冒烟 40/40：[13] 方法论内联 + 逻辑校验 + flow.md 断言。


## 2026-08-23（七）任务派发层（方案 B：执行者可插拔）
- **用户想法**：dsh 新更新能把 cc/codex 当子代理——工作台是否也能"收到写论文指令→派发子代理"。判断：方向对，是"MCP 跨生态"的镜像闭环（上行=所有 agent 调工作台，下行=工作台派任务给所有 agent）。
- **关键原则**：谁执行不重要，重要的是子代理必须经工作台 MCP 拿结果（检索/门禁/绘图/导出）——否则回到"agent 凭能力自己写骗过门禁"。任务书强制约束 + 台账留痕 + process_audit 兜底。
- **本机现状**：claude/codex CLI 均未装（PATH 无）。落地：runner.py 执行者抽象层（dsh 立即可用 + claude/codex 后端代码就绪待装），dispatch_task MCP 工具 + 八步任务书生成器（flow.md 协议）。
- **dsh_bridge 返回契约**：delegate_task 返回 {text, tool_calls, sessionId} 无 ok 键——派发层需归一化 ok=bool(text)。
- 冒烟 44/44：[14] 派发层断言；实测 dsh 派发通（真实问答返回）。

## 2026-09-06（一）写作宪法升级：规范供给 + 内容审查强制（方向裁决：初稿质量是唯一核心）
- **定位澄清（用户裁决）**：工作台唯一核心目的 = 产出质量够硬的初稿；主力是 LLM/agent，工作台只负责规范送达/防编造/八股合规三件事。机制建设（MCP/台账等）全面降级。
- **规范供给实锤缺口**：分段写作路径（staged_gen/subagent_writer/parallel_gen）注入的全部"规范"只有 _METHODOLOGY 字典（每节型约 5 条几十词）；quality_rules.md 与 chosen.md 只注入旧单体路径 ai_client.generate_artifact。→ 新增 constitution/ 目录（core/language/citation + 纸型目录 review/section-* + selfcheck），load_constitution 按纸型+节型装配全文注入 build_section_prompt/gen_abstract；宪法缺失回退旧路径（smoke [16] 断言 11 项）。
- **交付自检门禁**：写手输出末尾必须附 <!--SELFCHECK--> 自检块（全勾），缺块/未勾按 P1 拦截；存盘前剥离，gen_state 记录 selfcheck 字段。自检把"读过规范"变成可验证行为。
- **L2 潜伏 bug 修复**：gen_section 的 L2 分支只重建 prompt 从不清空 text——"整段重写"从未真正发生，失败段落反复过门禁直至耗尽次数。加 text="" 修复。
- **内容审查三步强制**：stage submit 新增门禁——review/claims.md、review/mock-reviews.md、review/prose.md 必须存在且非模板（≥300 字符、无 ⬜ 未执行标记），此前"未执行也宣可投"（中国被毛孢 8-29 实证）。
- **[DATA:] 分相检查补位**：quality_check 此前完全不查 [DATA:（GOAL 可投稿判定五项之一悬空）。新增 1.5 节：图表规划含[待数据]/[计划]→P2 骨架提示；无待数据项→P1 要求 fill 回填清零。
- **~/.dsh/skills 已被用户删除**（534 技能整合为 ~/.zcode/skills 8 个核心 + awesome-journal-skills 期刊库）：workbench_mcp 改多根索引（zcode/skills 为主 + dsh/skills 自动跳过 + 引擎 skills/），索引重建 11 技能，中文检索恢复。教训：技能/缓存路径必须与 cwd 无关（smoke 子进程曾因相对路径落空误报空结果）。
- **契约模板**：头部新增「类型:」字段 → parse_contract.paper_type → 宪法按纸型装配。
- **家务**：8-24~26 未提交存量已 commit（ab3e2a9）；中国被毛孢项目迁出引擎目录至 papers 根；/goal、/workbench、dsh-paper-workbench SKILL.md 三处失效路径修复（GOAL.md 实际在 docs/internal/）。
