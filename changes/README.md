# Legacy Changes Compatibility Notice

此目录不是当前变更工件的写入位置。canonical workspace 已统一为：

- 活跃变更：`docs/changes/<change-id>/`
- 归档变更：`docs/changes/archive/<YYYYMMDD-change-id>/`
- 合同检查：`scripts/check-change-governance.sh`
- 状态机入口为 `scripts/devkit.sh change`，提供 `propose`、`apply`、`verify`、`review` 和 `archive`。

请勿在根 `changes/` 下创建新的 `request_analysis/`、`coding/`、`ci_result/` 等平行结构。它们来自 2026-05 的早期 Harness 分析，已被当前 proposal/design/tasks/checklist/negative-results/verify/review 工件取代。

## 迁移命令

```bash
bash scripts/devkit.sh change propose --change <change-id> --title "说明" --owner <owner>
bash scripts/devkit.sh change apply --change <change-id>
bash scripts/devkit.sh change verify --change <change-id>
bash scripts/devkit.sh change review --change <change-id> --result pass --blockers 0 --majors 0 --minors 0
bash scripts/devkit.sh change archive --change <change-id>
```

旧 `scripts/quality-gates.sh` 已不存在，**不可再作为可运行的兼容入口**。需要校验变更工件时直接调用 `bash scripts/check-change-governance.sh`；本目录中的旧模板仅作历史参考，不作为新 change 工作区。

完整工件要求见 [`docs/changes/README.md`](../docs/changes/README.md)，Harness 决策见 [`docs/harness-engineering-analysis.md`](../docs/harness-engineering-analysis.md)。
