# 实施与验证

| 任务 | 验收 | 验证入口 |
|---|---|---|
| TASK-001 更新恢复与计划 Skill | ACC-001、ACC-002 | `test_skill_consumer_usability.py`、触发矩阵及 SOP 检查。 |
| TASK-002 更新交接及宿主晋级 | ACC-003、ACC-004 | `test_workflow_ir.py`、strict validate、目标导出及宿主观测。 |
| TASK-003 更新只读恢复导航 | ACC-005 | `test_goal_authoring.py` 经公开 CLI 验证动作和拒绝路径。 |

在 CPython 3.12 环境运行定向检查、完整回归及性能门禁。宿主评估按实际执行范围记录。
