"""Read actual top-level timing values for the existing budget reporter."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Sequence

from .strict_json import read

_MODES = ("quick", "full", "benchmark")
_MAX_INTEGER = (1 << 63) - 1


def timing_values(manifest_path: Path, timing_path: Path) -> tuple[str, int, int]:
    """Reject ambiguous input rather than truncating or selecting nested values."""
    return _timing_values(read(manifest_path, regular_only=True), read(timing_path, regular_only=True))


def _timing_values(manifest, timing) -> tuple[str, int, int]:
    if not isinstance(timing, dict) or not isinstance(manifest, dict):
        raise ValueError("timing and budget inputs must be objects")
    if type(timing.get("schema_version")) is not int or timing["schema_version"] != 1:
        raise ValueError("unsupported timing schema")
    mode = timing.get("mode")
    elapsed = timing.get("elapsed_ms")
    if not isinstance(mode, str) or mode not in _MODES:
        raise ValueError("unknown timing mode")
    if type(elapsed) is not int or not 0 <= elapsed <= _MAX_INTEGER:
        raise ValueError("elapsed_ms must be a bounded nonnegative integer")
    budgets = manifest.get("budgets")
    if not isinstance(budgets, list) or not budgets:
        raise ValueError("configured budgets are missing")
    version = ".".join(map(str, sys.version_info[:2]))
    choices: dict[str, int] = {}
    for budget in budgets:
        if not isinstance(budget, dict):
            raise ValueError("configured budget must be an object")
        if budget.get("mode") != mode:
            continue
        scope = budget.get("python", "default")
        maximum = budget.get("max_elapsed_ms")
        if (not isinstance(scope, str) or not scope or scope in choices
                or type(maximum) is not int or not 0 < maximum <= _MAX_INTEGER):
            raise ValueError("configured mode budget is invalid or ambiguous")
        choices[scope] = maximum
    maximum = choices.get(version, choices.get("default"))
    if maximum is None:
        raise ValueError("no budget configured for timing mode and interpreter")
    return mode, elapsed, maximum


def compare_receipts(manifest_path: Path, current: Path, baseline: Path) -> dict:
    manifest = read(manifest_path, regular_only=True)

    def extract(path):
        document = read(path, regular_only=True)
        mode, elapsed, budget = _timing_values(manifest, document)
        tests = document.get("tests", [])
        if not isinstance(tests, list) or len(tests) > 500:
            raise ValueError("invalid test timing list")
        by_name = {}
        for row in tests:
            if not isinstance(row, dict):
                raise ValueError("invalid test timing row")
            name, duration, status = row.get("name"), row.get("elapsed_ms"), row.get("status")
            if (not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,120}", name)
                    or type(duration) is not int or not 0 <= duration <= _MAX_INTEGER
                    or status not in ("pass", "fail") or name in by_name):
                raise ValueError("invalid or duplicate test timing")
            by_name[name] = (duration, status)
        environment = document.get("environment")
        reading = environment.get("end") if isinstance(environment, dict) else None
        reading = reading if isinstance(reading, dict) else {}
        return mode, elapsed, budget, by_name, reading

    mode, elapsed, budget, tests, env = extract(current)
    old_mode, old_elapsed, old_budget, old_tests, old_env = extract(baseline)
    fields = ("python", "os", "architecture", "cpu_affinity_count", "cpu_limit",
              "image_digest_declared", "procfs_pressure_avg60_percent")
    differences = [field for field in fields if env.get(field) != old_env.get(field)]
    missing = [field for field in fields if field not in env or field not in old_env
               or (field == "image_digest_declared" and not (env[field] and old_env[field]))]
    same_suite = (mode == old_mode and bool(tests) and tests.keys() == old_tests.keys()
                  and all(tests[name][1] == old_tests[name][1] for name in tests))
    matched = sorted(tests.keys() & old_tests.keys(),
                     key=lambda name: (-(tests[name][0] - old_tests[name][0]), name))

    def pressure(environment):
        values = environment.get("procfs_pressure_avg60_percent")
        return {key: value for key in ("cpu", "io")
                if isinstance(values, dict) and type(value := values.get(key)) in (int, float)
                and 0 <= value <= 100}

    return {
        "baseline_exceeded": old_elapsed > old_budget, "current_exceeded": elapsed > budget,
        "baseline_elapsed_ms": old_elapsed, "current_elapsed_ms": elapsed,
        "same_suite": same_suite, "changed_environment_fields": differences,
        "missing_environment_fields": missing, "causality_established": False,
        "baseline_pressure_avg60_percent": pressure(old_env),
        "current_pressure_avg60_percent": pressure(env),
        "largest_increases": [{"test": name, "baseline_ms": old_tests[name][0],
                               "current_ms": tests[name][0], "delta_ms": tests[name][0] - old_tests[name][0]}
                              for name in matched[:5] if tests[name][0] > old_tests[name][0]],
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("timing", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.compare is not None:
            print(json.dumps(compare_receipts(args.manifest, args.timing, args.compare), separators=(",", ":")))
            return 0
        values = timing_values(args.manifest, args.timing)
    except (OSError, ValueError):
        print("[FAIL] invalid timing JSON or configured mode budget", file=sys.stderr)
        return 1
    # Only allowlisted mode and bounded integers reach the shell's read/compare.
    print(*values)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
