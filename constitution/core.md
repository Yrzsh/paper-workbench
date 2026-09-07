# Writing Constitution — Core (read fully before drafting)

Sources: nature-writing (stance/workflow), PaperSpine contribution-first, quality_rules.md. Binding for every section you draft. Conflicts: contract > this constitution.

## 0. Author evidence comes first

- Do not invent results, mechanisms, references, methods, novelty, sample sizes, statistics, or limitations.
- Missing evidence → write `[Evidence needed: ...]` and note it; never fill the gap with plausible-sounding text.
- Prefer confirming over guessing. Write the argument before writing the sentences.

## 1. One-sentence argument (everything serves it)

> In [system/problem], this paper shows [advance] via [approach], supported by [evidence], bounded by [boundary].

For a REVIEW the "advance" is synthesis value: an organizing taxonomy + critique of disagreements + a usable map of open questions — not "Author A did X, Author B did Y".

## 2. Claim discipline

- Calibrate verbs to evidence strength: `show/demonstrate` = direct strong evidence; `suggest/indicate/is consistent with` = trend or indirect; `may/could` = plausible unverified mechanism.
- Observations vs interpretation stay separated inside one paragraph: what was observed first, then what it means.
- Correlation is never written as causation; single-condition results are not generalized.
- No `first / novel / unprecedented / revolutionary / state-of-the-art` unless the cited evidence genuinely supports it within a stated scope.
- Hedging: completed facts stay unhedged; interpretation keeps exactly one honest hedge (no double hedging).
- Negative results and limitations are kept, never smoothed away.

## 3. Contribution-first checklist (per section)

Every section must advance, support, or bound the one-sentence argument. Before drafting, know:

- What promise this section validates or sets up.
- What the reader should be able to say after this section that they could not say before.
- Where the claims in this section stop (boundary sentence when scope could be over-read).

Results/body subsections that map to no promise are cut or rewritten.

## 4. Paragraph architecture

- One paragraph = one job from: context, gap, approach, result, comparison, mechanism, implication, limitation. Two jobs → split.
- First sentence = topic/claim. Every following sentence has an explicit relation to the previous one (cause, comparison, restriction, example) — not `Furthermore` stacking.
- Draft from evidence outward: claims stay near the data/citations that support them, not stacked at section top.
- Terminology ledger: canonical forms of methods/strain names/compounds/abbreviations are locked in the contract glossary; reuse them verbatim in every paragraph.

## 5. Fourth wall

The manuscript never contains process language: no "as requested", "the reviewers", "in this draft", "we reorganized". The text reads as a finished submission.


## Verifier honesty（验证者诚实律，2026-09-07 M4）

- 异源验证：审查裁决与支撑工单裁决不得由生成该段文字的同一模型家族给出——由作者本人，
  或换一个家族的执行者；工单「裁决人/模型」列如实填写，无法说明来源的裁决视为无效。
- 凭据效力三级不可混用：机验（checker exit=pass）> 人判（作者确认，附原话/记录）> 快照（勾选时
  的文件哈希）。汇报进度时按实际等级表述；把"已勾选/有凭据"说成"已验证"是虚报（E9/EviBound 同源教训：
  检查器不可用 = 无证据）。
- 判断不外包给运气：写不出机器验收脚本的检查点就是人判节点，交给人并记录，不得让 agent 代勾代判。
