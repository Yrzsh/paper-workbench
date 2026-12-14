# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| `2.1.x` | Yes |
| `2.0.x` | Yes |
| `< 2.0` | No |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities through public GitHub Issues.

Instead, report vulnerabilities privately through GitHub Security Advisories:
https://github.com/Yrzsh/paper-workbench/security/advisories/new

We aim to acknowledge new reports within **72 hours** and work with reporters on diagnosis, fixes, and coordinated disclosure.

## Security Model & Boundaries

Paper Workbench is designed as a **local-first** academic writing and verification engine:

- **Local data storage**: Manuscript drafts, research notes, evidence credentials, and `data/tool_ledger.jsonl` remain in your local workspace unless you explicitly run online bibliographic lookups (`search` / `verify-bib` / `fetch`) against public academic APIs (Crossref, OpenAlex, arXiv, PubMed).
- **MCP server (`workbench_mcp.py`)**: Runs over local `stdio` and invokes local CLI tools (`wb.py`, `toolbox.py`, `data2paper.py`). Review repository contents and path arguments before connecting untrusted agents or remote files.
- **Local Web UI (`web/server.py`)**: Binds to `127.0.0.1` by default for single-user local usage; do not expose it directly to untrusted public networks without an authenticating reverse proxy.
- **No silent secret collection**: Optional API configurations (`app_config.json`) are ignored via `.gitignore`; never commit credentials or private tokens to pull requests.
