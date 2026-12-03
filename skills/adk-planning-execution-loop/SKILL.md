---
name: adk-planning-execution-loop
description: "用于执行或恢复已批准的多阶段计划，交付改动及验证证据；不用于只给计划、仅查询进度或生成 Goal 合同。"
version: 1.4.9
last_updated: 2026-12-02
triggers:
  - "执行计划"
  - "按现有计划继续执行"
  - "分阶段执行"
  - "恢复执行已批准任务"
  - "失败阶段回退"
non_triggers:
  - "只要计划不要执行"
  - "仅查询CI状态"
  - "仅查看进度"
  - "生成Goal合同"
  - "单文件低风险修改"
inputs:
  - 已批准计划、当前 Goal 状态、权限、验证命令和停止条件
outputs:
  - 实际交付及证据、最小检查点、收敛或阻塞回执
constraints:
  - 原验收及权限不自动扩大，完成声明需独立验证
  - 不自行调整宿主预算或制造进展证据
---

# 长任务分阶段执行

## Goal
按既有 Goal/计划连续交付**真实通过验收的子项**，而不是反复计划、总结或轮询；ADK Skill 只提供方法，Goal 权威和执行许可归宿主/Execution Policy。

## Workflow
1. **恢复**：先读唯一 current-state、原验收 ID、当前 diff（含未提交修改）、最后真实 checkpoint/验证回执和最多 3 个下一动作。按[恢复分支](references/long-task-recovery.md#恢复分支)区分仅补验证、变化重验与外部动作对账。
2. **选择**：按共同验收、依赖和风险划批，确认共享写集不冲突，明确批末验证和提前检查。
3. **预检**：优先使用宿主的真实事件/状态指纹；CI pending、无新证据、已成功的同状态工具/验证交给确定性执行器，不重新调用模型。同 Goal/阶段无实质变化不重复推理；高风险、缺失或来源不可信时回读原文并审核。
4. **执行（inline fast path）**：默认连续完成同验收、可逆且互不阻塞的改动，批末按冻结 diff 合跑定向验证与独审。根因未知先复现。后续依赖当前结果、共享契约/权限/发布边界变化、风险升级或意外失败时提前检查。全量回归按原集成门禁执行，原 Goal 完成才跑 final。
   - 计划与实测分歧时记录 `planned / observed / ruling / evidence / rollback`。涉及扩大权限或改变原验收时先复核审批。
5. **检查点**：只保存当前验收、`logical_task_open`、实质变化、新证据 raw_ref、未解阻塞、来源 SHA 和下一动作。默认 ≤8 KiB、最多 3 个下一动作；长日志和旧对话外部可回读，不反复注入模型。
6. **收敛**：相同失败两次先修正假设；`design-change` 或连续两轮新 blocker/major finding class 须 replan；无有效进展、预算 stop 或真实 blocker 时 replan/split/blocked。不能靠心跳、重复证据、改编号或提预算清零，须改变依赖/范围/验收/验证路径并核效果。
7. **验收**：核对原验收、证据、未关闭项和独立验证；checkpoint 不关闭父 Goal、不授予 commit/apply/release。外部写入未知时按原操作 ID 对账，禁止重放。

## Commands
验证 ADK 源路径后，按阶段使用。导出包通常没有源码 helper；此时以宿主的可信状态和现有目标项目验证入口核查，缺当前证据记 `not-tested`。恢复参考不可读时，按入口中的三个分支先做只读对账。
```bash
bash scripts/devkit.sh goal state-check --state <current.json> --summary-json
bash scripts/devkit.sh change verify --change <change-id>
```

## Failure Handling
只读 CI 状态/heartbeat 无变化就停止本轮推理；外部事件只用作 `context/evidence`，不凭事件授予权限。来源不可信或无执行权限时 `hand-back`，用量/结果未知必须标记 `UNKNOWN`；独立 READY 项可继续。安全、资源冲突、事故恢复和 attestation 细节按需读 [长任务恢复与安全边界](references/long-task-recovery.md)。

## Quality Gate
每个关闭项都有真实验证；规划/研究/原型不得擅自实施。来源事件不能代替审批，摘要不能代替原文审核；受控全生命周期审查和 `adk-verification-before-completion` 仍适用。无真实运行时用量不声明 Token 节省；不设每日费用硬限额。
