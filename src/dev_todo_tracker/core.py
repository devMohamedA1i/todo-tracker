"""Repository TODO/FIXME scanning with owners, expiry gates, and blame ages."""

from __future__ import annotations

import re
import shutil
import subprocess
from datetime import UTC, date
from pathlib import Path

TAG_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b\s*(?:\(([^)]*)\))?\s*:?\s*(.*)")
EXPIRY_RE = re.compile(r"(?:before|by|until|@)\s*(\d{4}-\d{2}-\d{2})", re.I)
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}
TEXT_SUFFIXES = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".md",
    ".rs",
    ".go",
    ".java",
    ".rb",
    ".toml",
    ".yaml",
    ".yml",
    ".txt",
}


def _blame_age(root, rel_path, lineno, today):
    try:
        out = subprocess.run(
            [
                shutil.which("git") or "git",
                "-C",
                str(root),
                "blame",
                "--porcelain",
                "-L",
                f"{lineno},{lineno}",
                "--",
                str(rel_path),
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    match = re.search(r"author-time (\d+)", out.stdout)
    if not match:
        return None
    from datetime import datetime

    committed = datetime.fromtimestamp(int(match.group(1)), tz=UTC).date()
    return (today - committed).days


def scan_file(path, root, today=None):
    today = today or date.today()
    text = Path(path).read_text(encoding="utf-8", errors="ignore")
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        match = TAG_RE.search(line)
        if not match:
            continue
        tag, owner_raw, message = match.groups()
        owner = (owner_raw or "").strip() or None
        expiry = None
        expiry_match = EXPIRY_RE.search(message) or EXPIRY_RE.search(line)
        if expiry_match:
            try:
                expiry = date.fromisoformat(expiry_match.group(1)).isoformat()
            except ValueError:
                expiry = None
        findings.append(
            {
                "file": str(Path(path).relative_to(root))
                if Path(path).is_relative_to(root)
                else str(path),
                "line": lineno,
                "tag": tag,
                "owner": owner,
                "message": message.strip(),
                "expiry": expiry,
                "expired": bool(expiry and date.fromisoformat(expiry) < today),
                "blame_age_days": _blame_age(root, Path(path).relative_to(root), lineno, today)
                if (Path(root) / ".git").exists()
                else None,
            }
        )
    return findings


def scan_repo(root, today=None):
    base = Path(root)
    findings = []
    for path in sorted(base.rglob("*")):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        findings.extend(scan_file(path, base, today=today))
    by_tag = {}
    by_owner = {}
    for finding in findings:
        by_tag[finding["tag"]] = by_tag.get(finding["tag"], 0) + 1
        owner = finding["owner"] or "unassigned"
        by_owner[owner] = by_owner.get(owner, 0) + 1
    return {
        "findings": findings,
        "total": len(findings),
        "by_tag": by_tag,
        "by_owner": by_owner,
        "expired": [f for f in findings if f["expired"]],
    }
