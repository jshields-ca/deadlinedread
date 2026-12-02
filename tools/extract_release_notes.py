#!/usr/bin/env python3
"""Extract formatted release notes for a specific version tag from CHANGELOG.md."""

from __future__ import annotations

import pathlib
import re
import sys


def extract_notes(changelog_text: str, version: str) -> str:
    """Return the markdown body for `## [<version>]` from CHANGELOG.md."""
    clean_version = version.lstrip("v")
    pattern = re.compile(
        rf"^## \[{re.escape(clean_version)}\][^\n]*\n(.*?)(?=^## |\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(changelog_text)
    if not match:
        return (
            f"## Deadline Dread v{clean_version}\n\n"
            "See the full commit history and [CHANGELOG.md](CHANGELOG.md) for details.\n"
        )
    body = re.sub(r"\n---\s*$", "", match.group(1).strip())
    return (
        f"{body}\n\n"
        "---\n"
        f"📖 Full history: [CHANGELOG.md](https://github.com/jshields-ca/deadlinedread/blob/main/CHANGELOG.md)\n"
    )


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: extract_release_notes.py <version-tag>", file=sys.stderr)
        return 1

    repo_root = pathlib.Path(__file__).resolve().parent.parent
    changelog_path = repo_root / "CHANGELOG.md"
    changelog_text = changelog_path.read_text(encoding="utf-8")
    print(extract_notes(changelog_text, sys.argv[1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
