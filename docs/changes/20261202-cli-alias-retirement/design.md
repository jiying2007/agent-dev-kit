# 设计

各分组直接登记其处理器和帮助文本。旧命令名保留在只读迁移报告的数据映射中。现有 `target check` 等路径仍由目标模块处理。

当前消费者使用 `asset`、`change` 或 `target` 路径。工作流维护命令同时修改 Manifest 投影和正文，使用 IR 和声明校验确认同步。跨项目消费者及受管 live 的迁移分别验收。

本机 Codex 受管源码仍固定了 `adk-planning-execution-loop@1.4.7`、`adk-external-practice-absorption@1.0.3`、`adk-skill-composition-governance@1.1.12` 的采购版本。这三份 Skill 在本批提升修订版本，待新组件发布后按源到运行环境流程完整更新。

在下一次公开发布时按 breaking change 处理版本。若升级中的消费者暂需旧入口，可回退到经核验的 12.0.0 制品并按照原安装收据执行已有回滚流程。
