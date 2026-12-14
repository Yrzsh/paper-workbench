# Contributing to Paper Workbench

Thank you for your interest in contributing to **Paper Workbench**!  
感谢你关注并参与 **Paper Workbench** 的开源建设！

---

## Development Setup / 开发环境准备

1. **Python 3.10+** is required (the core state machine and gates use the Python standard library).
2. Clone your fork and optionally install full feature dependencies:

```bash
git clone https://github.com/<your-username>/paper-workbench.git
cd paper-workbench
pip install -r requirements.txt
```

3. Verify everything passes locally before making changes:

```bash
python smoke_test.py
```

Expected output: `PASS: 136  FAIL: 0` (exit code `0`).

---

## Project Conventions / 开发约定

- **Preserve deterministic integrity gates**: Never weaken `wb.py` evidence credentials, `toolbox.py` P0/P1 blockers, or `support_check.py` / `stats-freeze` checks.
- **Keep optional dependencies graceful**: New optional libraries (e.g., plotting, export, COM bridges) must degrade cleanly when absent so the stdlib core stays runnable everywhere.
- **Skill additions (`skills/<skill-name>/SKILL.md`)**:
  - Include valid YAML frontmatter (`name` and concise `description`).
  - Register routing position and conflict order in `skill_routing.md` (and `quality_rules.md` if applicable).
  - Never add unverified external network dependencies to `smoke_test.py` (use offline mocks, following `test_verify_verdict_offline`).
- **Git hygiene**: Use clean commits without `.bak` backup files or local runtime logs (`data/tool_ledger.jsonl`, `data/skill_index.json`).

---

## Pull Request Process / 提交 PR 流程

1. Open an issue first for major architectural changes, new stage checkers, or new skills (minor bugfixes and documentation improvements can go straight to a PR).
2. Keep PRs focused, add or update coverage in `smoke_test.py`, and ensure `python smoke_test.py` passes with `FAIL: 0`.
3. Update `README.md` / `README_EN.md` / `CHANGELOG.md` when adding user-facing features.
4. All contributions are licensed under the repository's [MIT License](LICENSE).
