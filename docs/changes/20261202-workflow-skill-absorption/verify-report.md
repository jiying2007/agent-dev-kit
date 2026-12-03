# 验证报告

基线为 `dba59fe345395464a2d04dac1facc459ce319b1f`。受测快照的复合 SHA-256 为 `e505491c0993bd2ac120faf87cc51a8501a89582855e2924de9f32bb0db9ec90`，包含基线、相对 HEAD 的 binary diff 与未跟踪变更工件，本验证报告写于测试结束后。

| 验证 | 结果 |
|---|---|
| VERIFY-001、002 恢复与 Skill 路由 | 触发矩阵、Skill SOP、同包 Claude Code 与 OpenCode 导出检查通过。两项入口和随包恢复参考合计减少 172 字节，所有 Profile 静态体积门禁通过。 |
| VERIFY-003 功能交接 | Workflow IR、闭包检查及变更工件从 propose 到 archive 的回归通过。既有负例在缺验证或缺契约时拒绝推进。 |
| VERIFY-004 宿主验收 | Claude Code 2.1.319 在隔离目录加载实际 `team-core` 导出包。两个显式调用分别带入对应正文，仅进度查询未带入任一正文，移除恢复参考后执行入口仍可加载。 |
| VERIFY-005 状态导航 | 公开 CLI 验证覆盖批准、待 CI、证据冲突、缺验证、输入变化、外部结果未知，以及批次已阻塞或已关闭的反例。验收文件和动作记录保持原样。 |
| 综合门禁 | CPython 3.12、无网络容器中通过 strict validate、release check、Ruff 和完整回归 **102/102**。资源争用时第一轮用时 **1535.088 秒**，超 600 秒。相同快照及镜像复跑 **478.603 秒**，严格性能门禁通过。 |
| 独立审查 | Blocker 0、Major 0。首轮发现的阻塞和收口导航问题已修复并通过反例。 |

- 容器镜像 `sha256:2f004145fc2a7d54a93fdbf20e4f1b89ac5a9bb41170170a0a7a4bf54e0f696e`。
- 复跑计时 JSON SHA-256 `f67f9ddf3ad63b5aedea1a53123b3d3acde46470b725fbc2998fb247ed3b18c3`。首轮计时 JSON SHA-256 `af03f4e17b6f8f94a0c20e40a7972b959b729711909b484c9a45fdf89ff5a22b`。
- 宿主证据 SHA-256 `bb7dc741ec5fb758d5ceb92a3195c09dadd0a2d53dff6059a7958a9ecbbb2fb2`，实际导出清单 SHA-256 `956ca1c52831957ea808e6eea57d13b6b12c4b5af35e286f3e7176ea17c689e7`。
- 离线构建 wheel SHA-256 `f6ec1b07d74ad6e117682adcae990ec37a8ed60e0c872c3a030271477586ad55`。隔离安装后，从仓库外运行 `adk goal resume --help` 通过。

宿主探针在模型执行前截断请求。模型自动选择、缺引用或工具时的产物效果、OpenCode 原生任务和 Codex live 验证记为 `not-measured`。源代码本地验证通过。
