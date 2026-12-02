"""Public ADK command-line interface."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import date
from functools import partial
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING, Callable, Optional, Sequence, cast

from .cli_runtime import (
    ROOT,
    _json,
    _manifest,
    _write_json,
    _write_text,
)

if TYPE_CHECKING:
    from .model import Manifest


def _cmd_manifest(argv: Sequence[str]) -> int:
    from .contracts.manifest_composition import composition_check
    from .model import canonical_json_bytes, sha256_bytes

    parser = argparse.ArgumentParser(prog="devkit.sh manifest")
    sub = parser.add_subparsers(dest="action", required=True)
    check = sub.add_parser("composition-check")
    check.add_argument("--summary-json", action="store_true")
    args = parser.parse_args(argv)

    manifest = _manifest()
    policy = json.loads(
        (ROOT / "manifests" / "manifest_composition_policy.json").read_text(encoding="utf-8")
    )
    result = composition_check(
        manifest.data,
        policy,
        source_digest=manifest.digest,
        source_is_canonical=manifest.source == (ROOT / "manifest.json").resolve(),
        digest=lambda value: sha256_bytes(canonical_json_bytes(value)),
    )
    if args.summary_json:
        _json(result)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "pass" else 1


def _cmd_validate(argv: Sequence[str]) -> int:
    from .validation_contract import validate_repository

    parser = argparse.ArgumentParser(prog="devkit.sh validate")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--summary-json", action="store_true")
    args = parser.parse_args(argv)

    result = validate_repository(ROOT, strict=args.strict, quick=args.quick)
    if args.summary_json:
        _json(result)
    elif result["status"] == "pass":
        print(
            "Validation passed. strict={} quick={}".format(
                int(args.strict),
                int(args.quick),
            )
        )
    else:
        for failure in result.get("failures", []):
            print("[FAIL] {}".format(failure), file=sys.stderr)
    return 0 if result["status"] == "pass" else 1

def _cmd_doctor(argv: Sequence[str]) -> int:
    from .doctor import run_doctor

    parser = argparse.ArgumentParser(prog="devkit.sh doctor")
    parser.add_argument("--require-runtime", action="append", choices=("codex", "claude"), default=[])
    parser.add_argument("--target")
    parser.add_argument("--summary-json", action="store_true")
    args = parser.parse_args(argv)
    result = run_doctor(
        _manifest(),
        required_runtimes=args.require_runtime,
        target=Path(args.target) if args.target else None,
    )
    if args.summary_json:
        _json(result)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "pass" else 1


def _cmd_catalog(argv: Sequence[str]) -> int:
    from .catalog_contract import main as catalog_main

    return catalog_main([*list(argv), "--root", str(ROOT)])


def _cmd_match(argv: Sequence[str]) -> int:
    from .matcher import main as matcher_main

    return matcher_main(argv)


def _cmd_benchmark(argv: Sequence[str]) -> int:
    from .quality import benchmark_markdown, run_benchmark

    parser = argparse.ArgumentParser(prog="devkit.sh benchmark")
    sub = parser.add_subparsers(dest="action", required=True)
    run = sub.add_parser("run")
    run.add_argument("--iterations", type=int, default=5)
    run.add_argument("--output")
    run.add_argument("--summary-json", action="store_true")
    report = sub.add_parser("report")
    report.add_argument("--input", required=True)
    report.add_argument("--output")
    args = parser.parse_args(argv)
    if args.action == "run":
        value = run_benchmark(_manifest(), args.iterations)
        if args.output:
            _write_json(Path(args.output), value)
        if args.summary_json or not args.output:
            _json(value)
        return 0 if value["status"] == "pass" else 1
    value = json.loads(Path(args.input).read_text(encoding="utf-8"))
    text = benchmark_markdown(value)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


def _cmd_security(argv: Sequence[str]) -> int:
    from .quality import security_check

    parser = argparse.ArgumentParser(prog="devkit.sh security")
    parser.add_argument("action", choices=("check",))
    parser.add_argument("--summary-json", action="store_true")
    args = parser.parse_args(argv)
    result = security_check(_manifest())
    if args.summary_json:
        _json(result)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["status"] == "fail" else 0


def _cmd_goal(argv: Sequence[str]) -> int:
    if argv and argv[0] in {"plan-check", "render", "resume"}:
        from .goal_plan import main as goal_plan

        action = "check" if argv[0] == "plan-check" else argv[0]
        return goal_plan([action, *argv[1:]])
    if argv and argv[0] == "state-check":
        from .planning_state import main as state_check

        return state_check(argv[1:])
    if not argv or argv[0] != "check":
        from .model import ManifestError

        raise ManifestError("usage: devkit.sh goal {check|state-check|plan-check|render|resume} [options]")
    return subprocess.call(["bash", str(ROOT / "scripts" / "check-goal-contracts.sh")] + list(argv[1:]), cwd=str(ROOT))


def _cmd_capability(argv: Sequence[str]) -> int:
    if not argv or argv[0] != "health":
        from .model import ManifestError

        raise ManifestError("usage: devkit.sh capability health [--summary-json]")
    return subprocess.call(["bash", str(ROOT / "scripts" / "check-capability-health.sh")] + list(argv[1:]), cwd=str(ROOT))


def _cmd_harness(argv: Sequence[str]) -> int:
    from .readiness import readiness_markdown, run_harness_readiness

    parser = argparse.ArgumentParser(prog="devkit.sh harness")
    sub = parser.add_subparsers(dest="action", required=True)
    readiness = sub.add_parser("readiness")
    readiness.add_argument("--root", default=".")
    readiness.add_argument(
        "--contract", default=str(ROOT / "manifests" / "harness_readiness_contracts.json")
    )
    readiness.add_argument("--output")
    readiness.add_argument("--summary-json", action="store_true")
    readiness.add_argument("--gate", action="store_true")
    readiness.add_argument(
        "--as-of", help="固定 report-only 评估日期（YYYY-MM-DD）；--gate 强制使用当天"
    )
    args = parser.parse_args(argv)
    as_of = date.fromisoformat(args.as_of) if args.as_of else None
    report = run_harness_readiness(
        Path(args.root),
        Path(args.contract),
        mode="gate" if args.gate else "report-only",
        as_of=as_of,
    )
    markdown = readiness_markdown(report)
    if args.output:
        _write_text(Path(args.output), markdown)
    if args.summary_json:
        _json(report)
    elif not args.output:
        print(markdown, end="")
    else:
        print("Harness readiness {} -> {}".format(report["overall_status"], Path(args.output).resolve()))
    if args.gate and report["overall_status"] != "pass":
        return 2
    return 0


def _cmd_task_cost(argv: Sequence[str]) -> int:
    from .task_cost import TASK_TYPES as TASK_COST_TYPES
    from .task_cost import classify_task_cost, validate_skill_usage

    parser = argparse.ArgumentParser(prog="devkit.sh task-cost")
    parser.add_argument("--task", required=True)
    parser.add_argument("--task-type", choices=sorted(TASK_COST_TYPES), default="general")
    parser.add_argument("--risk-level", choices=("low", "medium", "high"), default="low")
    parser.add_argument("--changed-files", type=int, default=0)
    parser.add_argument("--project-facts", action="store_true")
    parser.add_argument("--long-task", action="store_true")
    parser.add_argument("--shared-contract", action="store_true")
    parser.add_argument("--external-write", action="store_true")
    parser.add_argument("--destructive", action="store_true")
    parser.add_argument("--skill", action="append", default=[])
    parser.add_argument("--output")
    parser.add_argument("--summary-json", action="store_true")
    args = parser.parse_args(argv)
    receipt = classify_task_cost(
        args.task,
        task_type=args.task_type,
        risk_level=args.risk_level,
        changed_files=args.changed_files,
        project_facts=args.project_facts,
        long_task=args.long_task,
        shared_contract=args.shared_contract,
        external_write=args.external_write,
        destructive=args.destructive,
    )
    receipt["skill_usage"] = validate_skill_usage(receipt, args.skill)
    if args.output:
        _write_json(Path(args.output), receipt)
    if args.summary_json:
        _json(receipt)
    elif not args.output:
        print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if receipt["skill_usage"]["status"] == "pass" else 2


def _module_command(module: str, argv: Sequence[str], *, with_root: bool = False) -> int:
    entrypoint = import_module(module, __package__).main
    arguments = ["--root", str(ROOT), *argv] if with_root and "--root" not in argv else list(argv)
    return cast(int, entrypoint(arguments))


def _delivery(command: str, argv: Sequence[str]) -> int:
    from .delivery_cli import main as delivery_main

    return delivery_main([command, *argv])


def _eval(argv: Sequence[str]) -> int:
    from .evaluation_cli import main as evaluation_main

    return evaluation_main(argv)


def _group(actions: dict[str, tuple[str, Callable[[Sequence[str]], int]]], argv: Sequence[str]) -> int:
    if not argv or argv[0] in ("help", "-h", "--help"):
        print("Available actions:")
        for action, (description, _) in actions.items():
            print(f"  {action:24s} {description}")
        return 0
    action, *arguments = argv
    command = actions.get(action)
    if command is None:
        print(f"[FAIL] unknown action: {action}", file=sys.stderr)
        return 2
    return command[1](arguments)


def _target(argv: Sequence[str]) -> int:
    if argv and argv[0] in _TARGET_ACTIONS:
        return _group(_TARGET_ACTIONS, argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print("Additional actions: " + ", ".join(_TARGET_ACTIONS))
    return _delivery("target", argv)


def _migration_profile_assets(manifest: Manifest, name: str) -> tuple[str, ...] | None:
    if name not in manifest.data["profiles"]:
        return None
    resolved = manifest.resolve_profiles([name])
    return tuple(f"{asset.kind}:{asset.name}" for asset in (*resolved.agents, *resolved.skills))


def _cmd_migrate(argv: Sequence[str]) -> int:
    from .model import Manifest

    parser = argparse.ArgumentParser(prog="adk migrate")
    actions = parser.add_subparsers(dest="action", required=True)
    plan = actions.add_parser("plan")
    plan.add_argument("--previous-source", type=Path, required=True)
    plan.add_argument("--candidate-source", type=Path, required=True)
    plan.add_argument("--summary-json", action="store_true")
    args = parser.parse_args(argv)
    previous = Manifest.load(args.previous_source)
    candidate = Manifest.load(args.candidate_source)
    assets = [
        {f"{asset.kind}:{asset.name}" for kind in ("agent", "skill") for asset in manifest.all_assets(kind)}
        for manifest in (previous, candidate)
    ]
    profile_changes = {}
    for name in sorted(set(previous.data["profiles"]) | set(candidate.data["profiles"])):
        before = _migration_profile_assets(previous, name)
        after = _migration_profile_assets(candidate, name)
        if before != after:
            previous_assets, candidate_assets = set(before or ()), set(after or ())
            profile_changes[name] = {
                "added": sorted(candidate_assets - previous_assets),
                "removed": sorted(previous_assets - candidate_assets),
                "previous_order": before,
                "candidate_order": after,
            }
    result = {
        "schema": "adk-cli-result/v2",
        "operation": "migrate.plan",
        "status": "planned",
        "reason_codes": [],
        "source_fingerprint": candidate.digest,
        "data": {
            "previous": {"version": previous.version, "manifest_sha256": previous.digest},
            "candidate": {"version": candidate.version, "manifest_sha256": candidate.digest},
            "commands": dict(_RETIRED_COMMANDS),
            "assets": {
                "retained": sorted(assets[0] & assets[1]),
                "removed": sorted(assets[0] - assets[1]),
                "added": sorted(assets[1] - assets[0]),
            },
            "profile_changes": profile_changes,
            "default_profile": {"previous": previous.default_profile, "candidate": candidate.default_profile},
            "consumer_scope": ["llm_agent", "codex", "direct-targets"],
            "rollback": "verify the previous release and use its exact source with the existing install receipt",
            "signatures_verified": False,
            "writes": False,
        },
    }
    if args.summary_json:
        _json(result)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def _script(path: str, argv: Sequence[str], *, action: str | None = None) -> int:
    arguments = [action, *argv] if action is not None else list(argv)
    return subprocess.call(["bash", str(ROOT / path), *arguments], cwd=str(ROOT))


_ASSET_ACTIONS = {
    "catalog": ("生成或检索 Agent/Skill 目录", _cmd_catalog),
    "match": ("按 Skill Content v2 匹配 Skill 路由", _cmd_match),
    "profile-footprint": ("测量 Profile 资产体积", partial(_module_command, ".profile_context_footprint", with_root=True)),
    "phase-context": ("解析阶段上下文", partial(_module_command, ".phase_context", with_root=True)),
    "skill-relationships": ("查询 Skill 关系", partial(_module_command, ".skill_relationships", with_root=True)),
}
_CHANGE_ACTIONS = {
    "propose": ("创建或推进变更提案", partial(_script, "scripts/workflow.sh", action="propose")),
    "apply": ("应用已批准变更", partial(_script, "scripts/workflow.sh", action="apply")),
    "verify": ("验证变更与证据", partial(_script, "scripts/workflow.sh", action="verify")),
    "review": ("执行变更审查", partial(_script, "scripts/workflow.sh", action="review")),
    "archive": ("归档已闭环变更", partial(_script, "scripts/workflow.sh", action="archive")),
}
_TARGET_ACTIONS = {
    "source-probe": ("探测目标源码布局", partial(_module_command, ".target_source_probe", with_root=True)),
    "native-campaign": ("准备、运行和收口原生运行时验证", partial(_module_command, ".native_campaign", with_root=True)),
}

# Historical command spellings for the read-only migration report.
_RETIRED_COMMANDS = {
    "catalog": "adk asset catalog",
    "match": "adk asset match",
    "profile-footprint": "adk asset profile-footprint",
    "phase-context": "adk asset phase-context",
    "skill-relationships": "adk asset skill-relationships",
    "propose": "adk change propose",
    "apply": "adk change apply",
    "verify": "adk change verify",
    "review": "adk change review",
    "archive": "adk change archive",
    "target-source-probe": "adk target source-probe",
    "native-campaign": "adk target native-campaign",
}


_COMMANDS: dict[str, tuple[str, Callable[[Sequence[str]], int]]] = {
    "asset": ("目录、匹配、Profile、上下文与关系查询", partial(_group, _ASSET_ACTIONS)),
    "change": ("变更提案与交付流程", partial(_group, _CHANGE_ACTIONS)),
    "validate": ("校验 canonical manifest 与资产结构", _cmd_validate),
    "manifest": ("检查 canonical manifest composition", _cmd_manifest),
    "migrate": ("只读比较旧版与候选资产和命令", _cmd_migrate),
    "doctor": ("检查运行环境与 M5-ready 前置条件", _cmd_doctor),
    "platform": ("检查平台契约、证据与目标", partial(_module_command, ".agent_platform_cli")),
    "export": ("确定性导出目标资产", partial(_delivery, "export")),
    "target": ("验证目标、探测布局或运行原生验证", _target),
    "install": ("规划、应用或回滚安装", partial(_delivery, "install")),
    "lock": ("核验或显式清理目标写锁", partial(_delivery, "lock")),
    "benchmark": ("运行或展示资产平台性能基准", _cmd_benchmark),
    "security": ("检查资产与发布安全", _cmd_security),
    "eval": ("运行确定性或真实运行时评测", _eval),
    "release": ("检查、构建或发布制品", partial(_delivery, "release")),
    "test": ("运行完整回归测试", partial(_script, "tests/run_all.sh")),
    "goal": ("检查 ADK 目标契约", _cmd_goal),
    "capability": ("检查 ADK 能力健康", _cmd_capability),
    "harness": ("检查目标仓 Harness readiness", _cmd_harness),
    "task-cost": ("生成任务成本与执行预算回执", _cmd_task_cost),
}


def _help() -> None:
    print("Usage:\n  ./scripts/devkit.sh <command> [options]\n\nCommands:")
    for name, (description, _) in _COMMANDS.items():
        print(f"  {name:24s} {description}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        _help()
        return 0
    command, rest = argv[0], argv[1:]
    registered = _COMMANDS.get(command)
    if registered is None:
        print(f"[FAIL] unknown command: {command}", file=sys.stderr)
        _help()
        return 2
    try:
        return registered[1](rest)
    except (OSError, ValueError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
