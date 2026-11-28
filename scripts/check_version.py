#!/usr/bin/env python3
"""Fail if the version string differs across the files that must agree.

Usage: python3 scripts/check_version.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (file, regex with one capture group for the version)
SOURCES = [
    ("main.go", r'const version\s*=\s*"([^"]+)"'),
    ("msingi.sh", r'^VERSION="([^"]+)"'),
    ("msingi.ps1", r'^\$VERSION\s*=\s*"([^"]+)"'),
    ("install.ps1", r'^\s*Version:\s*(\S+)'),
    ("README.md", r'badge/version-([0-9][^-]*)-'),
]


def main():
    found = {}
    errors = []
    for rel, pattern in SOURCES:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            text = f.read()
        m = re.search(pattern, text, re.MULTILINE)
        if not m:
            errors.append(f"{rel}: version pattern not found")
        else:
            found[rel] = m.group(1)
    if len(set(found.values())) > 1:
        errors.append("version mismatch: " + ", ".join(f"{k}={v}" for k, v in found.items()))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"version OK: {next(iter(found.values()))} ({len(found)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
