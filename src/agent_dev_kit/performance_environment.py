"""Report bounded execution-environment facts for local suite timings."""
from __future__ import annotations

import argparse
import json
import math
import os
import platform
import re
from pathlib import Path


def _read(path: Path) -> str:
    try:
        with path.open(encoding="ascii") as stream:
            return stream.read(8192)
    except (OSError, UnicodeError):
        return ""


def _cpu_limit(proc: Path, cgroup: Path) -> dict | None:
    for line in _read(proc / "self/cgroup").splitlines():
        fields = line.split(":", 2)
        if len(fields) != 3:
            continue
        _, controllers, name = fields
        parts = name.strip("/").split("/") if name != "/" else []
        if any(part in {"", ".", ".."} for part in parts):
            continue
        if not controllers:
            values = _read(cgroup.joinpath(*parts, "cpu.max")).split()
        elif "cpu" in controllers.split(","):
            directory = cgroup.joinpath("cpu", *parts)
            values = [_read(directory / key).strip() for key in ("cpu.cfs_quota_us", "cpu.cfs_period_us")]
        else:
            continue
        if len(values) != 2:
            continue
        quota, period = values
        try:
            period_us = int(period)
            quota_us = None if quota in {"max", "-1"} else int(quota)
        except ValueError:
            continue
        if period_us > 0 and (quota_us is None or quota_us > 0):
            return {"period_us": period_us, "quota_us": quota_us, "scope": "process-cgroup"}
    return None


def _pressure(path: Path) -> float | None:
    observation = re.search(r"(?m)^some .*?\bavg60=([0-9.]+)\b", _read(path))
    if observation is None:
        return None
    try:
        percentage = float(observation.group(1))
    except ValueError:
        return None
    return percentage if math.isfinite(percentage) and 0 <= percentage <= 100 else None


def _available_bytes(directory: Path) -> int | None:
    try:
        disk = os.statvfs(directory)
        return disk.f_bavail * disk.f_frsize
    except (AttributeError, OSError):
        return None


def snapshot(root: Path, output_dir: Path, *, proc: Path = Path("/proc"),
             cgroup: Path = Path("/sys/fs/cgroup")) -> dict:
    try:
        affinity = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        affinity = None
    image = os.getenv("ADK_TIMING_IMAGE_DIGEST", "")
    return {
        "os": platform.system(),
        "architecture": platform.machine(),
        "python": platform.python_version(),
        "cpu_affinity_count": affinity,
        "cpu_limit": _cpu_limit(proc, cgroup),
        "procfs_pressure_avg60_percent": {"cpu": _pressure(proc / "pressure/cpu"),
                                         "io": _pressure(proc / "pressure/io")},
        "workspace_volume_available_bytes": _available_bytes(root),
        "timing_output_volume_available_bytes": _available_bytes(output_dir),
        "image_digest_declared": image if re.fullmatch(r"sha256:[0-9a-f]{64}", image) else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(snapshot(args.root, args.output_dir), separators=(",", ":")))


if __name__ == "__main__":
    main()
