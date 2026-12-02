# 设计

四项均扩展现有评测入口。仓库评测和任务比较采用显式可选证据字段，保持原输入格式兼容。
委托授权在纯演练中分别应用已有授权判定。MCP 输入是调用方提供的需求和观察归一包，仅验证本地证据，
不加载套件、不发起网络调用。测试结论保持 test-only。

方法来源：[Terminal-Bench 评分器校准](https://github.com/harbor-framework/terminal-bench/blob/main/docs/TASK_REVIEW_AUTOMATION.md)、
[OpenAI Performance Factory](https://openai.com/index/how-openai-performance-factory-keeps-chatgpt-fast/)、
[MCP 官方测试套件](https://github.com/modelcontextprotocol/conformance)、
[GitLab Composite Identity](https://docs.gitlab.com/user/duo_agent_platform/composite_identity/)。
来源用作方法参考，输入结构和验证使用 ADK 自身实现。

回滚时去掉对应的可选证据字段和 CLI 参数，恢复已有验证入口。实际模型重跑和 MCP 目标认证需要另行提供真实材料。

全量耗时复测发现性能报告按文件启动 `du`，最近文件列表也在管道末端截断。文件统计复用批量
`du` 并分别计算硬链接，最近文件按原枚举顺序读取属性并在输出十行后停止。全量回归复用现有后台执行机制，
提前调度两个只读匹配套件，沿用原用例、退出码、结果顺序以及 quick、verbose 和 fail-fast 行为。
