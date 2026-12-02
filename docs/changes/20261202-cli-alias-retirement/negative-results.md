# 定向验证记录

首轮 Workflow IR 回归拒绝修改后的三份工作流文档，原因是全文摘要仍指向 12.0.0 的正文。依据修改后的精确内容更新 `document_digests`。阶段投影摘要与原有校验保持一致。

首次 102 项离线回归有一项测试套件失败。分组命令增加的 7 字节触发 `embedded-fullstack`、`large-refactor`、`team-core` 的 Profile 源体积限制。精简 Skill 中同一段命令说明，按原阈值复验。
