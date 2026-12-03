"""Compare two clean rebuilds and one path variation of a local ADK wheel."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from .model import canonical_json_bytes, sha256_bytes, sha256_file

_ROOT_FILES = ("pyproject.toml", "README.md", "LICENSE")
_EPOCH = "1704067200"


def _copy_regular(source: str | Path, destination: str | Path) -> None:
    source = Path(source)
    if source.is_symlink() or not source.is_file():
        raise ValueError("wheel input is not a regular file")
    mode = 0o755 if source.stat().st_mode & 0o111 else 0o644
    shutil.copyfile(source, destination)
    Path(destination).chmod(mode)


def _ignored(_directory: str, files: list[str]) -> set[str]:
    return {name for name in files if name == "__pycache__" or name.endswith((".pyc", ".egg-info"))}


def _freeze(root: Path, snapshot: Path) -> str:
    snapshot.mkdir()
    for name in _ROOT_FILES:
        _copy_regular(root / name, snapshot / name)
    source = root / "src"
    if source.is_symlink() or not source.is_dir():
        raise ValueError("wheel source directory is missing or unsafe")
    # Preserve links only long enough to detect and reject them without reading their targets.
    shutil.copytree(source, snapshot / "src", symlinks=True, ignore=_ignored, copy_function=_copy_regular)
    if any(item.is_symlink() for item in (snapshot / "src").rglob("*")):
        raise ValueError("wheel inputs must not contain symbolic links")
    files = []
    for item in sorted(snapshot.rglob("*")):
        if item.is_dir():
            item.chmod(0o755)
        else:
            files.append((item.relative_to(snapshot).as_posix(),
                          stat.S_IMODE(item.stat().st_mode), sha256_file(item)))
    return sha256_bytes(canonical_json_bytes(files))


def _build(snapshot: Path, path: Path, destination: Path, environment: dict[str, str]) -> Path:
    shutil.copytree(snapshot, path)
    destination.mkdir()
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "--isolated", "wheel", "--no-index", "--no-deps",
             "--no-build-isolation", "--no-cache-dir", "--disable-pip-version-check",
             "--wheel-dir", str(destination), "."],
            cwd=path, env=environment, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            check=True, timeout=120, umask=0o022,
        )
    finally:
        shutil.rmtree(path)
    wheels = list(destination.glob("*.whl"))
    if len(wheels) != 1:
        raise ValueError("wheel build did not produce exactly one artifact")
    return wheels[0]


def _entries(path: Path) -> list[tuple]:
    with ZipFile(path) as archive:
        return [
            (info.filename, sha256_bytes(archive.read(info)), info.date_time,
             info.external_attr, info.compress_type)
            for info in archive.infolist()
        ]


def _difference(baseline: Path, candidate: Path) -> dict:
    before, after = _entries(baseline), _entries(candidate)
    left, right = {row[0]: row[1:] for row in before}, {row[0]: row[1:] for row in after}
    fields = ("content", "timestamp", "attributes", "compression")
    return {
        "added": sorted(right.keys() - left.keys()),
        "removed": sorted(left.keys() - right.keys()),
        "entry_order_changed": [row[0] for row in before] != [row[0] for row in after],
        "changed": [
            {"path": name, "fields": [field for field, a, b in zip(fields, left[name], right[name]) if a != b]}
            for name in sorted(left.keys() & right.keys()) if left[name] != right[name]
        ],
    }


def check(root: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="adk-wheel-rebuild-") as name:
        work = Path(name).resolve()
        snapshot = work / "inputs"
        source_digest = _freeze(root, snapshot)
        env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT") if key in os.environ}
        home, temporary = work / "home", work / "tmp"
        home.mkdir()
        temporary.mkdir()
        env.update(HOME=str(home), TMPDIR=str(temporary), PYTHONHASHSEED="0", SOURCE_DATE_EPOCH=_EPOCH)
        wheels = []
        destination = work / "built"
        for label, source_path in (("baseline", "first"), ("repeat", "first"), ("different_path", "second")):
            wheel = _build(snapshot, work / source_path, destination, env)
            retained = destination.rename(work / label)
            wheels.append(retained / wheel.name)
        digest = sha256_file(wheels[0])
        comparisons = {}
        for label, wheel in zip(("repeat", "different_path"), wheels[1:]):
            observed = sha256_file(wheel)
            comparisons[label] = {"sha256": observed, "identical": observed == digest,
                                  "differences": None if observed == digest else _difference(wheels[0], wheel)}
        return {
            "schema": "adk-wheel-reproducibility/v1",
            "status": "pass" if all(item["identical"] for item in comparisons.values()) else "different",
            "source_snapshot_sha256": source_digest,
            "source_date_epoch": int(_EPOCH),
            "input_mode_policy": "0644-or-0755-preserve-executable",
            "python": ".".join(map(str, sys.version_info[:3])),
            "setuptools": version("setuptools"),
            "pip": version("pip"),
            "wheel": wheels[0].name,
            "sha256": digest,
            "comparisons": comparisons,
            "release_authorized": False,
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    try:
        value = check(args.root)
    except (BadZipFile, OSError, ValueError, subprocess.SubprocessError):
        print(json.dumps({"schema": "adk-wheel-reproducibility/v1", "status": "blocked",
                          "reason": "source-snapshot-or-local-build-failed", "release_authorized": False}))
        return 2
    print(json.dumps(value, ensure_ascii=False, sort_keys=True))
    return 0 if value["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
