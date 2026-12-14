# Changelog

All notable changes to **Paper Workbench** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.1.0] - 2026-12-14

### Added
- **Anti-Defensive Writing Skill (`skills/anti-defensive-writing/SKILL.md`)**: Auxiliary post-drafting and polishing skill covering D1–D9 defensive writing patterns under the invariant *"remove posture, never facts"* (addresses [#1](https://github.com/Yrzsh/paper-workbench/issues/1)).
- **English Documentation (`README_EN.md`)**: Complete English documentation with OpenAI Codex / MCP quickstart, architecture overview, and `中文 | English` navigation across both READMEs.
- **Automated CI (`.github/workflows/ci.yml`)**: Cross-platform (`ubuntu-latest`, `windows-latest`) GitHub Actions matrix for Python 3.10, 3.11, and 3.12 covering both stdlib-only core checks and the full offline smoke suite.
- **Open-Source Community & Security Standards**: Added `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CHANGELOG.md`, GitHub Issue templates (`.github/ISSUE_TEMPLATE/`), and PR template (`.github/pull_request_template.md`).

### Changed
- **`quality_rules.md` & `skill_routing.md`**: Integrated the `anti-defensive-writing` auxiliary rule and `draft`/`review` stage routing entries.
- **`workbench_mcp.py`**: Added `"防御"` query expansion keywords and multiline YAML frontmatter `description:` parsing in `_build_skill_index()`.
- **`smoke_test.py`**: Made `test_mcp_server()` clean-clone safe and genuinely offline (checks bundled `anti-defensive-writing` discovery and mocks `toolbox.search_literature` offline, bringing total checks to 136).
- **`requirements.txt`**: Documented `pymupdf>=1.23` for `import-pdf` / smoke tests and pinned `mcp>=1.0,<2` for FastMCP v1 compatibility.
- **`README.md`**: Replaced the static test badge with the live GitHub Actions CI status badge and linked release/community documentation.

## [2.0.0] - 2026-09-07

### Added
- **Three-Tier Evidence Credentials (`wb.py`)**: Typed checkpoint proof (`machine` > `human` > `snapshot`) with `doctor` breakdown and `--force --reason` audit logging.
- **Machine Checker Bindings (`checklists/checkers.json`)**: Bound stage gates to deterministic checkers with fail-closed exception handling.
- **Five-Tier Citation Verification (`toolbox.py`, `refs_pipeline.py`)**: Crossref → OpenAlex → arXiv cascading lookup (`Exact`, `Minor`, `Major`, `Hallucinated`, `Pending`).
- **Statistical Configuration Freezing (`stats-freeze` / `stats-check`)**: Hash-locked `statistics-plan.md` configuration section to prevent post-hoc drift.
- **Citation-Claim Support Tickets (`support_check.py`)**: Evidence adjudication tickets for abstract/conclusion claims.
- **Cross-Ecosystem MCP Server (`workbench_mcp.py`, `register_mcp.py`)**: Stdio MCP server with ledger auditing and one-step registration for Codex, Cursor, and Qoder.
