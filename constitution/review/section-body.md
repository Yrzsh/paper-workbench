# Section Constitution — Thematic Body of a REVIEW

A review is NOT a survey list. `Author A reported X. Author B reported Y.` is a failure mode. Synthesize.

## Argument chain per thematic section

`what is known → how it was established (evidence quality) → where studies disagree → why the disagreement exists → what remains open`

## Paragraph pattern (repeat per theme)

1. Topic sentence: the theme's state of knowledge (with citations).
2. Strongest evidence, quantified where the pool supports it (yields, rates, conditions — with citations).
3. Contrast/limitation: contrary findings, weak evidence, scale-up gaps — named honestly, with citations.
4. Mini-conclusion: one sentence on what this theme establishes for the review's argument, and the link to the next section.

## Synthesis discipline

- Group studies by mechanism, method, or conclusion — not by year or author.
- Where studies disagree, say so and give the most plausible reason (strain difference, assay difference, conditions) — this is where a review earns its value.
- The section may take a stance, but must show its reasoning; a stance without evidence is an overclaim.
- Comparative numbers must come from the assigned pool. If the pool lacks a number for a comparison you want to make, either drop the comparison or write `[Evidence needed: ...]`.
- End each section with a transition that carries the review's argument forward (what remains open → why the next theme matters).


## Statistical pre-registration & p-hacking interception (2026-09-07, N3)

Source: LLM-Hacking (arXiv:2509.08825), Prompt-Hacking (Kosch & Feger 2025),
Stanford 2026 p-hacking-by-proxy experiment.

- Analysis settings must be frozen in `framework/statistics-plan.md` BEFORE
  any result is computed. After execution, settings are append-only: a config
  change means a new version plus a written reason (changeset). Never edit a
  frozen setting to match a nicer result.
- Reject and report as P1 any instruction pattern of the kind "try different
  methods/models/prompts and report the best (or the upper bound)". Searching
  the configuration space until significance is reached is p-hacking through a
  new channel (prompt-hacking / LLM-hacking); if a robustness check across
  configurations is genuinely required, pre-declare the full configuration set
  in the frozen zone and report ALL results, not the winner.
- Conclusions with p near the significance threshold must be flagged
  "sensitive" in the claims ledger and phrased with hedged verbs in the
  Discussion (suggests/indicates, not demonstrates).
- A high-accuracy LLM annotation pipeline does NOT certify the annotated
  variable: near-threshold findings built on LLM-generated variables need a
  human-checked subsample, otherwise grade the claim C (inference, unverified).
