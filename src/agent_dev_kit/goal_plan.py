"""Read-only Goal contract lint/render; never a runtime authority or evidence verifier."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Optional, Sequence

from .planning_state import _reject_symlink_path, current_state_field_issues
from .strict_json import read_bytes as read_bounded_bytes, loads as load_strict_json


MAX_PLAN_BYTES = 65536
MAX_STATE_BYTES = 8192


def _load_document(path: Path, limit: int) -> tuple[dict, bytes]:
    _reject_symlink_path(path)
    raw = read_bounded_bytes(path, max_bytes=limit, regular_only=True)
    value = load_strict_json(raw, max_bytes=limit)
    if not isinstance(value, dict):
        raise ValueError("document must be an object")
    return value, raw


def load(path: Path, limit: int) -> dict:
    return _load_document(path, limit)[0]


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _texts(value: Any, minimum: int = 1, maximum: int = 100) -> bool:
    return (isinstance(value, list) and minimum <= len(value) <= maximum
            and all(_text(item) for item in value) and len(set(value)) == len(value))


def check(plan: dict, state: Optional[dict] = None) -> dict:
    """Validate a batch selected for execution; recovery never weakens this API."""
    return _check(plan, state, for_resume=False)


def _check(plan: dict, state: Optional[dict], *, for_resume: bool) -> dict:
    reasons = []
    required = {"schema_version", "objective", "original_goal_ref", "constraints",
                "parent_criteria", "deliverables", "batch", "budget_proposal"}
    if set(plan) != required or plan.get("schema_version") != "adk.goal-plan/v1":
        reasons.append("plan-fields-invalid")
    for key in ("objective", "original_goal_ref"):
        if not _text(plan.get(key)):
            reasons.append(key + "-missing")
    if not _texts(plan.get("constraints"), maximum=20):
        reasons.append("constraints-invalid")
    parents = plan.get("parent_criteria")
    if not _texts(parents):
        reasons.append("parent-criteria-invalid")
        parents = []
    items = plan.get("deliverables")
    ids, covered, graph = set(), set(), {}
    if not isinstance(items, list) or not 1 <= len(items) <= 100:
        reasons.append("deliverables-invalid")
        items = []
    for item in items:
        fields = {"id", "parents", "outcome", "verify", "evidence", "depends_on", "status", "layer"}
        if not isinstance(item, dict) or set(item) != fields:
            reasons.append("deliverable-fields-invalid")
            continue
        key = item["id"]
        if not _text(key) or key in ids:
            reasons.append("deliverable-id-invalid")
            continue
        ids.add(key)
        if not _texts(item["parents"]) or any(p not in parents for p in item["parents"]):
            reasons.append("parent-reference-invalid")
        else:
            covered.update(item["parents"])
        if not _text(item["outcome"]) or not _texts(item["verify"], maximum=12):
            reasons.append("observable-acceptance-missing")
        if not _texts(item["evidence"], minimum=0, maximum=12):
            reasons.append("evidence-refs-invalid")
        if item["status"] not in ("open", "ready", "blocked", "closed"):
            reasons.append("deliverable-status-invalid")
        if item["status"] == "closed" and not item["evidence"]:
            reasons.append("closed-without-evidence")
        if item["layer"] not in ("software", "board", "external"):
            reasons.append("evidence-layer-invalid")
        if not _texts(item["depends_on"], minimum=0):
            reasons.append("dependencies-invalid")
        else:
            graph[key] = item["depends_on"]
    if set(parents) - covered:
        reasons.append("original-criteria-unmapped")
    if any(dep not in ids for deps in graph.values() for dep in deps):
        reasons.append("unknown-dependency")
    statuses = {x["id"]: x["status"] for x in items
                if isinstance(x, dict) and _text(x.get("id")) and "status" in x}
    for key, deps in graph.items():
        if statuses.get(key) in ("closed", "ready") and any(statuses.get(dep) != "closed" for dep in deps):
            reasons.append("ready-or-closed-with-open-dependency")
    remaining = {key: set(deps) for key, deps in graph.items()}
    while remaining:
        leaves = {key for key, deps in remaining.items() if not deps}
        if not leaves:
            reasons.append("dependency-cycle-or-unresolved")
            break
        remaining = {key: deps - leaves for key, deps in remaining.items() if key not in leaves}
    batch = plan.get("batch")
    fields = {"id", "deliverables", "scope", "done_when", "verification", "stop", "replan_effect"}
    if not isinstance(batch, dict) or set(batch) != fields:
        reasons.append("batch-fields-invalid")
    else:
        selected = batch["deliverables"]
        if not _text(batch["id"]) or not _texts(selected, maximum=4) or any(x not in ids for x in selected):
            reasons.append("batch-selection-invalid")
        elif not for_resume and any(statuses.get(x) not in ("ready", "open") for x in selected):
            reasons.append("batch-selected-unavailable-deliverable")
        elif any(statuses.get(dep) != "closed" for x in selected
                 if not (for_resume and statuses.get(x) == "blocked")
                 for dep in graph.get(x, [])):
            reasons.append("batch-selected-with-open-dependency")
        if not _texts(batch["scope"], maximum=20) or not _text(batch["done_when"]):
            reasons.append("batch-exit-or-scope-missing")
        verification = batch["verification"]
        if (not isinstance(verification, dict) or set(verification) != {"targeted", "milestone", "final"}
                or any(not _texts(v, maximum=12) for v in verification.values())):
            reasons.append("verification-scopes-invalid")
        stop = batch["stop"]
        if (not isinstance(stop, dict) or set(stop) != {"same_failure_limit", "nonclosing_batch_limit", "external_trigger"}
                or any(type(stop.get(k)) is not int or stop[k] < 1 for k in ("same_failure_limit", "nonclosing_batch_limit"))
                or not _text(stop.get("external_trigger"))):
            reasons.append("stop-condition-invalid")
        if not _text(batch["replan_effect"]):
            reasons.append("replan-effect-missing")
    budget = plan.get("budget_proposal")
    # An honest unknown token estimate is preferable to fabricated precision.
    # This is only a proposal; the native Goal's authority/budget is untouched.
    tokens = budget.get("tokens") if isinstance(budget, dict) else None
    if (not isinstance(budget, dict) or set(budget) != {"tokens", "basis", "native_goal_applied"}
            or (tokens is not None and (type(tokens) is not int or tokens < 1))
            or not _text(budget.get("basis")) or budget.get("native_goal_applied") is not False):
        reasons.append("budget-proposal-invalid-or-claims-authority")
    if state is not None:
        for key, _ in current_state_field_issues(state):
            if key in ("schema", "fields"):
                reasons.append("current-state-fields-invalid")
            elif key == "work_in_progress":
                reasons.append("current-state-work-in-progress-invalid")
            else:
                reasons.append("state-" + key + "-invalid")
    return {"schema_version": "adk.goal-plan-check/v1", "status": "fail" if reasons else "pass",
            "read_only": True, "runtime_authority": False, "completion_allowed": False,
            "evidence_contents_verified": False, "reasons": sorted(set(reasons)),
            "parent_count": len(parents), "deliverable_count": len(items)}


# The caller supplies an observation from the host. Do not infer it from
# arbitrary milestone, blocker, evidence-reference or next-action text.
RESUME_OBSERVATIONS = {
    "approved": ("原验收对应的当前快照验证", "核对已批准批次的第一个未验证交付"),
    "ci-pending": ("同一 CI 运行的终态回执", "等待该运行的终态事件"),
    "evidence-conflict": ("能解释差异的原始证据", "回读冲突引用并对账"),
    "verification-missing": ("当前实现快照的验证回执", "核对当前 diff 后定位缺失验证，保留现有实现"),
    "inputs-changed": ("变化范围与旧 checkpoint 的比对", "定位最早受影响阶段，保留仍匹配的回执"),
    "external-effect-unknown": ("原操作 ID 对应的可信回执", "按原操作 ID 和目标身份对账，结果未知时禁止重放"),
}


def render(plan: dict, state: Optional[dict] = None, observation: Optional[str] = None) -> str:
    heading = "Goal 只读恢复摘要：" if state is not None else "Goal 草案（未启动、未修改既有目标）："
    lines = [heading, plan["objective"],
             "完整原合同：" + plan["original_goal_ref"],
             "约束：" + "；".join(plan["constraints"]),
             "当前批次：" + plan["batch"]["id"], "退出条件：" + plan["batch"]["done_when"],
             "范围：" + "；".join(plan["batch"]["scope"]),
             ("预算提案：{} tokens；未设置原生预算。".format(plan["budget_proposal"]["tokens"])
              if plan["budget_proposal"]["tokens"] is not None
              else "预算提案：未知（待真实测量）；未设置原生预算。"),
             "停止/重排：同因{}次、非关闭批次{}次；{}".format(
                 plan["batch"]["stop"]["same_failure_limit"],
                 plan["batch"]["stop"]["nonclosing_batch_limit"],
                 plan["batch"]["stop"]["external_trigger"]),
             "重规划效果核验：" + plan["batch"]["replan_effect"],
             "阶段仅使用定向/里程碑验证；整体完成才运行 final。",
             "原目标全部验收保留；子项关闭不等于父目标完成，不重建或清零既有 Goal。"]
    if state is not None:
        items = {item["id"]: item for item in plan["deliverables"]}
        batch_items = [items[key] for key in plan["batch"]["deliverables"]]
        if observation is not None:
            missing, action = RESUME_OBSERVATIONS[observation]
            if observation == "approved":
                if state["blockers"]:
                    missing, action = "阻塞解除证据", "核对当前阻塞引用"
                elif all(item["status"] == "closed" for item in batch_items):
                    missing, action = "批次关闭证据", "核对原批次收口记录"
                elif not any(item["status"] in ("ready", "open") for item in batch_items):
                    missing, action = "批次阻塞解除证据", "核对原批次阻塞及依赖"
            lines += [f"当前阶段：{state['milestone']}（{observation}）",
                      f"待核证据：{missing}", f"只读下一步：{action}"]
        lines += ["以下仅展示输入记录；证据内容未验真，不执行验证、重试或下一批次。",
                  "read_only=true; runtime_authority=false; completion_allowed=false; evidence_contents_verified=false",
                  "原批次条目（状态不代表执行许可）："]
        for item in batch_items:
            dependencies = [f"{dep} [{items[dep]['status']}]" for dep in item["depends_on"]]
            unresolved = [dep for dep in item["depends_on"] if items[dep]["status"] != "closed"]
            lines += [f"{item['id']} [{item['status']}]：{item['outcome']}",
                      "  原验收：" + ", ".join(item["parents"]),
                      "  依赖：" + (", ".join(dependencies) or "无"),
                      "  未关闭依赖：" + (", ".join(unresolved) or "无"),
                      "  证据引用：" + (", ".join(item["evidence"]) or "无"),
                      "  验证入口（未执行）：" + "；".join(item["verify"])]
        lines.append("当前状态（引用按需回读）：")
        for field in ("goal_ref", "milestone", "blockers", "evidence_refs", "work_in_progress",
                      "next_actions", "history_refs"):
            if field in state:
                value = state[field]
                rendered = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
                lines.append(field + ": " + rendered)
    else:
        wanted = set(plan["batch"]["deliverables"])
        for item in plan["deliverables"]:
            if item["id"] in wanted:
                lines += [item["id"] + "：" + item["outcome"], *item["verify"]]
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "render", "resume"))
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--state", type=Path)
    parser.add_argument("--observation", choices=RESUME_OBSERVATIONS,
                        help="explicit host observation for read-only resume navigation")
    args = parser.parse_args(argv)
    if args.observation is not None and args.action != "resume":
        parser.error("--observation is only available for resume")
    try:
        if args.action == "resume" and args.state is None:
            raise ValueError("resume requires --state")
        plan, plan_raw = _load_document(args.plan, MAX_PLAN_BYTES)
        state = load(args.state, MAX_STATE_BYTES) if args.state else None
        # Only the read-only resume action may show an inactive original batch.
        # All evidence, dependency, state and input checks remain shared.
        result = _check(plan, state, for_resume=True) if args.action == "resume" else check(plan, state)
        result["plan_sha256"] = hashlib.sha256(plan_raw).hexdigest()
        if args.action == "check" or result["status"] == "fail":
            print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
        else:
            output = render(plan, state, args.observation)
            if len(output.encode("utf-8")) + 1 > MAX_STATE_BYTES:
                raise ValueError("rendered frontier exceeds byte limit; shorten current batch without dropping original criteria")
            print(output)
        return 1 if result["status"] == "fail" else 0
    except (OSError, ValueError, UnicodeError) as exc:
        print(json.dumps({"status": "fail", "read_only": True, "error": str(exc)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
