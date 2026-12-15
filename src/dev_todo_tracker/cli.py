"""CLI for dev-todo-tracker."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import scan_repo


def build_parser():
    p = argparse.ArgumentParser(
        prog="dev-todo-tracker", description="Scan a repo for TODO/FIXME tags and expiries."
    )
    p.add_argument("root", nargs="?", default=".", type=Path)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-expired", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = scan_repo(args.root)
        if args.format == "json":
            print(json.dumps(report, indent=2, default=str))
        else:
            for finding in report["findings"]:
                owner = f" @{finding['owner']}" if finding["owner"] else ""
                expiry = f" expires:{finding['expiry']}" if finding["expiry"] else ""
                print(
                    f"{finding['file']}:{finding['line']}: {finding['tag']}{owner} "
                    f"{finding['message']}{expiry}"
                )
            print(f"total={report['total']} expired={len(report['expired'])}")
        return 1 if args.fail_on_expired and report["expired"] else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
