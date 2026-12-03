# 改善 ADK 的任务恢复与 Skill 使用

## Canonical Change Contract

| 需求 | Delta | 影响面 | 验收与反例 | 任务 | 验证 |
|---|---|---|---|---|---|
| REQ-001 | MODIFIED | 修复 Workflow、长任务 Skill | ACC-001 对当前工作树恢复，外部状态未知时追溯原 ID | TASK-001 | VERIFY-001 导出恢复参考、只读 CLI 的恢复分支 |
| REQ-002 | MODIFIED | 两个计划类 Skill 的导出入口和路由 | ACC-002 进度查询不选计划或执行 | TASK-001 | VERIFY-002 触发矩阵与同包导出 |
| REQ-003 | MODIFIED | 功能交付 Workflow | ACC-003 缺验收对应证据时退回上游，沿受影响的交接重验 | TASK-002 | VERIFY-003 Workflow IR、现有变更工件端到端回归 |
| REQ-004 | MODIFIED | Skill 晋级 Workflow | ACC-004 导出或原生加载证据不能放行未测的自动触发与产物 | TASK-002 | VERIFY-004 导出检查和 Claude Code 离线观测 |
| REQ-005 | ADDED | `goal resume --observation` | ACC-005 阻塞、已关闭和 CI 待完成有不同提示，输入文件保持原样 | TASK-003 | VERIFY-005 公开 CLI 正反例 |

具体风险、撤回路径和证据覆盖见 [实现设计](design.md) 与 [实施与验证](tasks.md)。
