# Repeated effect comparison

工具副作用与 MCP 的确定性演练入口为 `scripts/devkit.sh eval boundaries --summary-json`。覆盖 proposal/approval 绑定、撤权、过期、stale target、重复 operation、未知结果对账和非独占恢复，以及 transport、audience、redirect/private destination 和 caller/handle 绑定。只生成 test-only 结果，不执行工具、DNS、网络或外部写入；不替代真实授权与集成证据。副作用契约见 `skills/adk-interface-contract-design/references/tool-effect-contract.md`。

委托写入演练使用相同提案、目标状态和执行时间核对发起人与执行器的两份授权。
两份授权都须仍有效，并分别绑定同一提案摘要和目标。拒绝原因标明是哪一方未通过校验。

`scripts/devkit.sh eval boundaries --mcp-evidence <package.json>` 检查调用方提供的本地场景证据。
顶层输入为 `requirements` 和 `observed`，两侧包含相同的 `binary_sha256`、`suite_revision`、
`protocol_version` 和 `role`。前者另含预先冻结的 `required_scenarios` ID 数组，
后者另含 `scenarios` 数组，元素含 `id` 与 `status`（`pass`、`fail`、`error` 或 `not-run`）。
缺测显式输出为 `not-run`。完整通过返回 0，覆盖不完整或场景未通过返回 1，输入无效返回 2。
收据包含冻结需求摘要，调用方应将其与独立保存的需求快照复核。入口只验证提供的观测，
不会执行协议套件、联网或授予运行资格。

```bash
adk eval compare-trials --input campaign.json --output comparison.json --summary-json
```

输入格式为 schemas/effect-trials-v1.schema.json。计划与全部 trial 同文件，每个 trial 的 baseline/candidate 项由已有 Run Evidence 加 plan_ref/controls_ref 组成。使用 UTF-8 canonical JSON（sort_keys、separators=(",",":")）计算 sha256，引用形式为 ref:<digest>；计划引用以完整 plan 对象为输入，控制引用以完整 plan.controls 为输入。

输入文件的每层 JSON 对象必须使用唯一键名，包含 Unicode 转义后相同的键。重复键会作为 invalid 拒绝，不能依赖解析器的后值覆盖规则选择计划或证据。

先在版本控制中冻结计划，再采集全部预期任务和重复运行，不能仅提交成功样本。每条件每 trial 包含相同完整 task_id 集合；run_id 必须全局唯一。唯一允许干预是 plan.bundles 指定的两个资产 bundle，其余摘要身份与控制引用保持固定。模型别名无法证明 revision 时使用 alias-unverified，结果保留统计但结论 inconclusive。

primary_metric 和 guardrails 只能使用原 effect comparator 的方向性指标。至少包含 task-success-rate 与 wrong-skill-rate 护栏。建议先冻结30个任务、每任务3次，再按研究需求和预算设 minimum_tasks/minimum_trials；这不是统计显著性的保证。

退出码0仅代表此 test campaign improved/non-inferior；1为regressed；2为inconclusive/invalid。它们均不产生 release authority。报告中的模型、环境、grader和计划登记时间是调用方声明，未被本工具独立认证；opaque hash提供绑定，不提供真实性背书。

输出 any_trial_succeeded_rate 与 all_trials_succeeded_rate，不能混用。缺成本/结果保留 not-comparable/not-measured；基础设施失败使整体invalid，不删除失败trial再算。可靠性结论应结合代表性、置信区间、硬护栏和真实运行验证，不能只看绿色exit。

测试入口：tests/test_effect_trials.sh。tests/test_effect_trials.py 的 document() 可生成不依赖模型凭证的完整合成示例，仅作为数据格式与比较器回归测试，不是产品效果证据。

## Materialize resumable real-runtime campaign state

For long or paid real-runtime execution, reuse the resumable runtime campaign state machine rather than writing an ad-hoc effect executor:

When the experiment assets are owned by a consumer repository, keep `campaign-contract.json` and its task JSONL under one explicit governed directory and pass that directory with `--campaign-root`. The ADK manifest/runtime implementation still comes from the pinned ADK checkout; only contract/tasks ownership moves to the bounded consumer root. Relative task paths cannot escape that root.

```bash
adk eval campaign run \
  --campaign-root <governed-campaign-root> \
  --contract <campaign-contract.json> \
  --state-dir <state-dir> \
  --execute \
  --approve-budget-usd <owner-approved-budget> \
  --max-new-results 20

# After the selected runtime results are complete:
adk eval campaign materialize-effect \
  --campaign-root <governed-campaign-root> \
  --contract <campaign-contract.json> \
  --state-dir <state-dir> \
  --effect-plan <frozen-effect-plan.json> \
  --runtime claude \
  --output campaign.json
```

The campaign contract may select a non-empty unique subset of `codex` and `claude`; existing Software M5 remains a dual-runtime contract. For paid/long campaigns, `--max-new-results N` writes at most N new result records and returns `status=checkpointed` with the exact remaining count. A checkpoint is successful execution progress only: it always has `certified=false` and `release_authorized=false`. Re-run the same command with `--resume` and the same state directory/artifact until the campaign is complete. The stale checkpoint receipt is removed only after the complete state reaches the existing certification path.

Materialization performs **no provider call**. It validates the frozen campaign plan/result digests, runtime/model identity, task/trial population and observation window, then emits privacy-bounded trace-only Run Evidence into `adk-effect-trials/v1`.

The materialized Run Evidence has no managed Agent Value runtime/field authority. G22 runtime/field receipts, signatures, measurements and owner decisions remain separate governed evidence.
