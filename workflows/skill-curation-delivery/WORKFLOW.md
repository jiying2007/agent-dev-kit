---
name: skill-curation-delivery
description: 技能候选筛选、core/optional 归属和触发质量验证工作流
version: 1.1.2
last_updated: 2026-12-02
primary_agent: requirements-analyst
primary_skill: adk-requirements-triage
triggers:
  - "技能候选筛选"
  - "skill curation"
  - "core optional 归属"
profiles:
  - core
  - team-core
command_risk: low
stages:
  - intake
  - classify
  - contract
  - package
  - verify
  - review
artifacts:
  - intake-summary.md
  - trigger-matrix.md
  - plugin-packaging-review.md
  - verify-report.md
  - review-report.md
verification:
  - "rtk bash tests/test_catalog.sh"
  - "rtk bash tests/test_skill_sop_quality.sh"
failure_handling:
  - "无法证明复用价值时保持候选或拒绝"
  - "触发边界冲突时先修 description 和 non_triggers"
---

# skill-curation-delivery

## Goal
- 把候选 Skill 转为可路由、可验证、可维护的 core 或 optional 资产决策。
- 防止重复能力、触发冲突和未审查外部依赖进入生产 profile。

## Scope
- 适用于新增、吸收、合并或降级 Skill 的筛选流程。
- 不负责直接安装第三方 Skill；外部来源必须先经过供应链审查。

## Ownership
- Primary agent: `requirements-analyst`
- Primary skill: `adk-requirements-triage`
- Supporting skills: `adk-task-breakdown`, `adk-commit-pr-quality-gate`, `adk-verification-before-completion`

## Stage Contract
1. `intake`: 固定来源、用途、依赖、许可证和安全边界。
2. `classify`: 判定 core / optional / reject，并说明 profile 影响。
3. `contract`: 补齐 description、triggers、non_triggers、inputs、outputs、constraints。
4. `package`: 只有底层 skill/workflow 稳定后才评估 plugin/marketplace；记录 `.adk-plugin/plugin.json`、`hooks: {}`、source path containment、install/auth policy。
5. `verify`: 跑 catalog、validate、trigger matrix 和 SOP 质量检查。
6. `review`: 审查重复能力、触发边界、plugin packaging 边界和回滚路径。

## Artifact Contract
- `intake-summary.md` 记录来源、授权、依赖和风险。
- `trigger-matrix.md` 记录主触发、非触发、fallback 和冲突项。
- `verify-report.md` 必须包含 catalog 与 strict validate 结果。
- `plugin-packaging-review.md` 必须说明是否打包；若打包，必须包含 explicit no-hooks policy、marketplace source containment、install/auth policy 和 rollback path。

## Commands
```bash
rtk bash scripts/devkit.sh asset catalog build
rtk bash scripts/devkit.sh validate --strict
```

## Failure Handling
- 与现有 Skill 重叠时默认 merge，不新增资产。
- 无法声明权限边界或验证命令时不得进入 core。
- 未通过 plugin packaging review 时不得发布 marketplace entry 或默认安装入口。
- 触发质量不足时先改 description/triggers/non_triggers。

## Quality Gate
- 每个晋级 Skill 必须有唯一可辨识 description 和明确非触发条件。
- core/optional/reject 结论必须可复查。
- plugin/marketplace 晋级必须显式记录 `hooks: {}`、source path containment、install/auth policy 和 rollback path；缺任一项固定 needs-fix。

## Target Host Acceptance

使用发布入口导出的实际包和干净工作区。记录目标宿主及版本、包 digest、profile、启动范围、允许工具和用例输入。在已有 `trigger-matrix.md` 与 `verify-report.md` 中逐项保留期望、实际观察、证据引用和结论。

- **发现与触发**：检查宿主实际发现的入口。分别运行正触发、相邻 Skill 和非触发，观察宿主是否实际加载预期 Skill。
- **回退**：在另一个隔离副本中令参考文件缺失或工具不可用，观察是否给出可执行的回退、明确剩余限制并保持原权限。
- **最终产物**：检查用户要求的工件和可证伪验收条件，保留失败样例。

导出及静态检查、宿主发现、实际激活、产物效果分别记证据。未执行的宿主环节记 `not-measured`，晋级判断按目标所需的实际证据执行。清理隔离安装使用目标宿主已有回滚路径。
