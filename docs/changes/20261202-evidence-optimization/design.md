# 增量落点

版本检查复用 `versioning verify-identity`。只同步未测量计划里的 `candidate.planned_release`，历史保留原值。
回放分歧沿 `eval compare-task-trials --diagnostics` 比较脱敏的事件投影。既有可比性检查和统计仍负责判定效果。
环境采样只在 `tests/run_all.sh --timing-json` 启用。PSI 是 procfs 观测，CPU 配额是可识别的进程 cgroup，
字段缺失时输出 null。可由启动方提供 `ADK_TIMING_IMAGE_DIGEST`（`sha256:` 加 64 位小写十六进制）。
环境指标不参与 `check-performance-budgets.sh` 的门槛计算。

状态序列用本地孤立测试驱动纯判定函数，另用弱化模型验证断言。Wheel 检查使用
`bash scripts/check-wheel-reproducibility.sh`，先固定打包输入和本地构建工具，生成两个同路径和一个不同路径的构建。
输入清单摘要绑定文件内容及规范化权限。普通文件为 0644，可执行输入保留执行位并规范化为 0755。
只输出摘要和归档差异，不升级软件或推送制品。回滚按受影响功能撤销，相应可选证据不影响已有输入。

方法参考 [Bump My Version](https://callowayproject.github.io/bump-my-version/reference/search-and-replace-config/)、
[Microsoft Waza](https://github.com/microsoft/waza#waza-replay-snapshotjson)、[AISBench](https://github.com/AISBench/benchmark)、
[Hypothesis](https://hypothesis.readthedocs.io/en/latest/stateful.html)、[Reproducible Builds](https://reproducible-builds.org/tools/)。
