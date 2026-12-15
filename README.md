# dev-todo-tracker

Scans repositories for `TODO`/`FIXME`/`HACK`/`XXX` tags with owners, expiry dates, git-blame ages, and CI expiry gates. Written in Python for developer tooling, ASTs, code generators, and linters, it runs locally and its test suite is fully testable offline.

## Problem

TODOs without owners or deadlines rot forever. This scanner parses tags like `TODO(ada): fix before 2026-01-01`, groups by tag/owner, and fails CI when expiries pass.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Scan the current repo:

```bash
dev-todo-tracker . --fail-on-expired
```

3. JSON report:

```bash
dev-todo-tracker . --format json
```

## Architecture

Tags match in common text/code suffixes (skipping vendored dirs). Owner comes from `(owner)`; expiry from `before|by|until|@ YYYY-MM-DD`. When a `.git` dir exists, blame age (days) is attached per finding.

## Usage

```python
from dev_todo_tracker import scan_repo

report = scan_repo(".")
print(report["expired"])
```

CLI flags: positional `root`, `--format {text,json}`, and `--fail-on-expired`.

## License

Apache-2.0. See [LICENSE](LICENSE).
