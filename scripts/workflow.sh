#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

usage() {
  cat <<USAGE
Usage:
  ./scripts/workflow.sh <propose|apply|verify|review|archive> [options]

Options:
  --change <change-id>   # kebab-case
  --title <title>        # propose 必填
  --result <pass|needs-fix>   # review 必填
  --blockers <n>         # review 可选，默认 0
  --majors <n>           # review 可选，默认 0
  --minors <n>           # review 可选，默认 0
  --owner <owner>
  --review-evidence <path> # canonical review-evidence.json for delegated review
  --root <change-root>   # 默认 docs/changes
  --notes <text>
  --force                # archive 时忽略状态校验（高风险）
  -h, --help

Examples:
  ./scripts/workflow.sh propose --change modbus-tcp --title "接入 Modbus TCP"
  ./scripts/workflow.sh verify --change modbus-tcp
  ./scripts/workflow.sh review --change modbus-tcp --result pass --blockers 0 --majors 0 --minors 1
USAGE
}

if [[ $# -lt 1 ]]; then
  usage
  exit 1
fi

ACTION="$1"
shift

CHANGE_ID=""
TITLE=""
OWNER="${USER:-unknown}"
CHANGE_ROOT="$ROOT_DIR/docs/changes"
NOTES=""
FORCE=0
RESULT=""
BLOCKERS=0
MAJORS=0
MINORS=0
REVIEW_EVIDENCE=""
DELEGATED_REVIEWER_ID=""
DELEGATED_RECORD_SHA256=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --change)
      CHANGE_ID="$2"
      shift 2
      ;;
    --title)
      TITLE="$2"
      shift 2
      ;;
    --result)
      RESULT="$2"
      shift 2
      ;;
    --blockers)
      BLOCKERS="$2"
      shift 2
      ;;
    --majors)
      MAJORS="$2"
      shift 2
      ;;
    --minors)
      MINORS="$2"
      shift 2
      ;;
    --owner)
      OWNER="$2"
      shift 2
      ;;
    --review-evidence)
      [[ $# -ge 2 && -n "$2" ]] || { echo "[FAIL] --review-evidence requires a path" >&2; exit 1; }
      REVIEW_EVIDENCE="$2"
      shift 2
      ;;
    --root)
      CHANGE_ROOT="$2"
      shift 2
      ;;
    --notes)
      NOTES="$2"
      shift 2
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "[FAIL] Unknown argument: $1" >&2
      usage
      exit 1
      ;;
  esac
done

