"""Bind declared files to the existing Workflow's per-VERIFY handoff."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

from .strict_json import read, read_bytes

_ID = re.compile(r"VERIFY-[0-9]{3,}")
_PATH = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*")


def verification_inputs(change: Path, root: Path) -> dict[str, str]:
    document = read(change / "verification-inputs.json", max_bytes=32_768, regular_only=True)
    proposal = read_bytes(change / "proposal.md", max_bytes=256_000, regular_only=True).decode("utf-8")
    contract = proposal.partition("\n## Canonical Change Contract\n")[2].split("\n## ", 1)[0]
    known_ids = {columns[9].strip() for line in contract.splitlines() if line.startswith("|")
                 if len(columns := line.split("|")) > 9}
    if not isinstance(document, dict) or not 1 <= len(document) <= 64:
        raise ValueError("invalid verification-inputs map")
    files: dict[str, list[str | int]] = {}
    remaining = 32 * 1024 * 1024
    result = {}
    for check, paths in sorted(document.items()):
        if not _ID.fullmatch(check) or check not in known_ids or not isinstance(paths, list) or not 1 <= len(paths) <= 32:
            raise ValueError("invalid verification ID or file list")
        if not all(isinstance(name, str) and len(name) <= 240 and _PATH.fullmatch(name)
                   and not {".", "..", ".git"}.intersection(name.split("/")) for name in paths):
            raise ValueError("invalid verification input path")
        if len(set(paths)) != len(paths):
            raise ValueError("duplicate verification input path")
        rows = []
        for name in sorted(paths):
            if name not in files:
                path = root / name
                if path.resolve() != path or remaining < 1:
                    raise ValueError("unsafe path or verification input byte limit exceeded")
                data = read_bytes(path, max_bytes=min(remaining, 8 * 1024 * 1024), regular_only=True)
                remaining -= len(data)
                files[name] = [name, stat.S_IMODE(path.stat().st_mode), hashlib.sha256(data).hexdigest()]
            rows.append(files[name])
        payload = json.dumps(rows, separators=(",", ":")).encode("utf-8")
        result[check] = hashlib.sha256(payload).hexdigest()
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("change", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("--previous")
    args = parser.parse_args()
    try:
        current = verification_inputs(args.change, args.root.resolve(strict=True))
        if args.previous is not None:
            old = json.loads(args.previous)
            if not isinstance(old, dict):
                raise ValueError("invalid previous binding")
            changed = sorted(key for key in old.keys() | current.keys() if old.get(key) != current.get(key))
            print(" ".join(key for key in changed if _ID.fullmatch(key)))
        else:
            print(json.dumps(current, separators=(",", ":")))
    except (OSError, ValueError, RuntimeError):
        print("[FAIL] invalid or unavailable verification input", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
