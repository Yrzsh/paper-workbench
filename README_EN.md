[中文](README.md) | **English**

# Paper Workbench

[![CI](https://github.com/Yrzsh/paper-workbench/actions/workflows/ci.yml/badge.svg)](https://github.com/Yrzsh/paper-workbench/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Release](https://img.shields.io/badge/release-v2.1.0-blue)](https://github.com/Yrzsh/paper-workbench/releases/tag/v2.1.0)

**AI does the legwork; deterministic gates enforce integrity; judgment stays with humans.**

Paper Workbench is a local-first, zero-dependency core (pure Python 3.10+ standard library) academic writing and peer-review pipeline engine. A six-stage state machine drives workflows end to end — **literature survey → journal selection → framework → drafting → 8-step review → submission** — with deterministic anti-fabrication gates: every completed checkpoint carries a machine- or human-backed evidence credential.

---

## Why It Exists

The primary failure mode of LLM-assisted scientific writing is **false completion**: checking off boxes without running verifiers, fabricating citations, or silently changing statistical parameters until results look significant.

Paper Workbench separates responsibilities into two distinct layers:

- **Deterministic & machine-verifiable** (citation metadata existence, field matching, data back-links, statistical config drift, artifact hashes, ledger audits) → enforced in Python code as hard gates.
- **Human & scientific judgment** (novelty, claim scope, methodological appropriateness) → handed transparently to the human researcher with structured evidence tickets.

---

## Core Mechanisms (v2.1.0)

| Mechanism | What It Enforces |
|---|---|
| **Three-Tier Evidence Credentials** | Every checkpoint stores typed proof: **Machine** (checker exit + artifact hash) > **Human** (author sign-off) > **Snapshot** (file hash). `wb.py doctor` reports exact credential breakdown rather than treating every checkbox as equal. |
| **Machine Checker Bindings** | `checklists/checkers.json` binds critical stage checkpoints to deterministic validators; `--force` overrides require an explicit `--reason` and record failures transparently. |
| **Five-Tier Citation Verification** | Cascading lookup across Crossref → OpenAlex → arXiv classifies BibTeX entries as `Exact`, `Minor`, `Major`, `Hallucinated`, or `Pending` (network errors are queued instead of silently passing). |
| **Statistical Configuration Freezing** | Hashes the frozen configuration section in `statistics-plan.md` before execution and blocks unversioned post-hoc parameter edits (`toolbox.py stats-freeze` / `stats-check`). |
| **Citation-Claim Support Tickets** | `support_check.py` extracts citation-bearing claims from abstracts/conclusions alongside source abstracts so an author or independent reviewer model must adjudicate every claim; `unsupported` claims block submission. |
| **8-Step Review Pipeline** | Runs claim auditing, citation verification, statistics audit, 3-perspective mock peer review, structural audit, prose polishing, formatting preflight, and originality checks (`P0`/`P1`/`P2`). Unresolved `P0`/`P1` defects block `submit`. |
| **Anti-Defensive Writing Skill (`v2.1.0`)** | Built-in `skills/anti-defensive-writing/SKILL.md` (integrated into `quality_rules.md` & `skill_routing.md`) strips D1–D9 defensive postures (preventive reviewer rebuttals, stacked weak hedges, apologetic caveats) under one strict invariant: *remove posture, never facts or quantitative bounds*. |
| **Anti-Bypass Tool Ledger** | MCP tool invocations are logged to `data/tool_ledger.jsonl`, allowing `process_audit` to detect direct file edits that bypass verification tools. |

> Real-world validation noted in [v2.0.0 Release](https://github.com/Yrzsh/paper-workbench/releases/tag/v2.0.0): re-verifying an 87-reference project caught 5 year/journal-level discrepancies that had previously slipped past manual inspection.

---

## Quick Start with OpenAI Codex & MCP Agents

Paper Workbench ships a stdio **Model Context Protocol (MCP)** server (`workbench_mcp.py`) plus a one-step registration script (`register_mcp.py`) that configures OpenAI Codex (`~/.codex/config.toml`), Cursor (`~/.cursor/mcp.json`), Qoder (`~/.qoder-cn/mcp.json`), and outputs snippets for Claude Code / TRAE. It also includes built-in skill-channel routing (`skill_channel.py`) for `codex`.

```bash
git clone https://github.com/Yrzsh/paper-workbench.git
cd paper-workbench

# Optional: install full dependencies (plotting, docx/pdf export, MCP SDK)
pip install -r requirements.txt

# Register Paper Workbench as an MCP server (writes ~/.codex/config.toml if ~/.codex exists)
python register_mcp.py

# Initialize your first project
python wb.py init "My Research Manuscript"
python wb.py next
```

You can also paste this prompt directly to **Codex**, Claude Code, or Cursor inside the cloned directory:

```text
Set up and run Paper Workbench (local Python 3.10+ academic writing pipeline):
1. Verify Python >= 3.10 and run `python smoke_test.py` (expected: PASS: 136  FAIL: 0).
2. Run `python register_mcp.py` to register the workbench MCP tools.
3. Initialize a project with `python wb.py init "My Paper Title"` and follow `python wb.py next`
   across stages: research -> journal -> framework -> draft -> review -> submit.
4. Always pause for human confirmation at contribution sign-off, data source confirmation,
   and review adjudication. Never pass `--force` to bypass gates.
```

---

## Three Ways to Use (Mix & Match)

| Mode | Best For | Entry Point |
|---|---|---|
| **MCP / AI Agent** | Codex, Cursor, Claude Code, Qoder | `python register_mcp.py` → `workbench_mcp.py` (all tool calls recorded to ledger) |
| **Local Web UI** | Visual project management & charts | `python web/server.py` (opens `http://127.0.0.1:8123`; on Windows also `web/start-workbench.bat` or `desktop.py`) |
| **CLI** | Scriptable & terminal workflows | `python wb.py --help`, `python toolbox.py --help`, `python support_check.py --help` |

All three modes share the exact same state machine (`STATE.md` / `state.json`), deterministic gates, and local project directory layout (`research/`, `journal/`, `framework/`, `data/`, `manuscript/`, `review/`, `submit/`). **All project data stays local.**

---

## Pipeline & Architecture

```text
research ──▶ journal ──▶ framework ──▶ draft ──▶ review ──▶ submit
   │ Every stage transition requires: required artifacts + checked items +
   │ valid evidence credentials + stage-specific deterministic checkers.
   │ - framework: confirmed contributions required before prose drafting
   │ - draft:     data provenance ledger (SOURCES.md) & staged generation contracts
   │ - review:    8-step review + frozen stats check + claim-support tickets
   │ - submit:    zero P0/P1 issues + verified citations + complete submission kit
```

Key repository modules:
- `wb.py`: State machine CLI (`init`, `status`, `next`, `stage`, `check`, `doctor`, `rebuttal`, `litmap`, `generate`)
- `toolbox.py`: Deterministic checkers (`quality-check`, `contribution-check`, `stats-freeze`, `stats-check`, `verify-bib`, `used-refs`, `originality`, `lang-check`, `export`, `chart`, `import-docx`, `import-pdf`)
- `workbench_mcp.py`: Stdio MCP server exposing 27 tools (`search_skills`, `read_skill`, `quality_check`, `mechanical_fix`, `literature_search`, `build_references`, `fetch_doi`, `figure_render`, `export_docx`, `process_audit`, etc.)
- `staged_gen.py` / `parallel_gen.py` / `skill_channel.py`: Contract-first sectioned drafting, dependency-wave scheduling, and stage-aware skill routing
- `data2paper.py`: Automated statistical summaries (including ANOVA tables), CSV charts, and `figures.md` placeholder insertion
- `skills/`: Bundled writing & anti-defensive posture skills (`scientific-writing`, `write-scientific-manuscript`, `paper-staged-gen`, `anti-defensive-writing`)
- `constitution/` & `quality_rules.md`: Prompt-injected writing rules and verifier honesty directives

---

## Testing & CI

The offline test suite runs locally on macOS, Linux, and Windows via [GitHub Actions](https://github.com/Yrzsh/paper-workbench/actions/workflows/ci.yml):

```bash
# Core stdlib compilation & state-machine verification (zero third-party dependencies)
python -m py_compile wb.py toolbox.py data2paper.py desktop.py web/server.py web/ai_client.py web/charts.py skill_channel.py subagent_writer.py parallel_gen.py

# Full offline smoke suite (136 checks across CLI, gates, MCP server, and Web UI)
python smoke_test.py
```

---

## Honest Limitations

- Machines verify **whether evidence and traceability exist**, not **scientific novelty** — scientific significance remains the responsibility of authors and peer reviewers.
- Semantic claim-support verification currently produces structured evidence tickets for human or cross-model adjudication rather than claiming fully autonomous truth judgment.
- Optional integrations (`pywebview` desktop window, PowerPoint COM schematic export, Origin COM bridge on Windows) degrade gracefully when unavailable.

---

## Community, Security & License

- [Changelog](CHANGELOG.md)
- [Contributing Guide](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Security Policy](SECURITY.md)
- License: [MIT](LICENSE)
