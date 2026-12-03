# 联合候选验证结果

两批输入基于 `dba59fe345395464a2d04dac1facc459ce319b1f`，路径互斥，原工作树保留。联合受测快照的复合 SHA-256 为 `162bdcfb200a967558516857111fc1a0d391da9b29b15116c564638f49678b6d`，覆盖 HEAD、相对 HEAD 的 binary diff、未跟踪文件的名称、权限与字节。本报告在验证结束后生成。

| 验收 | 结果 |
|---|---|
| ACC-001 联合快照 | CPython 3.12.13 隔离容器通过 strict validate、release check、Ruff、ShellCheck 和完整功能回归 102/102。Claude Code 与 OpenCode 各导出 5 个 Agent、30 个 Skill。wheel 重建和换路径重建字节一致。 |
| ACC-002 恢复 | 公开 `goal resume` 覆盖缺验证、已变输入及未知操作。真实未提交 Git diff、已有回执和原操作 ID 保持一致，命令记录未执行。 |
| ACC-003 交接 | 拒绝改提案后沿用旧 verify、拒绝替换回旧报告，已评审提案改变时拒绝归档。隔离演练仅重跑变化的 VERIFY-002 域检查，保留 VERIFY-001 回执及原负结果，再走常规 verify/review 通过。独立复核无 Blocker 或 Major。 |
| ACC-004 宿主 | Claude Code 2.1.319 实际导出包离线显式加载通过。只查状态未带入计划 Skill 正文，移除恢复参考后执行入口仍可加载。真实模型自动触发、回退效果、产物及 Token 收益记为 `not-measured`。[A/B 设计](ab-plan.md) |

首轮 102/102，729.151 秒，严格性能门禁超出 600 秒。该轮 60 秒平均 I/O 压力从 0.55% 升到 68.3%。同一源码和镜像复跑 102/102，502.742 秒，严格门禁通过。

| 证据 | SHA-256 |
|---|---|
| 首轮计时 | `113ec500225e7530cdd32bdb800fed195a651d9dca7f99d1b0e252119990c915` |
| 复跑计时 | `6200e9acbf2398cfb79a5967cec8e04940044830f97d931d3b1092116d985c4e` |
| Claude Code 导出清单 | `c5dbf14ba63a7640357eecb90de9275b686e50166dbc8633244a87a9a1ad15db` |
| OpenCode 导出清单 | `cbd111edc37af34c2f0e5effba96bf275d47b0716f4dbc575a467a2bef9641c4` |
| 可复现构建 wheel | `c45e63685566fc33d1fcec9235a59d8a954f5dcdf2544109d3846d8ae4e84631` |
| Claude Code 宿主探针 | `c46b4df0793f179e04a93126ed1ae8fb0be367b8f4fa76de8fafc9b682177bbf` |
| 交接受影响的域检查 | `1ddcf24437e261537d32f80d482871f01c02b04b7edcc14652734cd5822b389d` |
| 交接保留的域回执 | `53371399fe00467df36e176e51ec4058d224d9a3346aa42eadd46fd182435b55` |

提案校验提供单写者 Workflow 的版本衔接。提案 SHA-256 覆盖整个文件，任何字节修改都会重新触发 Workflow 门禁。
