# 实现设计

- ACC-001 与 ACC-002。更新修复 Workflow 及计划类 Skill 的触发和非触发描述。保留原恢复入口，细分支使用随包参考。
- ACC-003 与 ACC-004。现有工件承载交接与宿主证据。Workflow IR 原阶段投影保留，正文变动由整文档摘要绑定。
- ACC-005。现有 `goal resume` 接受可选 `--observation`。调用者显式提供宿主观察，命令按当前状态和已记录批次给出只读提示。新任务走已有路由。既有调用可继续按原方式读取，撤回实现时恢复原 CLI 和同一批 Workflow 摘要即可。

参考方法包括 [Temporal 的持久化执行](https://docs.temporal.io/)、[Spec Kit Workflow](https://github.com/github/spec-kit) 和 [Agent Skills 规范](https://agentskills.io/specification)。这里仅吸收恢复、工件交接和渐进式加载方法，具体执行与资格证据以 ADK 契约为准。