ensure_change_id() {
  [[ -n "$CHANGE_ID" ]] || {
    echo "[FAIL] --change is required" >&2
    exit 1
  }

  [[ "$CHANGE_ID" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || {
    echo "[FAIL] --change must be kebab-case" >&2
    exit 1
  }
}

ensure_non_negative_int() {
  local value="$1"
  local key="$2"
  [[ "$value" =~ ^[0-9]+$ ]] || {
    echo "[FAIL] $key must be a non-negative integer: $value" >&2
    exit 1
  }
}

current_stage() {
  local change_dir="$1"
  awk '/^stage:/ {print $2; exit}' "$change_dir/state.yaml" 2>/dev/null || true
}

require_stage() {
  local change_dir="$1"
  local expected="$2"
  local action="$3"
  local stage
  stage="$(current_stage "$change_dir")"
  [[ "$stage" == "$expected" ]] || {
    echo "[FAIL] $action requires stage '$expected', current: ${stage:-unknown}" >&2
    exit 1
  }
}

write_state() {
  local change_dir="$1"
  local stage="$2"
  local proposal_digest="${3:-}"
  local input_binding="${4:-}"

  {
    echo "stage: $stage"
    echo "owner: $OWNER"
    echo "updated_at: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    if [[ -n "$proposal_digest" ]]; then
      echo "verified_proposal_sha256: $proposal_digest"
    fi
    if [[ -n "$input_binding" ]]; then
      echo "verified_inputs: $input_binding"
    fi
    if [[ -n "$NOTES" ]]; then
      echo "notes: $NOTES"
    fi
  } > "$change_dir/state.yaml"

  printf '%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$stage" "$OWNER" >> "$change_dir/history.log"
}

proposal_sha256() {
  local proposal="$1/proposal.md" digest size
  [[ -f "$proposal" && ! -L "$proposal" ]] || return 1
  size="$(stat -c '%s' -- "$proposal")" || return 1
  [[ "$size" =~ ^[0-9]{1,6}$ ]] && (( size <= 256000 )) || return 1
  digest="$(sha256sum < "$proposal")" || return 1
  printf '%s\n' "${digest%% *}"
}

verification_inputs() {
  local change_dir="$1" root
  shift
  [[ -e "$change_dir/verification-inputs.json" || -L "$change_dir/verification-inputs.json" ]] || return 0
  root="$(git -C "$change_dir" rev-parse --show-toplevel 2>/dev/null)" || root="$change_dir"
  PYTHONPATH="$ROOT_DIR/src${PYTHONPATH:+:$PYTHONPATH}" "${ADK_PYTHON_BIN:-python3}" \
    -m agent_dev_kit.workflow_verification "$change_dir" "$root" "$@"
}

require_verified_inputs() {
  local change_dir="$1" state_binding report_binding="" current expected changed
  state_binding="$(awk '/^verified_inputs:/ {print}' "$change_dir/state.yaml")" || return 1
  if [[ -f "$change_dir/verify-report.md" ]]; then
    report_binding="$(awk '/^- verified_inputs:/ {print}' "$change_dir/verify-report.md")" || return 1
  fi
  expected="${state_binding#verified_inputs: }"
  if current="$(verification_inputs "$change_dir")"; then
    if [[ -z "$expected" && -z "$report_binding" && -z "$current" ]]; then
      return 0
    fi
    if [[ -n "$expected" && "$report_binding" == "- verified_inputs: $expected" && "$current" == "$expected" ]]; then
      printf '%s\n' "$current"
      return 0
    fi
    if [[ -n "$expected" && -n "$current" && "$report_binding" == "- verified_inputs: $expected" ]]; then
      changed="$(verification_inputs "$change_dir" --previous "$expected")" || changed=""
      [[ -z "$changed" ]] || echo "[FAIL] verification inputs changed: $changed" >&2
    fi
  fi
  echo "[FAIL] verification input binding differs; run verify again" >&2
  write_state "$change_dir" "verify-failed"
  return 1
}

require_verified_proposal() {
  local change_dir="$1" state_binding report_binding="" expected actual
  state_binding="$(awk '/^verified_proposal_sha256:/ {print}' "$change_dir/state.yaml")" || return 1
  if [[ -f "$change_dir/verify-report.md" ]]; then
    report_binding="$(awk '/^- verified_proposal_sha256:/ {print}' "$change_dir/verify-report.md")" || return 1
  fi
  # Compatibility with states and reports written before proposal binding.
  [[ -n "$state_binding" || -n "$report_binding" ]] || return 0
  expected="${state_binding#verified_proposal_sha256: }"
  if [[ ! "$expected" =~ ^[0-9a-f]{64}$ || "$report_binding" != "- verified_proposal_sha256: $expected" ]] ||
      ! actual="$(proposal_sha256 "$change_dir")" || [[ "$actual" != "$expected" ]]; then
    echo "[FAIL] proposal or verification report differs from the verified binding; run verify again" >&2
    write_state "$change_dir" "verify-failed"
    return 1
  fi
  printf '%s\n' "$expected"
}

confirm_verified_stage() {
  local change_dir="$1" stage="$2" proposal_digest="$3" action="$4" input_binding="$5" observed inputs
  require_stage "$change_dir" "$stage" "$action"
  observed="$(require_verified_proposal "$change_dir")" || return 1
  inputs="$(require_verified_inputs "$change_dir")" || return 1
  require_stage "$change_dir" "$stage" "$action"
  if [[ "$observed" != "$proposal_digest" || "$inputs" != "$input_binding" ]]; then
    echo "[FAIL] verified proposal changed during $action; retry on the current state" >&2
    return 1
  fi
}

run_verify_checks() {
  bash "$ROOT_DIR/scripts/devkit.sh" validate --strict &&
    "$ROOT_DIR/scripts/check-format.sh"
}

artifact_field_value() {
  local change_dir="$1"
  local artifact="$2"
  local field="$3"

  awk -v artifact="${artifact}" -v field="${field}" '
    $0 ~ "^[[]artifact:" artifact "[]]" {in_block=1; next}
    in_block && $0 ~ "^[[]artifact:" {in_block=0}
    in_block && $0 ~ "^" field ":" {
      value=$0
      sub("^" field ":[ ]*", "", value)
      gsub(/^"|"$/, "", value)
      print value
      exit
    }
  ' "$change_dir"/*.md 2>/dev/null || true
}

validate_artifact_consistency() {
  local change_dir="$1"
  local result="$2"
  local review_status review_verdict test_status
  local review_status_up review_verdict_norm test_status_up

  if ! rg -q '\[artifact:(ReviewReport|TestReport)\]' "$change_dir"/*.md 2>/dev/null; then
    return 0
  fi

  review_status="$(artifact_field_value "$change_dir" "ReviewReport" "status")"
  review_verdict="$(artifact_field_value "$change_dir" "ReviewReport" "verdict")"
  test_status="$(artifact_field_value "$change_dir" "TestReport" "status")"

  if [[ -z "$review_status" || -z "$test_status" ]]; then
    echo "[FAIL] artifact blocks detected but status fields are incomplete (ReviewReport/TestReport)" >&2
    return 1
  fi

  review_status_up="$(printf "%s" "$review_status" | tr '[:lower:]' '[:upper:]')"
  test_status_up="$(printf "%s" "$test_status" | tr '[:lower:]' '[:upper:]')"
  review_verdict_norm="$(printf "%s" "$review_verdict" | tr '[:upper:]' '[:lower:]')"

  if [[ "$result" == "pass" ]]; then
    if [[ "$review_status_up" != "PASS" || "$test_status_up" != "PASS" ]]; then
      echo "[FAIL] review result pass requires artifact ReviewReport/TestReport status both PASS" >&2
      return 1
    fi
    if [[ -n "$review_verdict_norm" && "$review_verdict_norm" != "pass" ]]; then
      echo "[FAIL] review result pass conflicts with artifact ReviewReport verdict=${review_verdict}" >&2
      return 1
    fi
    return 0
  fi

  if [[ "$review_status_up" == "PASS" && "$test_status_up" == "PASS" && "$review_verdict_norm" == "pass" ]]; then
    echo "[FAIL] review result needs-fix conflicts with artifact PASS/PASS verdict=pass" >&2
    return 1
  fi

  return 0
}

validate_change_artifacts() {
  local change_dir="$1"
  bash "$ROOT_DIR/scripts/check-change-governance.sh" "$change_dir"
}

propose() {
  ensure_change_id
  [[ -n "$TITLE" ]] || {
    echo "[FAIL] --title is required for propose" >&2
    exit 1
  }

  local change_dir="$CHANGE_ROOT/$CHANGE_ID"
  if [[ -e "$change_dir" ]]; then
    echo "[FAIL] change already exists: $change_dir" >&2
    exit 1
  fi

  mkdir -p "$change_dir"

  cat > "$change_dir/proposal.md" <<PROPOSAL
# 变更提案：$CHANGE_ID

## 背景
- 说明当前问题、上下文和触发信号。

## 问题陈述（单问题）
- 本变更只解决一个明确问题：
- 触发证据（日志/复现/反馈）：

## 目标
- $TITLE

## 非目标
- 不在本次变更范围内的事项。

## 上下文充分性检查
- [ ] 已明确输入/输出与接口契约
- [ ] 已识别关键风险（并发/边界/性能/兼容）
- [ ] 已明确验证命令与通过标准
- [ ] 若信息不足，已列出补充收集计划

## Core/Optional 边界检查
- [ ] 属于通用核心能力（core）
- [ ] 属于场景化能力（optional）
- 归属结论与理由：

## 变更重复性检查
- 已检索是否存在相同 change-id/同类方案：
- 若有历史方案，本次差异与必要性：

## Breaking Change 检查
- [ ] 否：不涉及兼容性破坏
- [ ] 是：涉及兼容性破坏（必须补充迁移与回退计划）

## Spec 链路检查
- requirements 基线：
- design 决策：
- tasks 追溯关系：

## Canonical Change Contract

ADK change workspace 是唯一权威变更契约。每一行必须把需求、变更语义、验收、任务、验证与证据目标连成闭环；Operation 仅允许 \`ADDED\` / \`MODIFIED\` / \`REMOVED\`。

| Requirement ID | Requirement | Operation | Target | Affected Surface | Acceptance ID | Acceptance Criterion | Task ID | Verification ID | Evidence Target |
|---|---|---|---|---|---|---|---|---|---|
| REQ-001 | TBD requirement | MODIFIED | TBD target | TBD surface | ACC-001 | TBD acceptance criterion | TASK-001 | VERIFY-001 | Evidence Index |

## 安装范围与依赖边界
- 安装范围（global-ready/project-bound）：
- 依赖边界（脚本/数据/上下文）：

## Prompt 回归证据计划
- before/after 对比输入：
- 失败样例保留方式：

## 收敛模式与退出条件
- 当前模式（diagnosis/repro/planning/execution）：
- 退出条件（进入执行/收敛）：

## 备选方案与取舍
- 方案 A：
- 方案 B：
- 选型理由：

## 风险与回退
- 识别主要风险，给出回退策略。
PROPOSAL

  cat > "$change_dir/design.md" <<DESIGN
# 设计说明：$CHANGE_ID

## 架构影响
- 模块边界与接口变化。

## 数据与配置影响
- 配置项、数据结构、兼容性说明。

## 兼容性与迁移方案
- 升级路径、灰度策略、回滚触发条件。

## 验证策略
- 需要执行的测试与验证命令。
DESIGN

  cat > "$change_dir/tasks.md" <<TASKS
# 执行任务：$CHANGE_ID

- [ ] 需求确认与边界冻结
- [ ] TASK-001: TBD implementation task
- [ ] 本地验证（lint/test/build/smoke）
- [ ] 代码评审与分级闭环（blocker/major/minor）
- [ ] 文档同步与收尾

## Ownership 与并行冲突检查
- 写入范围（scope_write）：
- 读取范围（scope_read）：
- 是否与其他任务冲突（同文件/同 contract/同配置）：

## 轻量工件与收敛结论
- 需求梳理工件：
- task checklist 工件：
- 执行反馈/验收记录工件：
- 收敛结论或阻塞说明：
TASKS

  cat > "$change_dir/checklist.md" <<CHECKLIST
# 交付清单：$CHANGE_ID

- [ ] 关键场景覆盖
- [ ] 风险项评估完成
- [ ] 回退方案可执行
- [ ] 验证证据可追溯
- [ ] Evidence Index 命令级字段完整（命令/退出码/结果摘要/证据路径/层级/关联工件）
- [ ] Canonical Change Contract 追溯关系完整
- [ ] 评审结果为 pass（无 blocker/major 未闭环）
- [ ] Prompt before/after 对比证据
- [ ] Skill Intake 归属与安装范围结论
- [ ] 收敛结论或阻塞说明
CHECKLIST

  cat > "$change_dir/negative-results.md" <<NEGATIVE
# 负结果记录：$CHANGE_ID

## 已验证的负结果
| 时间 | 假设/方案 | 验证方法 | 结果 | 不采用原因 |
|---|---|---|---|---|

## Evidence Index（命令级）
| Command | Exit Code | Result Summary | Evidence Path | Layer | Related Artifact |
|---|---|---|---|---|---|
NEGATIVE

  write_state "$change_dir" "proposed"
  echo "[OK] proposed: $change_dir"
}

apply_change() {
  ensure_change_id
  local change_dir="$CHANGE_ROOT/$CHANGE_ID"
  [[ -d "$change_dir" ]] || {
    echo "[FAIL] change not found: $change_dir" >&2
    exit 1
  }
  require_stage "$change_dir" "proposed" "apply"

  write_state "$change_dir" "applied"
  echo "[OK] applied: $change_dir"
}

verify_change() {
  ensure_change_id
  local change_dir="$CHANGE_ROOT/$CHANGE_ID"
  [[ -d "$change_dir" ]] || {
    echo "[FAIL] change not found: $change_dir" >&2
    exit 1
  }
  local stage
  stage="$(current_stage "$change_dir")"
  case "$stage" in
    applied|verify-failed)
      ;;
    *)
      echo "[FAIL] verify requires stage 'applied' or retry stage 'verify-failed', current: ${stage:-unknown}" >&2
      exit 1
      ;;
  esac

  local report="$change_dir/verify-report.md" proposal_digest current_digest input_binding current_binding
  if ! proposal_digest="$(proposal_sha256 "$change_dir" 2>/dev/null)"; then
    write_state "$change_dir" "verify-failed"
    echo "[FAIL] proposal must be a bounded regular file" >&2
    return 1
  fi
  if ! input_binding="$(verification_inputs "$change_dir")"; then
    write_state "$change_dir" "verify-failed"
    return 1
  fi
  {
    echo "# 验证报告：$CHANGE_ID"
    echo
    echo "- 时间：$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "- 执行人：$OWNER"
    echo "- 验证命令："
    echo "  - scripts/devkit.sh validate --strict"
    echo "  - scripts/check-format.sh"
    echo "  - scripts/check-change-governance.sh <change_dir>"
    echo "- 工件检查：proposal/design/tasks/checklist/negative-results"
    echo "- verified_proposal_sha256: $proposal_digest"
    if [[ -n "$input_binding" ]]; then
      echo "- verified_inputs: $input_binding"
    fi
    echo
    echo "## Verification Traceability"
    while IFS= read -r verification_id; do
      [[ -n "$verification_id" ]] || continue
      echo "- $verification_id: workflow verification gate + Evidence Index"
    done < <(rg -o 'VERIFY-[0-9]{3,}' "$change_dir/proposal.md" | sort -u)
    echo
  } > "$report"

  if validate_change_artifacts "$change_dir" >> "$report" 2>&1 &&
      run_verify_checks >> "$report" 2>&1 &&
      current_digest="$(proposal_sha256 "$change_dir")" && [[ "$proposal_digest" == "$current_digest" ]] &&
      current_binding="$(verification_inputs "$change_dir")" && [[ "$input_binding" == "$current_binding" ]]; then
    write_state "$change_dir" "verified" "$proposal_digest" "$input_binding"
    echo "[OK] verified: $change_dir"
    echo "[INFO] report: $report"
  else
    write_state "$change_dir" "verify-failed"
    echo "[FAIL] verify failed, see report: $report" >&2
    exit 1
  fi
}

validate_delegated_review() {
  local change_dir="$1"
  local repository_root
  repository_root="$(git -C "$change_dir" rev-parse --show-toplevel 2>/dev/null || true)"
  # A standalone external change workspace does not inherit this tool's own
  # repository policy. Its state never grants qualification to this repository.
  if [[ -z "$repository_root" ]]; then
    if [[ -z "$REVIEW_EVIDENCE" && ! -e "$change_dir/review-evidence.json" && ! -L "$change_dir/review-evidence.json" ]]; then
      return 0
    fi
    echo "[FAIL] delegated review requires an exact repository workspace" >&2
    return 1
  fi
  local policy="$repository_root/.adk/review-policy.json"
  if [[ ! -e "$policy" && ! -L "$policy" && -z "$REVIEW_EVIDENCE" && ! -e "$change_dir/review-evidence.json" && ! -L "$change_dir/review-evidence.json" ]]; then
    return 0
  fi
  local record="${REVIEW_EVIDENCE:-$change_dir/review-evidence.json}"
  local review_summary
  review_summary="$(PYTHONPATH="$ROOT_DIR/src${PYTHONPATH:+:$PYTHONPATH}" \
    python3 - "$repository_root" "$record" "$change_dir" "$CHANGE_ID" "$OWNER" \
      "$ACTION" "$BLOCKERS" "$MAJORS" "$MINORS" <<'PY'
import sys
from pathlib import Path
from agent_dev_kit.review_evidence import validate_review

root, record, change = map(Path, sys.argv[1:4])
if record.absolute() != (change / "review-evidence.json").absolute():
    raise SystemExit("[FAIL] delegated evidence must be the change's canonical review-evidence.json")
review = validate_review(root, record, expected_subject=sys.argv[4], expected_scope="source-change")
if sys.argv[6] == "review":
    for severity, value in zip(("blocker", "major", "minor"), sys.argv[7:10]):
        actual = sum(item["severity"] == severity and item["disposition"] == "open"
                     for item in review["findings"])
        if int(value) != actual:
            raise SystemExit("[FAIL] CLI finding counts must match validated open findings")
print(review["reviewer"]["id"], review["record_sha256"])
PY
  )" || return 1
  read -r DELEGATED_REVIEWER_ID DELEGATED_RECORD_SHA256 <<< "$review_summary"
  echo "[PASS] delegated source review evidence is valid"
}

review_change() {
  ensure_change_id
  local change_dir="$CHANGE_ROOT/$CHANGE_ID"
  [[ -d "$change_dir" ]] || {
    echo "[FAIL] change not found: $change_dir" >&2
    exit 1
  }
  require_stage "$change_dir" "verified" "review"
  local proposal_digest input_binding
  proposal_digest="$(require_verified_proposal "$change_dir")" || return 1
  input_binding="$(require_verified_inputs "$change_dir")" || return 1

  [[ -n "$RESULT" ]] || {
    echo "[FAIL] --result is required for review" >&2
    exit 1
  }

  case "$RESULT" in
    pass|needs-fix)
      ;;
    *)
      echo "[FAIL] --result must be pass or needs-fix" >&2
      exit 1
      ;;
  esac

  ensure_non_negative_int "$BLOCKERS" "--blockers"
  ensure_non_negative_int "$MAJORS" "--majors"
  ensure_non_negative_int "$MINORS" "--minors"

  # Validate a positive delegated verdict before overwriting any report/state.
  if [[ "$RESULT" == "pass" ]]; then
    validate_delegated_review "$change_dir" || return 1
  fi

  if ! validate_artifact_consistency "$change_dir" "$RESULT"; then
    write_state "$change_dir" "review-failed"
    exit 1
  fi
  confirm_verified_stage "$change_dir" "verified" "$proposal_digest" "review" "$input_binding" || return 1

  local report="$change_dir/review-report.md"
  {
    echo "# 评审报告：$CHANGE_ID"
    echo
    echo "- 时间：$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "- 执行人：$OWNER"
    echo "- 结果：$RESULT"
    echo "- 分级统计：blocker=$BLOCKERS major=$MAJORS minor=$MINORS"
    if [[ -n "$DELEGATED_RECORD_SHA256" ]]; then
      echo "- Delegated review evidence: review-evidence.json"
      echo "- Reviewer Kind: ai; authority: owner-delegated; not human approval"
      echo "- Reviewer Identity: $DELEGATED_REVIEWER_ID"
      echo "- Spec Verdict / Quality Verdict: see validated review-evidence.json"
      echo "- Source, findings, evidence and limitations: review-evidence.json + review-findings.md"
    fi
    echo
    echo "## 必改项（blocker/major）"
    if [[ "$BLOCKERS" -eq 0 && "$MAJORS" -eq 0 ]]; then
      echo "- 无未闭环 blocker/major。"
    else
      echo "- blocker=$BLOCKERS，major=$MAJORS；需在后续评审记录中逐项闭环。"
    fi
    echo
    echo "## 可延期项（minor）"
    if [[ "$MINORS" -eq 0 ]]; then
      echo "- 无可延期 minor。"
    else
      echo "- minor=$MINORS；允许延期但需保留 owner 与后续跟踪。"
    fi
    echo
    echo "## 问题真实性与证据"
    echo "- 问题是否可复现："
    echo "- 证据链接（日志/命令/报告）："
    echo
    echo "## Core/Optional 归属复核"
    echo "- 归属：core/optional"
    echo "- 复核结论与依据："
  } > "$report"

  if [[ "$RESULT" == "pass" ]]; then
    if [[ "$BLOCKERS" -ne 0 || "$MAJORS" -ne 0 ]]; then
      write_state "$change_dir" "review-failed"
      echo "[FAIL] pass review requires blocker=0 and major=0" >&2
      exit 1
    fi

    write_state "$change_dir" "review-passed" "$proposal_digest" "$input_binding"
    echo "[OK] review passed: $change_dir"
    echo "[INFO] report: $report"
    return 0
  fi

  write_state "$change_dir" "review-failed"
  echo "[FAIL] review needs-fix, see report: $report" >&2
  exit 1
}

archive_change() {
  ensure_change_id
  local change_dir="$CHANGE_ROOT/$CHANGE_ID"
  [[ -d "$change_dir" ]] || {
    echo "[FAIL] change not found: $change_dir" >&2
    exit 1
  }

  local stage
  stage="$(awk '/^stage:/ {print $2; exit}' "$change_dir/state.yaml" 2>/dev/null || true)"
  if [[ "$FORCE" -ne 1 && "$stage" != "review-passed" ]]; then
    echo "[FAIL] change is not review-passed (current: ${stage:-unknown}), use --force to archive" >&2
    exit 1
  fi
  local proposal_digest="" input_binding=""
  if [[ "$stage" == "review-passed" ]]; then
    proposal_digest="$(require_verified_proposal "$change_dir")" || return 1
    input_binding="$(require_verified_inputs "$change_dir")" || return 1
  fi

  # Archived lifecycle state cannot preserve a review invalidated after review.
  validate_delegated_review "$change_dir" || return 1

  local archive_root="$CHANGE_ROOT/archive"
  local archive_dir="$archive_root/$(date +%Y%m%d)-$CHANGE_ID"
  if [[ -e "$archive_dir" || -L "$archive_dir" ]]; then
    echo "[FAIL] archive destination already exists: $archive_dir" >&2
    return 1
  fi

  local source_stage="$stage"
  local repository_head
  local archived_review_verdict="not-verified"
  [[ -z "$DELEGATED_RECORD_SHA256" ]] || archived_review_verdict="pass"
  repository_head="$(git -C "$change_dir" rev-parse HEAD 2>/dev/null || printf 'unavailable')"

  if [[ "$stage" == "review-passed" ]]; then
    confirm_verified_stage "$change_dir" "$stage" "$proposal_digest" "archive" "$input_binding" || return 1
  fi
  write_state "$change_dir" "archived" "$proposal_digest" "$input_binding"
  cat > "$change_dir/provenance.md" <<PROVENANCE
# Change Provenance: $CHANGE_ID

- schema: adk-change-provenance/v1
- authority: ADK Canonical Change Contract
- change_id: $CHANGE_ID
- contract_source: proposal.md#Canonical-Change-Contract
- source_stage: ${source_stage:-unknown}
- final_stage: archived
- archived_at: $(date -u +%Y-%m-%dT%H:%M:%SZ)
- archived_by: $OWNER
- force_archive: $FORCE
- repository_head: $repository_head
- verification_evidence: verify-report.md + negative-results.md#Evidence-Index
- review_evidence: review-report.md
- reviewer_id: ${DELEGATED_REVIEWER_ID:-not-recorded}
- review_verdict: $archived_review_verdict
- review_record_sha256: ${DELEGATED_RECORD_SHA256:-not-recorded}
- promotion_authority: adk-promotion-evidence/v2 (exact-head repository promotion evidence remains separate and authoritative)
PROVENANCE

  mkdir -p "$archive_root"
  mv "$change_dir" "$archive_dir"
  echo "[OK] archived: $archive_dir"
  echo "[INFO] provenance: $archive_dir/provenance.md"
}

case "$ACTION" in
  propose)
    propose
    ;;
  apply)
    apply_change
    ;;
  verify)
    verify_change
    ;;
  review)
    review_change
    ;;
  archive)
    archive_change
    ;;
  *)
    echo "[FAIL] unsupported action: $ACTION" >&2
    usage
    exit 1
    ;;
esac
