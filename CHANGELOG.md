# Changelog

## Unreleased

### 13.1.1 — 加固交接回执和恢复验证

- 恢复导航明确保留工作树中的有效实现、只重验受影响阶段，以及未知外部结果按原操作 ID 对账。
- Workflow 验证绑定提案和逐 VERIFY 声明的源码或产物；陈旧回执在评审或归档阶段被拒绝。
- 支持比较计时回执，报告慢项、主机压力和超限结果。构建新增 wheel 复现检查。
- 相邻计划 Skill 明确只规划、继续已批准计划、仅查进度的边界，沿用现有导出 Profile。

### 13.1.0 — 增强评测证据与缩短本地回归

- 仓库评测支持同一评分器的三组对照校准，任务对照支持绑定已登记的失败回放检查。
- 增加 MCP 逐场景证据检查与委托授权交集演练。
- 批量统计文件大小，提前调度两个只读匹配套件，保留全量用例和原耗时门槛。

### 13.0.0 — 退役旧 CLI 顶层入口

- 移除 12 个旧 CLI 顶层入口。资产、变更和原生验证分别使用 `asset`、`change`、`target` 分组命令。已有脚本可通过 `migrate plan` 查询历史命令映射。

### 12.0.0 — 正式发布 Manifest v5 和统一命令入口

- 将 Manifest v5、统一 CLI 登记和 Workflow IR 输入校验纳入稳定版。11.x 消费者可通过 `migrate plan` 检查资产和 Profile 差异。
- GitHub 稳定 `latest` 由精确主线提交的发布流程更新。真实运行、效果和产品资格继续使用各自的验收证据。

### 12.0.0-rc.1 — 统一命令入口并启用 Manifest v5

- CLI 帮助和调度由单一登记表生成。提供资产、变更和原生验证分组入口，以及只读的 11.x 迁移报告。
- Manifest v5 使用有界严格 JSON 读取 canonical Manifest 和 Schema。Workflow IR 的策略与 Schema 共用同一读取约束。
- 保留既有资产 ID 和迁移期命令。候选制品、真实运行时、效果及产品资格分别验收。

### 11.4.19 — 复用退役 Debug 的确定性调试方法

- 现有系统化调试与离线 core Skill 吸收 BuildId、KASLR、模块身份和同条件修复验证约束，不新增模型、Skill 身份或独立运行时。
- 增加实际 ELF 工具链 fixture 与身份/地址反例，保留原始历史来源。源码测试不是设备或模型效果证明。

### 11.4.18 — 修正提交门禁并加速完整回归

- 允许证据齐全且预算有效的活动目标通过提交门禁，保留最终验收要求。提交前核对当前 checkpoint 与工件证据，旧 journal 仍可回放。
- 修正预算耗尽时的提交判定，提前引用尚未登记的证据须重新验证 checkpoint。
- 并行执行独立回归检查并保留失败日志，优化严格 JSON 深度检查与发布测试夹具，维持完整回归的覆盖和耗时门槛。

### 11.4.17 — 来源续审与批量审查试点准备

- 逐条续审 33 项外部来源，更新已迁移的官方链接，记录 Codex MCP server 撤除及通用 runner 的迁移边界。
- 为高风险试点组增加整批首轮审查、覆盖记录和修后归因。配对回放、效果和采用仍按原试点验收。
- 明确同验收批量改动和提前验证边界，补齐工厂就绪与整批审查交接的确定性夹具。
- 增加 `devkit.sh --check-python`，补齐本地 CI 镜像的编译和 JSON 工具及启动检查。

### 11.4.16 — 全 Skill 中文展示与默认 Profile 收敛

- 为全部 65 项 Skill 建立或规范 `agents/openai.yaml`：`interface.display_name` 和 `short_description` 统一中文、保留主技能身份及既有调用策略；新增静态覆盖、唯一性、长度和非目标负例。
- `large-refactor` 改为继承平台中立 `core`，按需加入 `adk-planning-execution-loop` 与 `adk-code-simplification`；嵌入式重构需显式叠加 `embedded-fullstack`，避免通用语言无意装入板级专项。
- `personal-core` 改为 `core` 加发布检查；记忆、归档、个人成长等低频能力保留在其他现役 Profile，按需获取，不因 Profile 名称全部默认装载。
- 本轮保持 56 Core + 9 Optional Skill 身份，不虚报一次源级瘦身为生产 Token 节省；潜在身份合并需保留既有 E2–E4、权限、来源和消费者证据后独立实施。
- 65 份变更的 Skill 元数据同步递增各自补丁版本，满足 Codex 受信导入器的变更版本规则；8 个 Profile 的源字节上限按精确候选 Git Tree 重新收紧，不将源码字节变化等同真实 Token。
- 当前源码元数据不等于已安装 Codex CLI 显示；Codex 仓保有精确来源/签名分发合同，须在来源发行和消费者 promotion 后另外验收。

### 11.4.15 — Skill 文档权威入口收敛

- 删除 2026-05 的静态 Skill 依赖图及固定组合链示例；以 Manifest 派生的路由矩阵和 typed relationship contract 为准，不把建议次序误写成强制执行链。
- 修正 README 中已不存在的 `contracts/` 目录映射，导航增加直接来源入口；更新质量门禁的活跃文档引用及其回归，防止旧入口悄然重建。
- 保留 Shell 门禁文件的 Git 可执行位 `100755`，检测元数据模式回退，避免源码内容检查通过但直接命令不可执行。
- 预注册开发夹具的未执行候选随源版本前移，原 11.4.14 结果仍保留历史 `no-model-runs` 身份；不制造模型实验结果。
- 65 个 Skill、8 个 Profile、Matcher/Runtime、权限、预算和发布门禁保持不变；本次为源码及文档收敛，不声明模型、Token、真实 Runtime 或设备效果。

### 11.4.14 — Skill 路由和上下文收敛

- 保留现役 Core Workflow 与 Profile 能力，收敛条件式路由、Context 装载、导出引用和相关回归；见该版本 GitHub Release 和精确提交 `fd436bc71700`。

### 11.4.13 — IMAP 测试与活跃文档精简

- 关闭 IMAP 关闭读端的竞态回归，更新导航、上手、贡献与 Workflow 文档并加入失效链接门禁；见 `947adf9a0974`。

### 11.4.12 — 评测证据和输入安全

- 拒绝可重放、含歧义或无界 Runtime 输入；修复有界子进程、非有限数值与严格 Manifest 读取；见 `2aa49df24eeb`。

### 11.4.11 — SDD 探索和规格交付连接

- 贯通设计反证与现有 SDD 契约，增加路由/规格交付回归并保持 Workflow 身份；见 `999831266ba0`。

### 11.4.10 — Manifest 查询严格拒绝歧义输入

- 核心 Manifest 查询入口复用现有有界 strict JSON 读取器，拒绝重复键、NaN/Infinity、符号链接和超出 16 MiB 的异常文件；不再维护宽松的第二解析路径。
- 增补大型流消费、歧义输入、符号链接与大小上限负例，保留既有名称查询与消费者协议，不引入兼容镜像。
- 同批纳入已通过依赖安全检查的开发依赖更新：ruff 0.17.5、types-PyYAML 6.0.12.20261113；应用依赖和纯 Skill 运行时不变。
- 本版本只证明源码和门禁，不冒充 Native、真实模型效果、Root 晋级或 Product M5 资格。

### 11.4.9 — 退役无实际消费者的 Digital Worker 集成

- 删除已停用的 Digital Worker 专属 ADK 集成 JSON、消费合同检查器及其独立 GitHub Actions 工作流，不保留 active legacy alias。
- 保留 Codex/Claude 两条现役消费者、通用 Agent/Skill/Profile/Workflow 契约及历史 Git 审计证据；不删除外部仓库或替代现有运行时。
- 将此前与 11.4.8 冲突的旧候选明确前移到 11.4.9，保留已验证 11.4.8 源码和预注册未测历史。发布、Root 消费、模型和运行资格分别验证。


### 11.4.8 — 退役无源解锁并统一档案恢复解释器

- 退役直接删除 `.version-lock` 的旧 `version-manager.sh unlock`，版本身份仅通过受控 `upgrade --force` 事务更新，不保留兼容别名。
- 安装档案 restore/rollback 复用 CPython 3.12 唯一选择器，解释器缺失时在任何目录或回滚快照写入之前拒绝；backup/list/verify 保持纯 shell。
- 补充失效解锁拒绝且锁不变、恢复失败无副作用与只读列表可用的负例；不扩大 Root/live 写权限，不继承模型效果或产品资格。


### 11.4.7 — 构建 Python 消费入口继续收敛

- 本地 CI parity 与只读维护计划的 Python 模块调用复用唯一 CPython 3.12 选择器，不再直接落入宿主 python3；dry-run、shell-only 和 --apply 阻断语义保留。
- 解释器探测显式确认 CPython 实现，增补旧版解释器失败回归；不调整 Docker 镜像、Skill 运行时、模型预算和现场产品资格。

### 11.4.6 — Python 构建入口与版本管理选择器收敛

- 将 `devkit.sh` 的 Python 3.12 选择、虚拟环境优先级和拒绝旧解释器契约提取为一个共享的只读 shell library；版本管理入口不再绕过该限制直接执行宿主 `python3`。
- 解释器版本探测必须同时检查命令退出码，防止进程输出类似合法版本后非零退出仍被当作成功；增加缺失解释器、旧版解释器、虚拟环境、自动选择与探测失败的确定性回归。
- 不更改发布协议、安装行为、纯 Skill 运行时依赖、Root Gitlink 或产品资格。版本身份与现有锁字段按 11.4.6 同步，实际 PR/main CI 和不可变发行仍单独核验。

### 11.4.5 — 活跃运维去漂移与构建元数据修复

- 将旧运维脚本收敛为只读维护与安全检查入口，移除 --apply 已被阻断后不可达的目录清理、备份和写报告分支；保留现有命令与阻断语义。
- 修正帮助和 JSON 对未来写入的错误承诺，增补无副作用与负例回归；组件发布、安装、原生目标和产品资格互不继承。
- 将 Python 包许可证元数据改为标准 SPDX 字符串，去除 setuptools 已弃用的 table 形式；当前正文移除过时 8/9 版本迁移操作，历史证据保留在 change/release 记录。
- 版本身份按现有六项源锚点和锁字段同步；主线全量回归、发行和 Root 精确消费仍须逐级核验。

### 11.4.4 — 历史发行补发保留 latest

- 修复当前发行后补发历史版本会把 GitHub `latest` 回退的问题；当前发行与可信触发 CI 身份绑定，历史补发显式保留原 latest，缺失或非法控制值拒绝发布。
- 在既有发行权限测试中执行真实 workflow 的校验与发布命令，覆盖当前创建、历史补发、控制值和 CI 身份反例；保留原 exact-SHA、历史全量回归、不可变资产与摘要门禁。
- 记录 11.4.3 成功发布后被历史 11.4.2 补发覆盖 latest 的真实失败。本补丁以新的受保护发行恢复 latest，既有发行重入仍只校验资产，不改写历史标签或运行资格。

### 11.4.3 — Skill 方法沉淀与两仓持续迭代规范

- 来源吸收统一引用 Root 既有五项决策契约；七字段方法记录进入原变更与决策证据，明确规范、执行投入、评测证据与运行资格的不同边界。
- 共享 authoring/evaluation 规则采用 champion/candidate、开发与冻结验收分离、质量先于成本、失败保留与缺测诚实记录；不新增方法台账、Skill 身份、协议枚举或预算例外。
- 三类重点能力复用既有 goal-resume、intent-distinction、review-false-positive 开发任务及覆盖全部 65 个 Skill 的内容、触发和导出检查；开发样例不升级为真实模型试验或独立 holdout。
- 小改可引用已有覆盖，运行与现场证据按原验收需要提供；原 required CI、独立审查、发布与消费验证保持。11.4.2 发布失败原件保留，本版本需自己的验证和不可变发行证据。

### 11.4.2 — 有界快照优先发现自有后代

- 修复全局procfs前缀条目可能耗尽单批预算而遗漏本次会话的缺口；优先使用可用的各线程子进程线索，在原清理截止内续扫全局游标，不反复从头或把空有界批次当完成。
- 保留每批50ms/256 discovery entries、合并16records、15秒工作及1秒清理上限和既有pidfd身份校验；游标正常/异常均关闭，缺测保守降级，已发现合法成员仍执行有界清理。
- 11.4.1主线真实Ninja失败及旧ADC超时原件保留，新的来源资格只由本候选实际验证和发行链决定；不修改ADC/CMake或CI门禁。

### 11.4.1 — 构建超时的自有会话观测与清理

- 修复测试 helper 只看外层进程组而遗漏 Ninja 自建进程组的缺陷，按本次自有 session 与稳定进程身份观测、终止后代；缺测或不完整清理不再报告 complete。
- 保留原默认15秒工作预算、1秒清理总期限、正常退出与双流，以及 ADC/CMake 和所有发布门禁；补真实 Ninja 后代与无关 session 负控制。
- 11.4.0 主线两次 ADC/CMake 超时和发布停止原件保留；此修复不代表历史15秒等待根因已解决，新候选须获得自己的完整验证及发行回执。

### 11.4.0 — 按需任务诊断与重规划凭据重放保护

- 在既有 `eval import-task` 增加显式 `--diagnostics`，从同次已核验 Trace 与事件账本投影失败、未运行验证、真实尝试及工具终态计数；默认报告、Trace/RunEvidence、回执和资格语义保持。
- 诊断保留全部失败与原始缺测原因，区分合法实测零值；工具次数不推断浪费或盲重试，墙钟与并行事件不推断等待或节省。既有 AAR 引用按需使用诊断，不自动调整规则或门禁。
- 既有 Goal reducer 拒绝已消费 intake attestation 在新 event ID 下的历史重放，保留新有效重规划、相同事件幂等及无 verifier 的保守下限；补充 native trust verifier 拒绝、异常及非布尔真值控制。
- 本轮为源码、确定性测试和受保护发行改进；不新增运行平台、调度器、Goal、Schema、Skill 身份、依赖、预算例外或模型调用，不代表真实宿主、模型效果、Token/费用或设备资格。

### 11.3.15 — 内容一致缓存、当前动作路由与压缩恢复

- 四处既有有界缓存按实际内容复用，合同与 schema 同长度、同 mtime 的变化仍重新解析；报告摘要绑定同一份输入字节，错误编码保留明确失败。
- 局部否定覆盖被禁止长动作中的短别名；明确编写或更新 ADR 优先于相邻接口主题，RTOS SPI/DMA 驱动实现可命中已有能力。旧 manifest 继续有效，概念、域外、只读和否定边界保持。
- 上下文去重以同来源、同内容且完整正文仍有效为条件；压缩后按当前目标恢复仍需的 Skill 与引用，历史“已加载”记录不替代正文或扩大权限。
- 效果观测严格区分布尔与数值，拒绝 NaN、Infinity、超大整数转换和聚合溢出；原运行错误、缺失成本与合法零值语义保持。
- 逐项复核 65 个 Skill 和 54 个直接参考，对照 7 个原始来源；不新增身份、依赖或预算例外。固定评测、真实工具和有限独立消费证据不代表模型、Token/费用、原生宿主或设备资格。

### 11.3.14 — 准确选择、可消费任务包与导出边界

- 逐项复核全部 65 个 Skill；中文代码评审归现有 review-loop，通用诊断/数据库回滚不再误选设备量产入口，RTOS/BSP/IRQ-DMA 的领域与排除条件更精确。保留真实 OTA、VxWorks 正例，领域条件中的紧凑并列名单继承局部否定，动作与权限判断不变。
- 任务拆分随包说明使用既有 19 字段 v2 合同，读写范围与接口约束映射到合法字段；人类派工信封和机器 JSON 明确区分。错误 JSON 类型返回校验错误，不再打断拒绝/重规划路径。
- 固定优先级响应时间公式明确要求任务优先级互异，同优先级轮转另选适用模型；主机算术不作为板端实时性资格。
- optional 组合与供应链检查限定 ADK 源码工具的适用位置，组合目录覆盖 core 与 optional；归档治理保留只读审查并交接已有授权的修复实施。
- 复用现有 matcher、schema、compiler 与权限边界；保持 65 个身份和 8 个 Profile 源字节上限。确定性回归、导出和有限任务消费观察不代表原生宿主认证、成对模型效果、Token/费用收益或设备资格。

### 11.3.13 — 领域适配、可移植交付与精确方法

- 嵌入式单测按正向领域上下文参与隐式选择，明确域外请求不默认进入 MCU/RTOS；保留嵌入式 host 模型、显式诊断与既有权限边界。
- 性能计数按真实 CPU/PMU/内核映射解释，不将通用 cache-misses 统一标为 LLC miss；UBI/UBIFS 迁移按需对齐目标与镜像几何参数。
- 工件交付把 Root 专属 helper 限定到实际 Root 接入；成长复盘统一普通工程改进与长期规则晋级条件；递归扫描覆盖嵌套 optional Skill。
- URL 方法绑定已核连接地址并保留原域名 Host/SNI/证书校验；多人试点分开活跃区间并集与合计人时。
- 通过定向路由、真实导出与扫描、领域方法控制验证，保持原 8 个 Profile 字节阈值。Goal 续行记录为单次最小上下文观察；不声称原生宿主、设备、成对模型效果或 Token/费用收益。

### 11.3.8 — 原始审查输入、实际运行身份与领域边界

- 全部 65 个 Skill 重新逐项核对，结合 10 个一手来源仓库的 15 个具体文件，针对 8 个入口及随包参考修复实际使用缺口，保留其余有效方法。
- Review 原始快照拒绝 external diff/textconv 隐藏差异，显式保留子模块和完整路径范围；只读状态检查避免刷新用户 index 或调用 FSMonitor hook。
- 性能分析区分预期构建与实际加载的二进制、共享库和 dispatch 路径；异步 flaky 仅在确认 readiness 竞争时采用明确操作身份、有限截止和取消语义的条件等待。
- 寄存器文档分开来源明确的 undefined、条件性复位和未知资料，只核安全可读的已定义有效位；协议收发补齐 stream 分帧、部分 I/O 与 datagram 截断的条件化方法。
- 用真实隔离 Git、动态加载、条件同步、C 编译和 socketpair 观察验证；保持原 Profile 体积阈值与发布门禁，不声明模型、Token、成本或硬件收益。

### 11.3.7 — 自包含并行交接、真实测试结果与可诊断超时

- 重新逐项复核全部 65 个 Skill 与 53 个随包参考资源，保留正确方法；从官方和原作者具体文件筛选差异，不整包导入外部 Skill。
- 并行工作包默认使用随包合同，源仓模板成为已核存在的可选辅助；Review 反馈去除重复快照命令，复用不会刷新 index 的 canonical 路径。
- 数据获取父入口保留 partial/not-verified、已取得内容和缺失原因；成长复盘 metadata/README 与 index-first 范围一致；未知归档 hash 差异先诊断，不能仅重算摘要后放行。
- CMake preset/manual 共用一次真实 CTest 执行，用新 JUnit 区分实际通过、skip、disabled 和异常结果；全部动态 skip 不再冒充通过。该检查显式使用 CTest >=3.21 与 host Python 3，compile-only 不要求测试 preset 或 Python。SIL/HIL 保留同次报告及实际配置，命令成功与资格判断分开。
- 命令示例测试维持 15 秒工作预算；超时保留两路输出、执行身份和耗时，并对本次进程组限时回收。旧 CMake 超时根因仍未明，不以诊断增强或一次成功重跑宣布修复。
- 8 个原 profile 上限及发布门禁保持；真实工具反例、完整源码回归和最小上下文对话试用各自限定证据范围，不声称原生 runtime、板端或 Token/费用效果。

### 11.3.6 — 实际审查范围、独立交接与可靠嵌入式示例

- 审查模板按 staged、working-tree 或已核分支基线取得对应 patch，保留 dirty/untracked 边界；纯 Skill 交接默认使用随包字段，源码 schema/template 改为有条件辅助。
- ADC 示例在乘法前拓宽，并以编译期整数范围约束、满量程/钳位/无效输入及真实 native/UBSan 回归覆盖溢出。
- CMake 示例区分 preset 与手工路径，配置、构建、CTest 和 ELF 绑定同一 binaryDir/configuration；真实命令 fixture 的工具缺失不冒充执行通过。
- 性能方法区分堆峰值、内存错误/泄漏和 RSS；flaky 方法按需保留 suite 顺序与共享进程；协议操作传播总剩余时限并核 SDK/调用层重试放大。
- 从具体一手 Skill 与官方工具依据选择已证明的差距，压缩重复说明，保持 65 个身份、既有 Profile 上限、权限与发布门禁。源码/host/CI 证据不替代模型效果、Token/费用或板端资格。

### 11.3.5 — Reliable Skill selection, portable methods and faster comparisons

- 修复辅助 Skill 同组提升绕过主 Skill 排除条件，以及中英文显式拒绝 Skill 身份仍可被选中的路径；正常匹配、read-only 与宿主权限边界保持。
- 设计拷问保留问题编号、部分回答与依赖修订；分支收尾复用可核验同范围既有授权，计划、模型摘要和撤销授权不构成许可。
- BSP 示例绑定真实架构、工具链、板级配置和 CPU/RAM 预算，保护既有配置并在失败时停止；接口示例校验最低能力与方向性版本条件，不无条件降级。
- 分发 Skill 命令去除未声明的 rtk 依赖，注明 ADK/llm_agent 源仓管理命令的适用位置；不要求纯消费端拥有 ADK 源码/Python。
- 任务对照拒绝预注册/观察窗口外的开始时间与同任务验收项组成漂移；单次比较复用已验证合同，跨调用重读合同及 Schema，保留公开函数签名和资格边界。
- 保留真实失败、编译/make/导出/路由测试与同机合成比较耗时；不把源码字节、本地工具加速或个别对话观察当成原生模型效果、Token/费用收益。

### 11.3.4 — Verified external methods and focused Skill guidance

- 逐项审查全部 65 项 Skill，对照 17 个原始仓库及工具官方依据，补足兼容迁移、独立期望值、检查器校准、性质与状态序列测试、sanitizer 和栈分析六类任务方法。
- 普通任务保留简短入口，复杂方法放在自身按需参考中；保留单独导出的可用性和原有专项完成条件，减少重复说明。
- 用实际迁移、错误变体、检查器命令及 host GCC/Python 示例核对方法；UBSan 报警即使退出 0 仍不能作为干净运行，逐函数栈帧也不等于完整任务栈峰值。
- 收窄新增发现词，避免概念解释、非嵌入式任务与明确否定请求误触发；同步生成目录，沿用现有 Matcher、65 个身份、权限与安装边界。
- 8 个原有 profile 字节阈值保持；源码字节变化、隔离反例和确定性回归不代表已测得模型成功率、Token、成本、端到端时延或板端性能收益。

### 11.3.3 — Reliable Skill commands and consistent task state

- 统一 current-state 字段边界，使状态预检不再接受恢复入口会拒绝的过长或重复列表；保留既有错误码、严格输入和只读恢复语义。
- 发布方法从明确核实的正式基线或首发路径保留完整提交历史；偶发测试方法使用真实结果、独立日志和逐次退出码，避免名称出现次数和 tee 把失败误作成功。
- CMake 与 SIL/HIL 命令拒绝空测试集；协议离线分析输出可归属的包证据并识别空匹配；硬件调试先匹配内核/模块与重定位信息，再解释源码地址。
- 对齐 Artifact 文档与已实现 workflow 状态，修复跨文件错误码候选扫描。完整复查 65 项现有 Skills，不新增身份、权限或运行时。
- 回归与隔离真实工具示例仅证明所测任务边界；模型任务成功率、Token、成本和端到端时延仍未测量。

### 11.3.2 — Task discovery, recovery and usable Skill workflows

- 修复 `catalog find` 只查名称/描述导致已声明任务表达无法找到 Skill 的问题；全部 65 项按正向 trigger 可检索，保留原类型范围与只读边界。
- 修复 Goal 恢复丢失阻塞、证据和在途工作，以及已关闭/blocked 原批次不能展示的问题；严格执行选择、验收映射、依赖和输出预算不放宽，示例不再提供无观测的固定 300K 预算。
- 在原 Skill 中修正简化示例的清理语义、测试设计/实际代码交付、API/ABI/行为兼容、头文件静态分析、RTOS 调度、性能诊断/比较、离线 core 和 URL/IMAP 内容获取流程。
- 使用入口按真实任务组织；普通日志压缩和 Pilot 不再无条件依赖 ADK 内部维护脚本。已有需求探索与调试流程保留，不增加 Skill、运行时或巡检。
- 验证区分源码/CLI 回归、实际示例和模型效果；真实任务成功率、Token、费用与端到端时延收益仍为 `not-measured`。

### 11.3.1 — Retry-safe task observations
- Accept repeated native Skill-load events when identity, content digest and primary role agree, while retaining the complete raw event ledger and every retry/model/tool cost.
- Aggregate repeated process checks with failure-preserving precedence. Validate every referenced evidence file before aggregation, keep output alias protection for unselected evidence, and preserve single-event report order and names.
- Keep conflicting Skill versions/roles, duplicate event or model-call identities, multiple primary Skills and no-skill contamination rejected. Add importer and paired-trial regressions without changing schemas, statistics or qualification authority.

### 11.3.0 — Task evidence import and artifact acceptance
- Add optional, non-executing task evidence import and controlled task-trial assembly into existing TraceRunFacts, RunEvidence and paired statistics. Bind initial input/workspace, source, actual Skill exposure, independent artifact acceptance and the complete event ledger without adding a runtime or a second statistics engine.
- Retain failure, retry and subtask usage; distinguish unavailable usage from zero, estimated cost from observed cost, and fixed task-budget failure from infrastructure-invalid observations. A missed Skill trigger remains an observed result in its assigned group.
- Add read-only development artifact acceptance for eight task categories, including wrong-output and unrelated-edit counterexamples. Development fixtures remain author-exposed and cannot serve as an independent final holdout or real model performance results.
- Fill scoped execution gaps in existing Skill references; retain all 65 registered Skill identities, the existing router and permission boundaries.
- Preserve the independent source review and exact-head CI of PR 264, including the corrected task-timeout denominator. Native task trials, Token savings, cost reductions and E2–E4 remain unmeasured until genuine authorized host observations are supplied.

### 11.2.18 — Reader-first docs and evidence-driven Skill lifecycle
- Add direct public CLI smoke for Optional Skill install-marker and negative intent, plus conditional length-matched ablation guidance when real paired behavior needs causal triage; bounded Skill edits and unchanged guardrails, no extra runner.
- Correct production Matcher Optional availability: a catalog/lexical hit now carries `profile_availability=optional-skill-required` in structured and CLI results, including fallback and explicit selection. Add production-route tests; target host still verifies installation independently.
- Add outcome-first task grading and paired functional/efficiency failure attribution in existing deferred Skill evaluation guidance; put verified same-snapshot stage reuse behind strict evidence/permission boundaries. Move the existing token-context gate earlier in the 102-test suite to fail fast when router entry size regresses (limit unchanged at 5600 bytes).
- Absorb SWE-Skills-Bench requirement-paired findings as a *conditional* Skill Fit Gate: target version and explicit user acceptance outrank mismatched templates; allow no-skill/abstain without adding another router.
- Add a source-only regression for wrong-version, instruction-conflict and irrelevant-trigger; only measured, paired native traces can classify beneficial/neutral/harmful Skill effect. Fix literal-tab assertion in the new optional-skill test.
- Add a third read-only upstream comparison (Microsoft Waza, NVIDIA SkillEvaluator, Alibaba skill-up, Superpowers) and improve source→scoped adoption, native evaluation boundary, and inline Goal execution without installing new runtimes.
- Exercise real production Matcher for continued external-method adoption and fix the optional-skill negation test that previously used the wrong core scope.
- Compare six additional official and practitioner Skill sources by Git blob, extracting methods only rather than installing external plugins or dependencies.
- Add a conditional cold-reader acceptance check to ADR and cross-team handoff Skills; preserve lite quick paths, real receiver signoff and missing-evidence handling.
- Strengthen existing Skill lifecycle guidance for confirmed feedback → minimal deterministic regression, protected holdout, measured behavior boundaries and evidence-based retirement review.
- Keep the 65-Skill catalog, one Manifest/Router, approval gates and runtime distribution unchanged. Source tests are E0/E1 only; real native host performance, Token, latency and E2–E4 remain not-measured.

### 11.2.17 — Evidence-first independent Skills method convergence
- Ground 22 public reference files by immutable Git blobs and compare their methods against ADK's existing 65-Skill architecture, avoiding full skill-pack imports.
- Verify interface/protocol requirements in both directions (spec-to-code and code-to-spec) when an implementation exists; preserve uninspected and unknown scope.
- Harden optional supply-chain scanner intake with target SECURITY_MODEL invariants, source-to-sink evidence, coverage ledger and confirmed/false-positive/unverified classifications.
- Freeze existing Skill-method train/holdout case IDs and raw host evidence requirements without running a paid model; choose Token improvements by measured task impact rather than source byte size.
- Retain existing single router, permissions and workflows, with source-only regression tests; actual E2–E4 task success, cost and latency remain not-measured.

### 11.2.16 — 65 Skills source-intake and embedded boundary hardening
- Audit all 65 Manifest identities at an exact ADK source revision; classify 11 focused method fixes and retain 54 currently stable Skill contracts without needless churn. Source-only audit is not model behavior certification.
- Harden optional URL/IMAP data-fetch against untrusted instructions, SSRF / redirects, read-state mutation and logging of private credentials; distinguish research-only supply-chain review from install/runtime readiness.
- Bound protocol capture, MCU unit/HIL proof, register example truthfulness, Linux/MCU performance tools and CMake resource use by actual target and authorization.
- Preserve full Skill routing and verification gates; add source-only positive/negative cases to existing content suite without installing plugins, adding a new runner or spending paid model quotas.
- Native E2–E4 model behavior, real Token/cost savings and device outcomes remain not-measured.

### 11.2.15 — Stage-aware completion verification
- Split existing completion verification into checkpoint versus goal-final with independent low/medium/high risk, allowing small phase checks to reuse evidence rather than repeat unrelated full-Goal procedures.
- Preserve all fail-closed review, provenance, lifecycle, permission/deny-path, UI/runtime, release and Codify decision gates. Defer the complete field report template into the existing verification governance reference.
- Cut verification SKILL.md source UTF-8 size from 9476 to 6705 bytes (source-only observation, not measured model-token saving).
- Add 9 source-only stage/authority examples and contract tests; E2–E4 host behavior, billed Token and task success remain not-measured.

### 11.2.14 — Review coverage, patch variants and source-first CI
- Preserve full-review evidence with conditional inspected/uninspected coverage; add on-demand validation of original high-risk patch failures, same-root variants, legitimate behavior and new risks without remote/device execution.
- Bind C/C++ and BSP review examples to linux-embedded, mcu-rtos and mcu-baremetal toolchain eligibility; unavailable evidence is not a passed scan.
- Move cheap catalog/content/trigger/SOP tests before heavy full-regression contracts; full 102 tests preserved, quick adds catalog coverage (61).
- Add source-only positive/negative method cases and pre-register use of the existing effect-trials comparator. Actual host-model task success, Token, cost and latency remain not-measured.

### 11.2.13 — External Skills and Prompt discovery precision
- Add natural-language triggers for comparing quality external Skills and tracing external Prompt callsites without changing the core routing engine or authorization model.
- Extend canonical production matcher regression with positive, negated and catalog-level selection cases, retaining the separate optional external-practice adoption workflow.
- Source and deterministic route evidence only. Real model skill selection, task quality, Token use, latency and cost remain not-measured.

### 11.2.12 — Evidence-first external Skill and Prompt method intake
- Analyze external methods through minimal source-linked reading and conditional security checks; never install external Skills, execute untrusted scripts or auto-promote adoption.
- Trace prompt construction from actual callsites and trust layers. Remove forced multi-diagram, fixed scoring and contradictory direct-adoption writes.
- Add 12 source-only positive/negative/permission cases; actual model effects, Token, cost and latency remain not-measured.

### 11.2.11 — Bounded review feedback triage
- Route one-review-finding fact checks through read-only `feedback-triage`, not an unconditional full-diff review/CI loop; keep evidence and explicit escalation for lifecycle/security risk.
- Preserve the independent complete review, latest-snapshot, blocker/major, trusted SCM comment and untrusted-PR boundaries. Six source-only expected/negative cases added.
- Entry size 7,146 → 6,858 UTF-8 bytes; real model quality, routing accuracy, latency and billed Token effect remain `not-measured`.

### 11.2.10 — Risk-scoped repository workflow Skill efficiency
- Split commit messages from PR readiness and relevant high-risk authorization/security checks; do not create PR or execute SCM from message-only requests.
- Avoid worktree/branch setup when an existing branch suffices, and avoid mandatory four-option closeout menus when the user has selected an operation.
- Preserve exact-HEAD evidence, dirty user data, real authorization, target CI and no automatic destructive cleanup; add 18 source-only positive/negative cases. Actual model effectiveness and Token reduction remain not-measured.

### 11.2.9 — Skill method efficiency (source-only)
- Streamline task decomposition, parallel-agent work, risk-tiered testing and growth review to avoid unnecessary estimates, workers, repeated model polling and unbounded histories.
- Preserve task-package v2, high-risk permission, evidence, reviewer independence and real test gates; keep long examples in deferred references and add 20 static case specifications.
- Record source entry-byte delta without claiming actual model token, latency or quality improvements.

### 11.2.8 — Risk-tiered document authoring
- Refine ADR/AAR/RCA/handoff/requirements/planning/archive Skills with evidence-bound lite/standard/formal decisions, no fake options, signatures, numbers or repeated mandatory templates.
- Preserve high-risk authorization, verification, recovery and promotion contracts; add independent source-only negative fixtures without claiming model/token gains.

### 11.2.7 — Optional prose quality review (method-only)
- Add the independently authored, opt-in `adk-prose-revision` for post-draft language review and bounded rewrites; no third-party CC BY-NC source copied.
- Preserve source facts, technical literals, qualifications, and structure, with deterministic routing/optional-install checks and explicit model-effect `not-measured` status.

### 11.0.0 — Breaking: Python 3.12-only ADK management layer
- Restrict build/control plane to CPython 3.12.x while delivered pure Skills stay Python-independent.
- Preserve the contract, full regression, static security, promotion and signed Release gates; retire repeated 3.11 lanes and local compatibility surfaces.
- Update native GitHub ruleset required contexts separately using trusted admin authority; never synthesize 3.11 success checks.


### 10.0.5 — Skill command source integrity and fault-injection safety
- Replace stale executable-looking Skill commands and retire false first-party script paths. Distinguish project-specific tool handoffs from ADK CLI.
- Make fault-injection defaults read-only, requiring an explicitly authorized isolated HIL/lab operator for any mutation; retain real fault/recovery verification requirements.
- Add deterministic command inventory/unsafe-action regression tests across registered core and optional Skills. Do not treat source checks as native, effect, field or Product M5 evidence.


### 10.0.4 — Skill entry hygiene and source-only routing baseline
- Correct misleading headings and a vestigial placeholder in two existing Skill entries; patch-bump their Skill versions without adding aliases or new assets.
- Establish a minimum 100-case deterministic source-routing inventory from existing fixtures and guard reviewed entry hygiene; this is explicitly not a model-run, target-native, effect, or product qualification.
- Document a budget-controlled path from offline routing to genuine runtime effect evaluation and retain native/product/field evidence separation.


### 10.0.3 — reviewed official source host and read-only upstream drift
- Register current official ChatGPT Learn documentation on its reviewed host as a watch-only reference, without granting runtime permissions.
- Record immutable example repository HEAD pins for openai/plugins and deprecated openai/skills, and observe read-only upstream HEAD changes weekly without credentials, automatic updates, or product qualification claims.
- Add bounded network/error and offline regression tests; preserve original security, release, and native evidence gates.


### 10.0.2 — opt-in managed retirement for safe source upgrades
- Implement receipt-bound, explicit managed-retire of obsolete unchanged assets under the same install lock, transaction backup and recovery path; rollback reconstructs previous inventory from reviewed old source.
- Add drift, tampered-plan, recreated-unmanaged-file, and injected-failure regression tests. Default remains rollback-first; no real target/native certification is claimed.


### 10.0.1 — legacy language Skill upgrade regression and official reference refresh
- Exercise both original v9.0.0 retired Skill names and original team-core membership in an isolated old-source simulation, with drifted-file refusal and exact-receipt rollback-before-reinstall. These tests do not certify a real 9.x target upgrade.
- Refresh official OpenAI Plugin/Skill boundary and Skills evaluation references from the already allowed developers.openai.com domain. Record method-only `watch` decisions, not runtime enablement.
- Preserve existing non-pruning transactional migration; managed retirement needs explicit old-source/receipt review rather than an implicit destructive upgrade.

### 10.0.0 source candidate — Skill capability, locale and contract convergence
- BREAKING: remove two duplicate language-only core Skills (`adk-chinese-code-review` and `adk-chinese-commit-conventions`) from Manifest, team-core Profile and distributed source; no alias or compatibility mirror. Shared review severity/communication guidance moves under `adk-code-review-loop/references/`; commit format follows the repository policy and `adk-commit-pr-quality-gate`.
- Normalize nine OpenAI `agents/openai.yaml` files to the documented `interface` mapping; retain already conformant files unchanged.
- Remove seven obsolete Skill identity/frontmatter and duplicated SOP copies from `references/details.md`; references now carry only supplemental examples or domain knowledge.
- Retire fixed SOP heading/minimum-length content gate; enforce portable metadata, current typed contracts, real skill identity and OpenAI metadata with a Python 3.11+ test suite.
- Add read-only deterministic Conventional Commit validator (issue linking opt-in), locale-aware review/commit matching, and new routing/permission regression cases.
- Scale clarification and PR evidence requirements by true blocking risk; keep high-risk permission, release, schema and live-device gates fail-closed.
- Source-only migration: ADK 9.x users must update governed Profile/installer inventory after release; `llm_agent` and Codex live target remain on their existing independently pinned source until verified promotion. No native runtime or product field qualification is claimed.


### 9.0.0 source candidate — major Python build boundary
- Break the ADK *build/control-plane* interpreter floor from Python 3.8 to Python 3.11. Retire Python 3.8/3.9/3.10 branches, legacy pinned libraries, compatibility module, fallback guards, old Bullseye Docker bootstrap and related CI lanes.
- Keep the Python 3.11/3.12 native contract and regression matrix, strict aggregate evaluation, source-bound independent review, release provenance, target/runtime and permission boundaries unchanged.
- Replace legacy dataclass/hash helpers with Python 3.11 stdlib APIs, preserving the same frozen/slots semantics and content digests. Use a single modern dependency set and local Docker matrix.
- Runtime Skill bundles remain independent from the ADK Python package; specific Skill-owned tools declare their own dependencies. No native runtime-qualification or product M5 claim.
- Root consumption requires a separate source-bound 9.0.0 promotion and consumer-contract update; no early gitlink/lock changes.

### 8.2.3 source candidate
- Strengthen the source-only discovery descriptions and exclusion boundaries across the Skill catalog; add all-inventory positive/negative isolated matcher tests without claiming native runtime effectiveness.
- Attach two previously unprofiled core Skills to specialist team-core, preserving default core membership; reject future unprofiled core assets.
- Correct non-existent repository maintenance command references, fail closed when optional data-fetch child Skills are absent, and remove the obsolete optional planning recovery mirror.
- Preserve Python 3.8 support, approved source-to-live boundaries, no implicit model/provider runtime, and independent source review requirements.
- Source-size ratchets reflect registered profile changes only; no measured native token or latency claim.

### 8.2.2 source candidate
- Close route-to-profile reachability for three existing registered Core Skills without growing the default `core` Profile: long-task execution in `team-core`, offline core dumps in `incident-response`, and embedded storage layout migration in `embedded-fullstack`.
- Correct the long-task route's invalid optional-skill-install claim; require explicit specialist Profile selection, not implicit authority.
- Add deterministic routed-primary coverage and missing/false-optional negative regressions; update only the measured specialist source-byte ratchets. No new Skill, Agent, Profile, runtime, provider, or user directory mutation.
- Preserve officially supported Python 3.8, source/release review gates, original M5 thresholds and the four-axis qualification boundary.


### 8.2.1 source candidate
- Fix workflow IR stage authority: require exact frontmatter/body stage list and order, and register the previously omitted package stage in Skill curation without weakening approval or publisher safeguards.
- Separate driver implementation from board bring-up routing; remove unrelated generic automatic-progress and documentation-review Skill triggers. Add positive, negative and full-catalog competition regressions.
- Run source-version checks before heavyweight dependencies in all supported Python contract/regression jobs. Keep Python 3.8 officially supported and retain the fail-closed aggregate matrix evidence authority.
- No new Agent/runtime/provider, no model turn, no native target or field qualification; requires independent current-source Harness review, exact PR/main CI and immutable Release before Root promotion.

### 8.2.0 source candidate
- Add the platform-neutral core `adk-goal-authoring` Skill and read-only `goal plan-check`, `render` and `resume` commands, preserving original acceptance criteria, finite batches and budget proposals without changing host Goal authority.
- Reuse bounded strict JSON and current-state extension validation; reject batches with unfinished dependencies and cover malformed inputs, special files and cross-project invocation with deterministic regressions.
- Retain exact signed source promotion, independent review and separate runtime/product qualification.

### 8.1.5 source candidate
- Integrate event-driven continuation, context-only follow-ups, trustworthy scope hand-back, durable Worker checkpoints and low-noise human-attention guidelines into existing Agent operating rules and compact Skill entries, preserving strict Source/Action Gateway authority.
- Add deterministic method/typed-intake regression cases and retain source-context ratchets. This does **not** deploy the DSH runtime, certify event delivery or notifications, relax independent review, or qualify actual service/provider/field outcomes.

### 8.1.2 source candidate
- Reuse the canonical bounded strict JSON parser in read-only goal current-state validation, rejecting duplicate keys, NaN, overflowing numeric literals and excessive nesting; use descriptor-based regular-file reads plus parent-component preflight to reject FIFO, directory and symlink-aliased paths without blocking.
- Reject escaped lone Unicode surrogates in all canonical strict JSON consumers, including object keys and nested state strings. Use a bounded byte-level surrogate-escape prefilter so ordinary JSON avoids unnecessary traversal. Fail closed on ambiguous MCP permission configs and bound Harness file snapshots using the canonical regular-file reader. Keep native/effect/field/product qualifications independent.

- Harden MCP command/args, Header values, indirect env strings and HTTP/SSE URL authentication sinks against literal credentials. Validate URL userinfo (username and password), scheme and port, and surface symlink/FIFO/directory MCP config names instead of mistakenly treating them as not-applicable. Preserve opaque diagnostics and managed references; genuine independent seven-dimensional review is still required.

- Reject ambiguous URL authorities containing literal or encoded backslashes/separators, and fail closed on explicitly empty credential query/userinfo fields while preserving legitimate managed references. Retain independent review requirements.

- Validate raw MCP URL text before urlsplit can strip CR/LF/TAB/control characters, and treat explicitly empty header/env/args credential sinks as invalid rather than as legitimate omitted credentials. Keep managed reference positives and source-pinned independent review gates.

### 8.1.1 source candidate
- Advance eight Skill patch versions whose source content had changed since the exact 8.0.2 consumer baseline without a corresponding Skill version update. Preserve their existing content and the strict consumer import guard.
- Keep the 8.1.0 convergence implementation unchanged; this source packaging repair still requires fresh protected CI and signed exact-source promotion before runtime adoption.

### 8.1.0 source candidate
- Bind long-task progress to original criteria and fresh registered evidence; legacy revision-only events remain readable but cannot continually clear no-progress detection. Bound non-closing work and reject counter oscillation as closure evidence.
- Add a separate local milestone check without completing the parent goal or granting delivery privileges. Require changed plan identities and execution adjustments for replan; report budget observations independently from final evidence qualification.
- Keep one bounded current-state entry, validate its hygiene through the existing goal CLI, and select debugging methods by risk and uncertainty without weakening domain acceptance or independent review.
- Preserve Python 3.8+, exact signed provider promotion, protected main CI and separate runtime/product qualification. Codex adoption still requires its managed source-to-live verification.

### 8.0.40 source candidate
- Verify the complete precompiled bundle inventory against trusted rendering of the validated source snapshot, including target/count, file and directory identity, hashes, modes and export manifests; reject missing or self-rehashed altered bundles before publication.
- Keep release reconstruction offline and resource-bounded, without executing archived Python; retain historical source reconstruction and current-source freshness as separate contracts.
- Check support roots before filesystem access and prevent archived Native registries from authorizing host verifier execution. Release validation rejects runtime-conformance archives without an independent trusted authority path; static releases and normal local managed Native verification retain their existing contracts.
- Share one bounded subprocess owner across caller-supplied target smoke and Native campaigns, with a combined 1 MiB smoke output budget, a deadline covering inherited pipes, and POSIX process-group cleanup on failure.
- Add real negative-input, subprocess and recovery regressions, retaining Python 3.8+ support, protected main CI and immutable component publication; no new Native, effect, field or Product M5 qualification is inferred.

### 8.0.39 source candidate
- Build eligible releases from a fixed Git tree and verified blob bytes, excluding ignored and index-hidden worktree drift while preserving committed file modes and literal source content.
- Verify the complete bounded source inventory, canonical digest, file count and embedded manifest; route public publish through the same verifier and publish the tarball, checksum and release contract from one captured snapshot.
- Reject export root/target symlink aliases before cleaning and recheck directory identity under the existing writer lock and before replacement.
- Preflight every Native campaign output and input/output alias before execution, stage all documents before publication, and compensate late publication failures while retaining recovery backups if restoration fails.
- Add deterministic public-behavior and recovery regressions; retain Python 3.8+ support, protected source/release promotion and independent real Native, effect, field and Product M5 qualification requirements.

### 8.0.38 source candidate
- Reject existing and dangling external Native campaign output leaf symlinks before path resolution, preserving original targets and companion outputs on rejection.
- Validate the run evidence output before invoking the runtime campaign so invalid output paths cannot consume execution resources first.
- Add real prepare CLI no-clobber regressions and a run preflight execution guard; preserve normal external regular outputs and existing repository confinement.
- Retain Python 3.8+ support, protected source/release promotion and the independent real Native, effect, field and Product M5 qualification requirements.

### 8.0.36 source candidate
- Consume explicitly delegated independent AI review through one bounded, source/policy/validator-bound evidence contract in the existing review/archive and Harness flows; retain separate Spec and Quality verdicts and truthful AI identity.
- Require actual seven-dimension review evidence for this opted-in repository, preserve structural/freshness checks and N/A applicability, and invalidate review when the underlying evidence changes.
- Complete the three frozen historical source reviews using the canonical lifecycle while preserving original diffs, verification history and review limitations.
- Repair the public directory-backup restore with complete archive validation, private staging, target locking, atomic replacement and failure compensation; preserve original recovery material and executable negative cases.
- Preserve protected CI, supported Python versions, immutable releases and exact Root promotion. Delegated review does not create Native execution, effect measurements, longitudinal observations or Product M5 authority.

### 8.0.35 source candidate
- Preserve bounded, sanitized native campaign failure diagnostics after an actual failed run so hosted evidence remains available after the runner is removed.
- Separate diagnostic collection from conformance signing and promotion; retain failed/skipped stage outcomes and exact source identity without creating runtime, Owner or release authority.
- Cover absent, malformed, oversized and unsafe diagnostic inputs with deterministic regressions; upload only explicitly allowlisted diagnostic artifacts.
- Keep the Python 3.8/3.11/3.12 support matrix, immutable component release, exact Root promotion and all real Native, effect, field and human review requirements.

### 8.0.34 source candidate
- Separate trusted installed-source and candidate-source authority for cross-version installation plans, application and rollback; retain receipt, rendered inventory, path and backup integrity checks.
- Restore release rehearsal's complete previous-install, candidate-upgrade and rollback path, including the required manifest binding and previous file modes.
- Allow historical inventory reconstruction after target documentation contracts expire while retaining current freshness requirements for new installation, export and release operations.
- Add deterministic different-version CLI/release lifecycle and expiry regressions; align usage and command documentation with the existing Python 3.8+ support policy.
- Preserve signed native target trust, real Owner/effect/field evidence requirements and the distinction between software regression, component release and Product M5 qualification.

### 8.0.33 source candidate
- Update github/codeql-action init/analyze to reviewed full-commit SHA 6f2ac81f5cd81fe351a197ba0b00d91d03cd2aee (v4.39.0) from Dependabot's grouped workflow-actions PR.
- Preserve protected-main SemVer advancement, Python 3.8/3.11/3.12 full CI matrix, CodeQL extended queries, immutable component release and Root exact-source promotion requirements.
- No G21/G22/LTA-04, Harness Owner, Agent Value or Product M5 real qualification is implied by this workflow-only dependency maintenance.

### 8.0.32 source candidate
- Qualify the reviewed Dependabot Ruff 0.17.1 developer-tool pin, retaining the existing Python 3.8+ compatibility policy and all required cross-version CI jobs.
- Synchronize the single canonical SemVer source identity across manifest, package metadata, SDK, README, context, Software M5 campaign identity and version lock rather than bypassing the protected main version-advance gate.
- Preserve existing release provenance, immutable GitHub Release, historical Product M5 separation, and real G21/G22/LTA/Owner qualification boundaries. No paid inference or runtime campaign is started by this update.

### 8.0.31 source candidate
- Restrict privileged component publication to successful protected-main workflow-run callers; retire direct tag-push and manual branch-dispatch entrypoints.
- Require exact version tag, protected-main Git ancestry and successful same-SHA push/main CI for both current release and historical orphan repair. Repair cannot borrow another commit's CI evidence.
- Preserve immutable release asset/digest verification, automatic repair, Python 3.8+ support, and separation from Product M5, G21/G22, LTA-04 and human Owner review.

### 8.0.30 source candidate
- Reject unhashable, malformed and duplicated native target or Agent Value trust registry scope identifiers through stable managed ManifestError paths; maintain fail-closed validation before set-based deduplication.
- Add negative regressions for nested arrays/objects, invalid target identifiers, and duplicate scopes. Trust registries remain empty/disabled by default; real G21/G22 evidence and Owner qualification stay independently pending.
- Retain the Python 3.8+ support contract, interpreter-specific dependency pins, multi-Python CI and versioned release requirements; do not run or authorize paid model campaigns.


### 8.0.29 source candidate
- Parse the native G21 authority registry with the existing bounded strict JSON decoder, rejecting duplicate nested keys and nonfinite values instead of accepting last-key-wins JSON.
- Bind both native and Agent Value trust registry leaves to regular-file-only descriptor reads; reject in-repository manifest-directory symlink aliases before canonical path resolution.
- Add filesystem and ambiguous registry negative tests without activating any authority or changing the G21/G22 real runtime evidence requirement.
- Preserve the existing Python 3.8+ compatibility contract, exact CI/signature/release governance, and separate Product M5 and human Owner qualifications.


### 8.0.28 source candidate
- Apply one timeout across the launcher exit and both asynchronous output drains; an exited process with a pipe-holding grandchild cannot produce a late PASS after the declared deadline.
- On timeout, output overflow or cancellation, terminate the POSIX process group even when the launcher has already exited; cancel and join pending readers with bounded parent reaping.
- Add a real subprocess/grandchild negative regression and a maintained runtime runbook. Keep signed native G21, real model effect G22, Harness Owner review and Root LTA-04 independently blocked until authentic evidence exists.
- Preserve Python 3.8+ compatibility; legacy interpreter retirement remains separately reviewed in issue #208.


### 8.0.27 source candidate
- Correct native semantic `stream=combined` joining to use an actual LF between stdout and stderr. Add a negative regression distinguishing LF from a literal backslash-n sequence.
- Reject existing output leaf symlinks before resolving paths, and reject in-repository symlink path components even when their targets remain under the managed root. Add no-clobber regressions; retain separate runtime, signature, and product qualification boundaries.
- Keep existing Python 3.8+ declared compatibility for this patch; legacy interpreter retirement needs an independently reviewed consumer impact plan, not an unannounced breaking change.

### 8.0.25 source candidate
- Reuse the compiled, version-pinned packaged Trace Summary v2 and Run Evidence Composition v1 validators within one Python process. Explicit caller-provided schemas and custom schema file paths are never cached.
- Keep public schema loaders returning independent JSON dictionaries; preserve privacy, authorization, native/field evidence and guardrail validation.
- Add custom schema mutation/reload regression (isolated local Python 3.13 source run: 35/35 tests in 5.94 seconds versus 34/34 in 22.14 seconds before this change; not a real runtime effect claim).
- CI must independently verify Python 3.8/3.11/3.12 and immutable exact-main Release evidence.
- Separate deterministic Harness readiness self-checks from live Owner freshness: the real 90-day attestation expired on 2026-10-17 and must remain partial/exit-2 until a human Owner re-verifies; do not fake a refreshed timestamp or downgrade production gates.

### 8.0.24 source candidate
- Enforce full Python 3.8/3.11/3.12 contract and regression matrix success through the existing `deterministic-eval-package` required ruleset check. Skipped or failed matrix legs cannot leave the merge gate green.
- Keep the existing official Python 3.8+ support range; do not need a new ruleset context, duplicate test run, or a shadow authority. The package job now runs after the supported-version matrix, with `always()` preserving an explicit failed status.
- Add mutation regression for missing matrix dependencies, missing fail-closed `always()` and weakened Python 3.8 coverage; no runtime conformance or Agent effect improvement is claimed.

### 8.0.23 source candidate
- Align three historical Skill change packages with the existing solo-maintainer Owner-or-independent-reviewer semantic review policy. Empty original GitHub PR review arrays are observations, not invented mandatory second-human approval failures.
- Preserve actual human Owner Spec/Quality verdict and risk disposition as pending; source CI/Release and G21/G22/LTA external results never substitute for approval.
- Extend the existing change-governance regression for the Owner/reviewer alternative, without adding any Skill, matcher, authority, external dependency or runtime behavior.


### 8.0.22 source candidate
- Reconcile canonical change governance records for the three already released 8.0.19/8.0.20/8.0.21 selective Skill improvements: proper requirement/delta/acceptance/task/verification mapping, checklist and real GitHub CI/Release evidence.
- Mark actual source verification separately from missing independent human review; keep review-passed/archive disallowed without true reviewer evidence and keep G21/G22/LTA unchanged.
- Make the existing change-governance regression check these three durable packages without adding a new gate, alternate lifecycle or external dependency; retain source identity and Root exact-promotion policies.


### 8.0.21 source candidate
- Clarify eight near-neighbor Skill descriptions for native name/description discovery; preserve existing triggers, non_triggers, runtime router and Skill Content v2 authority.
- Add deterministic source-level description vocabulary/exclusion preflight to the existing trigger matrix; no new matcher or paid model calls.
- Reduce every changed SKILL.md UTF-8 entry size rather than loosening profile context ratchets; distinguish CI/static metadata evidence from authenticated native host and real effect measurements.

### 8.0.20 source candidate
- Derive risk-conservative E0/E1/E2/E3 execution effort from the existing public matcher route and Skill v2 effect boundaries, never granting additional mutation or device/release authority.
- Keep E1 constrained to explicitly labeled low-risk local workspace changes and the existing minimal valid requirements/design/tasks contract.
- Strengthen debugging/review with bounded counterexample checks, interface design with conditional domain/deep-module criteria, and embedded benchmarking with workload validity, A/B/A/B and measured uncertainty.
- Add deterministic Python 3.8-compatible policy/falsification/benchmark contract tests; do not claim real model, cost or field improvements without trials.

### 8.0.19 source candidate
- Add deterministic whole-catalog Skill competition, near-neighbor, local negation and abstention replay to the existing production matcher test path; no new route authority.
- Preserve source-only versus actual model behavior qualification: tests establish deterministic routing checks, not task success or Token savings.
- Keep Python 3.8 compatibility and existing one-primary, Skill Content v2, effect and release gates unchanged.

### 8.0.6 source candidate
- Re-review existing OpenCode, OWASP taxonomy and five Anthropic official sources against current documents before renewing their 90-day freshness declarations.
- Describe Claude skill description metadata as recommended upstream while retaining ADK's stronger local portability requirements.
- Record the unavailable OWASP guide download and the official taxonomy-only review basis; retain static target, method-only adoption and independent runtime/field/owner qualification boundaries.
- Advance synchronized source version and campaign identity; source verification does not establish signed release, root adoption or model qualification.

### 8.0.5 source candidate
- Reuse one Manifest per validation call and reuse schema success only for unchanged data/schema/validator identity; observe nested mutations, schema drift and filesystem changes.
- Compile identical schema bytes once per process with a bounded cache, independent of fixture location, preserving source-specific error diagnostics.
- Load CLI domains on demand and use only safe YAML constructors, with corpus equivalence and pure-parser compatibility checks.
- Block downstream strict governance on invalid version identity without claiming PASS; valid identity still executes every governance check, with separate asset and governance results.
- Preserve all quick tests and existing timing limits. Source performance evidence does not establish runtime or product qualification.

### 8.0.4 source candidate
- Inspect one bounded regular-file archive snapshot; bind contract parsing, extraction and artifact SHA to the same bytes instead of reopening a mutable path.
- Bound compressed/decoded bytes, member count/size/name and hidden header read requests; account for skipped payload and gzip padding/concatenated streams, and verify CRC at EOF.
- Inspect required JSON members once without unbounded getmembers inventory; retain schema, order-independent valid members and existing digest semantics.
- Preflight actual release extraction before destination creation and strictly decode its release manifest; retain prior path/type/duplicate/root checks. Resource budgets do not replace OS CPU/memory limits or establish runtime/model/product qualification.

### 8.0.3 source candidate
- Reject duplicate keys, non-finite values, excess JSON bytes/depth and unsafe file leaves in target contracts and promotion evidence; preserve strict archive manifest decoding under the existing 8 MiB bound.
- Hash and decode native target receipts from one bounded regular-file descriptor read, preserving original paths so root checks cannot erase leaf symlinks.
- Publish promotion evidence atomically with explicit public 0644 permissions and unchanged sorted JSON bytes; retain previous output on failure.
- Preserve schemas, signature identities and qualification boundaries; local tests do not establish signed release, live adoption or model gains.

### 8.0.2 source candidate
- Share bounded object JSON encoding and random exclusive temporary publication across installation, campaign persistence and target lock metadata; publish public release checksums with explicit 0644 permissions.
- Reject unreadable campaign output before filesystem mutation and read campaign/lock documents through strict regular-file descriptors.
- Reject non-finite or malformed lock waiting parameters and metadata, and treat signal-permission denial as evidence of a live owner instead of permitting lock clearance.
- Preserve normal schemas, lock ownership, private document permissions and rollback boundaries; source validation does not establish release, runtime adoption or model/product qualification.

### 8.0.1 source candidate
- Publish install plans and receipts through exclusively created random temporary files in the destination directory; flush/fsync/close before replacement and clean only the newly created temporary file.
- Preserve preexisting predictable `.tmp` files, links and FIFOs, reject unsafe output leaves, and keep existing JSON budgets and installation rollback behavior.
- Publish these documents with private POSIX permissions (0600); parent-directory control, concurrent same-user writers and crash recovery remain caller responsibilities.
- Advance source projections together; source tests do not establish signed publication, consumer adoption, model gains or product qualification.

### 8.0.0 source candidate
- Breaking: maintenance cleanup/optimization is report-only; unreviewed `--apply` returns blocked with exit 2. Consumers must migrate to `adk-maintenance-plan/v1`, `status=planned`, `applied=false`; no automatic deletion or chmod is available.
- Inventory only `.cache` and `dist`, preserve protected directories, bound entries and nesting, and traverse opened directory descriptors without following replacement symlinks. Unsupported safe-descriptor platforms fail closed.
- Parse installation plans/receipts using bounded strict JSON and descriptor-checked regular-file input; reject duplicate keys, non-finite numbers, excess bytes/depth and leaf link/FIFO replacement before target locking or writes.
- Apply the same JSON budget to produced plans/receipts; conservatively preflight receipt size before asset writes and check actual output before publication so success never emits an unreadable receipt.
- Fail runtime-boundary scans on scanner errors and make performance report `written` reflect actual output. These local contracts do not establish model gains, release qualification or live adoption.

### 7.14.2 source candidate
- Isolate runtime-bundle test Git environments, hooks, templates and automatic maintenance; retain reproducible builds and dirty-source rejection.
- Restore deterministic hostile-input regression coverage without ignoring temporary-directory cleanup failures.
- Advance source-version projections before protected-main integration; the original cleanup writer remains unproven, and this entry does not declare release or deployment.

### 7.14.1 source candidate
- Fail strict non-quick validation early when existing source-version projections are missing or inconsistent; preserve quick behavior.
- Accept valid linked Git worktrees in the file-mode gate while rejecting accidental discovery of a parent repository.
- Isolate negative regression fixtures from source symlinks and user checkout hooks; keep inventory and chmod authorization boundaries unchanged.
- Advance all source-version projections together; this candidate does not declare signed promotion, deployment, or product qualification.

### 7.14.0 source candidate
- Add bounded strict JSON parsing and deterministic tool-effect boundary rehearsals without model or executor calls.
- Split official-document governance into typed read-only stages and isolate regression Git fixtures across supported Python versions.
- Advance source identity before protected-main integration; this candidate does not declare promotion, runtime deployment, or product qualification.

### 7.13.0 source candidate
- Allow consumer repositories to own runtime campaign contracts and task sets under an explicit bounded `--campaign-root` while keeping ADK implementation identity pinned to the ADK source.
- Fail closed when campaign contracts/tasks escape the governed root or when the supplied campaign root is missing, unsafe, or a symlink.
- Propagate the bounded root through plan, run, check, certify and effect materialization without adding a compatibility alias.

### 7.12.5 source candidate
- Remove the retired fallback-sunset tombstone, matrix and dedicated regression after the runtime compatibility path was already hard-cut.
- Keep current fallback observability and supported Python-version compatibility unchanged; this release is subtraction-only.
- Advance source identity from 7.12.4 to 7.12.5 so protected-main source changes never reuse an immutable release identity.

### 7.12.4 source candidate
- Freeze the Agent Value receipt test clock so its fixed fixture remains valid across calendar time.
- Keep an explicit regression that rejects receipts beyond the production 30-day freshness window.
- Advance source identity from 7.12.3 to 7.12.4 for the protected PR version gate; the failed 7.12.3 main CI and absent release remain historical evidence.

### 7.12.3 source candidate
- Bind runtime evaluation reports to the selected task sequence, exact requested and observed model, manifest identity, and bounded unknown-cost approval.
- Strengthen external reference identity, evaluation evidence, and governance checks while keeping Python 3.8 contracts and regression coverage.
- Reduce Skill trigger matrix quick-test overhead without dropping the full behavior matrix.
- Advance source identity from 7.12.2 to 7.12.3 for the protected PR version gate; this entry does not declare a release or product qualification.

## v7.5.0 (2026-09-25)

### Managed Agent Value evidence trust
- Add an owner-reviewed Agent Value trust registry with no enabled authorities by default.
- Add a digest-pinned Sigstore/cosign verifier for runtime/field invocation receipts.
- Bind verifier decisions to the enabled contract authority, evidence layer, runtime target, canonical receipt digest, signature bundle digest, certificate identity/issuer, and verifier binary digest.
- Keep the canonical Agent Value contract disabled and non-production; synthetic wiring can prove managed receipt validation and measurement emission but cannot create production quality or lifecycle authority.
- Add full/quick regression coverage for registry defaults, runtime measurement flow, and scope/digest/bundle/binary/signature fail-closed behavior.


## v7.4.1 (2026-09-25)

### Native project discovery correctness
- Run native campaign stages from an isolated project root instead of the rendered target config directory.
- Place Claude Code campaign skills under project `.claude/skills/` and OpenCode campaign skills under project `.opencode/skills/`, matching their reviewed native discovery locations.
- Preserve HOME-based authentication when requested instead of redirecting Claude's user config/credential directory to the temporary campaign bundle.
- Add a reviewed, freshness-bounded target-layout manifest and cross-target regression that fails if campaign execution drifts back to a non-native temporary layout.


## v7.4.0 (2026-09-25)

### Native campaign execution and receipt finalization
- Add typed native campaign plan/evidence contracts and a public prepare/run/finalize CLI.
- Freeze source contract, skills bundle, runtime binary/version, trust authority/backend and independent stage command digests before execution.
- Run a bounded version probe plus discovery/load/trigger in one isolated bundle with a minimal environment and no persisted raw command/output content.
- Emit the existing native conformance receipt only after all stages pass; failed/blocked campaigns cannot finalize.
- Produce a future runtime target-contract candidate while refusing direct overwrite of the active contract; signature, managed trust registry binding and owner promotion remain separate.


## v7.3.0 (2026-09-25)

### Managed native conformance trust
- Add an owner-reviewed native conformance trust registry and digest-pinned cosign verifier adapter.
- Bind runtime receipt trust to target policy backend, trusted authority, allowed target, canonical receipt digest, signature bundle digest, certificate identity/issuer, and verifier binary digest.
- Inject the managed verifier automatically from the production target-contract loader only for runtime conformance; static targets remain unchanged and no authority is enabled by default.
- Keep missing registry entries, missing cosign, digest drift, signature failure, target/backend mismatch and receipt drift fail-closed.


## v7.2.0 (2026-09-25)

### Profile context and source-layout observability
- Add deterministic profile-level context footprint accounting that separates always-visible entry bytes from deferred references/scripts/assets.
- Add profile-to-profile deltas without treating byte or heuristic token counts as quality scores or provider tokenizer measurements.
- Add isolated direct-target source discovery/load probes over actual exported files and digests; keep native runtime certification explicitly out of scope.
- Wire both capabilities into the public CLI and quick/full regression suites while preserving existing token/context and target conformance authorities.


## v7.1.0 (2026-09-25)

### Repeated trial evidence
- Add bounded `adk eval compare-trials` over the existing single-trial comparator and Run Evidence validator.
- Bind complete task/trial populations, independent run IDs, control declarations and asset interventions.
- Report task-clustered paired uncertainty, reliability decomposition, explicit missing metrics and inconclusive outcomes.
- Preserve test-only evidence scope; declared controls and timestamps are not native attestations or release authority.
- Add schema/packaging/CLI integration and deterministic negative regressions without an executor or compatibility shim.


## v7.0.32 (2026-09-24)

### Release artifact authority hard cut
- Route release assembly, publishing and rehearsal through a private module boundary to `distribution.release_artifacts` instead of named private imports.
- Stop exposing artifact extraction, source-identity and checksum helpers from `agent_dev_kit.release`; migrate Software M5 tests to the true artifact authority.
- Add focused and AST ratchets preventing release-artifact authority leakage back through the release orchestration module.
- Preserve release build, runtime-bundle, publish and rehearsal behavior and output contracts; no release artifact format or validation semantics change.


## v7.0.31 (2026-09-24)

### Campaign model authority hard cut
- Remove the historical `campaign._load_json_object` monkeypatch compatibility seam and route campaign contract loading directly through `campaign_model`.
- Stop re-exporting campaign-model schemas, regexes, loaders, helpers and Markdown projection through `campaign.py`; keep `campaign.py` focused on campaign execution/check orchestration.
- Migrate Evaluation CLI and Software M5 tests to the true model authority and add focused plus AST ratchets preventing the facade from returning.
- Preserve campaign contracts, execution semantics, budget logic, result validation and report shapes; no runtime evaluation math changes.


## v7.0.30 (2026-09-23)

### Agent Value receipt bounded context
- Extract privacy-bounded invocation receipt validation into `agent_value_receipts.py`, leaving `agent_value_contracts.py` focused on static Agent Value contract and policy semantics.
- Move `RECEIPT_SCHEMA_VERSION`, `EvidenceVerifier` and `validate_receipt` to the receipt authority without retaining compatibility aliases.
- Route Agent Value orchestration and run-evidence validation directly to the receipt bounded context while keeping contract loading/validation on `agent_value_contracts`.
- Enforce one-way receipt-to-contract dependency through a private module boundary and add focused plus AST ratchets preventing authority leakage in either direction.
- Preserve receipt schema, freshness, privacy, evidence-authority and retirement-signal semantics; no runtime or measurement behavior changes.


## v7.0.29 (2026-09-23)

### Installation bounded-context hard cut
- Replace the 27 KB `installer.py` monolith with explicit `installation_contract`, `installation_plan` and `installation_transaction` bounded contexts.
- Keep receipt/path/time contract primitives independent; make plan construction/validation depend only on the contract; make apply/rollback depend on the validated plan and contract.
- Bind `delivery_cli` directly to plan and transaction authorities and physically retire `installer.py` instead of keeping a re-export shim.
- Add focused and AST architecture ratchets for owner completeness, dependency direction and monolith retirement.
- Preserve install plan v2, receipt v3, locking, rollback, backup/recovery and CLI semantics; no compatibility alias is retained.


## v7.0.28 (2026-09-23)

### Delivery CLI bounded context
- Move `export`, `target`, `install`, `lock` and `release` command handlers out of the public `cli.py` router into a dedicated `delivery_cli.py` bounded context.
- Reduce public CLI coupling by removing direct dependencies on compiler, installer, locking, release and target implementation modules.
- Preserve all command arguments, output schemas, return codes and target-usage semantics through a single delivery delegation path.
- Add architecture ratchets requiring delivery handlers to stay out of the public router and preventing delivery implementation imports from leaking back into `cli.py`.
- Preserve delivery/runtime behavior; this is a structural dependency-direction change with no compatibility shim.


## v7.0.27 (2026-09-23)

### Release asset integrity audit hardening
- Fix immutable-release continuity audit to read release assets from the dedicated `/releases/{id}/assets` endpoint instead of the embedded `release.assets` field.
- Preserve exact asset-set, immutable release, annotated tag, tag-to-source-version and self-heal checks without weakening release integrity policy.
- Add hosted-workflow hygiene ratchets that require the dedicated asset endpoint and forbid relying on the embedded assets field.
- This addresses the observed v7.0.26 case where publication verified all three assets and the dedicated assets endpoint returned them, while the release-by-tag response exposed an empty embedded assets array.


## v7.0.26 (2026-09-23)

### Agent Platform CLI authority hard cut
- Remove named Agent Platform primitive imports from `agent_platform_cli.py`; keep `agent_platform.py` as the sole Python authority for platform maturity, profile resolution, evidence validation, loop policy, usage/ACI and target-conformance operations.
- Keep `devkit.sh platform ...` behavior unchanged by consuming the platform authority through a private `platform_domain` module boundary.
- Add focused negative assertions and an AST architecture ratchet preventing business primitives from reappearing in the CLI module namespace.
- Preserve platform contracts, runtime permissions, evidence semantics and CLI output schemas; no compatibility alias is retained.


## v7.0.25 (2026-09-23)

### Manifest contract CLI authority hard cut
- Remove `ManifestContract`, `canonical_manifest`, `load_canonical_manifest` and `load_contract` re-exports from the `manifest_contract.py` CLI namespace.
- Keep `agent_dev_kit.domain.manifest` as the sole Python authority for manifest loading and the canonical manifest contract.
- Keep `python -m agent_dev_kit.manifest_contract` as the stable CLI verification entrypoint.
- Add focused and architecture ratchets preventing Python consumers from importing domain authority through the CLI module.
- Preserve manifest.json SSOT validation and CLI output semantics; no compatibility alias is retained.


## v7.0.24 (2026-09-23)

### Evaluation runtime authority hard cut
- Remove the legacy `evaluation.py` re-export surface for task loading, deterministic evaluation, runtime version/metrics parsing and report comparison owned by `evaluation_runtime.py`.
- Keep `evaluation.py` focused on opt-in Codex/Claude runtime orchestration, runtime planning and report rendering while consuming runtime helpers through a private module boundary.
- Migrate Evaluation CLI, doctor and campaign-model consumers directly to `evaluation_runtime`; keep campaign execution on `evaluation.run_runtime/runtime_plan`.
- Update Software M5 regression coverage and add architecture ratchets that reject named runtime-helper re-exports or consumers importing them through `evaluation`.
- Preserve task schemas, deterministic metrics, runtime permissions, budgets, timeouts and execution semantics; no compatibility alias is retained.


## v7.0.23 (2026-09-23)

### Agent Value contract authority hard cut
- Remove the legacy `agent_value.py` re-export facade for contract schema identities, contract loading, contract validation and receipt validation.
- Keep `agent_value.py` focused on measurement emission and CLI orchestration while consuming `agent_value_contracts.py` through a private module boundary.
- Migrate effect comparison, run-evidence composition and focused tests to import contract operations directly from `agent_value_contracts`.
- Replace the legacy-export stability test with a negative ratchet and add an architecture scan that forbids contract-authority imports from `agent_value`.
- Preserve Agent Value schemas, receipt semantics, evidence verification and measurement behavior; no compatibility alias is retained.


## v7.0.22 (2026-09-23)

### Trace-summary v2 hard cut
- Remove `adk-workflow-trace-summary-v1` as an active trace-summary contract and migrate macro-eval, stored-session and regression-case governance onto the canonical v2 contract.
- Remove the retired `goal` / `next_goal` compatibility sentinels from the v2 schema, packaged schema and typed emitter; retain only `goal_ref` / `next_goal_ref`.
- Bind Claude Code and OpenCode target contracts plus the disabled OTel GenAI mapping adapter to `adk-workflow-trace-summary-v2`.
- Replace legacy official-governance requirements with v2-native field checks and add negative ratchets preventing the v1 contract or sentinel fields from returning.
- Preserve privacy defaults, disabled hosted export, runtime enablement boundaries, pinned OTel upstream revision and the explicit per-run emitter semantics.


## v7.0.21 (2026-09-22)

### Effect evaluation bounded context
- Extract deterministic source/test effect evaluation into `effect_evaluation.py`, leaving `evaluation.py` responsible for opt-in real-runtime routing execution and reporting.
- Route the Evaluation CLI and focused effect regression directly to the new authority while preserving the existing runtime helper surface in this bounded change.
- Ratchet ownership so runtime evaluation cannot reacquire `run_effect_eval`, the effect evaluator cannot depend back on runtime evaluation, and the CLI must consume the effect authority directly.
- Reduce `evaluation.py` from about 27 KB to about 16.6 KB plus a focused 10.7 KB effect context without raising architecture limits or adding a compatibility/support shim.

## v7.0.20 (2026-09-22)

### Execution-policy bounded contexts
- Split deterministic event-state reduction into `execution_policy/reducer.py` and gate/policy evaluation into `execution_policy/decision.py`.
- Keep the canonical `agent_dev_kit.execution_policy` public API unchanged while hard-cutting the internal `engine.py` monolith instead of retaining a compatibility shim.
- Add an architecture ratchet that enforces exclusive reducer/decision ownership, forbids cross-import coupling, and requires the public namespace to compose both authorities directly.
- Preserve runtime-control schemas and decision semantics while creating room for future tracing, termination and evidence-policy evolution without regrowing a single hotspot.



## v7.0.19 (2026-09-22)

### Harness tool and permission bounded context
- Extract MCP configuration, secret-reference, dependency-pin and permission-boundary evaluation into `readiness_tools.py`.
- Keep Harness orchestration, context/spec/state/verification/recovery/freshness evaluation and report rendering in `readiness.py`.
- Add a one-way bounded-context ratchet so the orchestrator consumes `readiness_tools` while the tool/permission authority cannot depend back on the orchestrator.
- Reduce the readiness hotspot from about 28 KB to about 18 KB + 11 KB without raising architecture limits or adding support shims.


## v7.0.18 (2026-09-22)

### Repository evaluation bounded context
- Split repository contract/task loading and deterministic plan generation into `repository_evaluation_contract.py`.
- Keep result validation, metrics and certification in `repository_evaluation.py`, with a one-way certification-to-contract dependency.
- Migrate Evaluation CLI directly to both typed authorities and ratchet the architecture boundary against contract/plan logic flowing back into certification.
- Reduce the repository-evaluation hotspot from about 28 KB to two bounded contexts of about 15 KB and 13 KB without raising architecture limits or adding compatibility shims.


## v7.0.17 (2026-09-22)

### Campaign analysis bounded context
- Split campaign statistics and result validation from runtime campaign orchestration into `campaign_analysis.py`.
- Reduce `campaign.py` from 29,973 bytes to about 22 KB instead of raising the 30 KB architecture budget.
- Keep the extracted analysis module small and dependency-local; no generic support module or public compatibility shim is introduced.


## v7.0.16 (2026-09-22)

### Reusable release CI-evidence wiring fix
- Preserve the GitHub workflow-run identifier as a numeric reusable-workflow input instead of coercing the event field through an incompatible string contract.
- Give both current-release and orphan-repair callers the `actions: read` permission floor required by the canonical reusable release workflow.
- Keep CI-evidence reuse exclusive to the current successful-main release path; orphan repair still performs full regression.


## v7.0.15 (2026-09-22)

### Verified-main release regression reuse
- Let the canonical release workflow independently verify an exact successful push-to-main `agent-dev-kit-ci` run before reusing its full-regression result.
- Keep strict validation, static/security/release checks in the release job, run the quick regression smoke only on that verified path, and retain the full regression suite for direct tags, manual dispatch, and orphan-release repair.
- Pass the triggering successful-main CI run ID only from the current release-tag-promotion path; historical repair remains fail-closed and fully revalidated.


## v7.0.14 (2026-09-22)

### Manifest format SSOT
- Bind format/CRLF/tab checks to canonical `manifest.json` instead of the retired `manifest.yaml` path.
- Add a regression ratchet that rejects any return of the retired YAML path in the format gate.


## v7.0.13 (2026-09-22)

### Canonical profile coherence authority
- Retire the `scripts/check-profile-coherence.sh` shell alias and invoke `agent_dev_kit.profile_coherence_contract` directly from tests and usage documentation.
- Preserve both human-readable and summary-JSON validation paths, and ratchet the retired shell entrypoint against reintroduction.


## v7.0.12 (2026-09-22)

### Test registry closure
- Remove three unowned retired shell tests that targeted superseded manifest/skill-governance semantics.
- Register current GitHub-governance and typed skill-relationship tests in the full regression suite.
- Add a machine gate requiring every `tests/test_*.sh` file to be owned by the regression runner or a dedicated GitHub workflow.


## v7.0.11 (2026-09-22)

### Canonical Workflow IR authority
- Retire the unused `scripts/check-workflow-ir.sh` Python-launch wrapper; Workflow IR regression imports the canonical `agent_dev_kit.workflow_ir` authority directly.
- Ratchet Workflow IR regression and active-doc governance against reintroducing the retired shell entrypoint.


## v7.0.10 (2026-09-22)

### Canonical release validation authority
- Retire the unused `scripts/release-validate.sh` compatibility bounce; release workflows and operators use the canonical `scripts/devkit.sh validate --strict` path directly.
- Ratchet validation regression and active-doc governance against reintroducing the retired alias.


## v7.0.9 (2026-09-22)

### Canonical harness command authority
- Retire the pure `scripts/check-harness-readiness.sh` bounce and keep `scripts/devkit.sh harness readiness` as the only public Harness readiness command path.
- Move capability-health evidence to the canonical CLI, keep Harness behavior tests on the canonical entrypoint, and ratchet the retired wrapper against reintroduction.


## v7.0.8 (2026-09-22)

### Evaluation CLI bounded context and coupling ratchet
- Split Evaluation command parsing and dispatch into `evaluation_cli.py`, removing campaign/evaluation/repository-evaluation domain fan-out from the public CLI through a real bounded-context boundary.
- Restore Catalog as a direct typed `catalog_contract` dependency instead of placing domain dispatch inside the environment/I/O-only `cli_runtime` substrate.
- Hard-cut stale `software_m5_eval_contract_rc4.json` CLI defaults; campaign and certify commands now default to the single canonical version-neutral `manifests/software_m5_eval_contract.json`.
- Make the reviewed Python import fan-out limit an ADK-owned architecture gate so downstream consumers no longer discover this coupling regression first.


## v7.0.7 (2026-09-21)

### CLI dependency boundary
- Keep `adk catalog` on the typed `catalog_contract` authority while routing it through the existing `cli_runtime` substrate, so the public CLI no longer grows a new domain import for every hard-cut command.
- Ratchet catalog regression against direct `cli.py -> catalog_contract` coupling; this restores the reviewed consumer maintainability fan-out budget without reintroducing a shell wrapper or compatibility path.


## v7.0.6 (2026-09-21)

### Canonical catalog command authority
- Route `adk catalog` directly to `agent_dev_kit.catalog_contract` while preserving canonical ADK-root resolution outside the repository cwd.
- Migrate catalog tests, taxonomy checks, goal evidence and capability health to the canonical CLI/Python authority; retire `scripts/catalog-assets.sh` and ratchet the removed compatibility surface against reintroduction.


## v7.0.5 (2026-09-21)

### Governance freshness and maintenance closure
- Re-review the three fast-moving external ecosystem references whose freshness windows expired, preserving method-only/runtime-disabled boundaries instead of extending dates blindly.
- Remove the last conditional test consumer of the retired `scripts/validate-assets.sh`; standalone ecosystem regression now uses the canonical `scripts/devkit.sh validate --strict` path.
- Replace the obsolete OpenTelemetry GenAI 1.42.0 schema-URL claim with an exact upstream-revision snapshot while upstream still publishes no GenAI Schema URL.
- Fold the current Ruff 0.16.8 and CodeQL 4.38.1 patch updates into one versioned maintenance release so Dependabot does not accumulate permanently unmergeable no-version PRs.
- Make `pyproject.toml` the single authority for exact dependency versions; product-maturity regression now validates the required dependency/tool set and exact-pin shape instead of duplicating every version literal.

## v7.0.4 (2026-09-19)

### Canonical command documentation
- Restore Software M5 commands to the single active `manifests/software_m5_eval_contract.json` contract and remove the nonexistent version-suffixed path.
- Make release examples derive the canonical source version at execution time instead of embedding a historical SemVer/artifact name.
- Ratchet active command documentation against version-suffixed M5 contracts and hard-coded release versions so future SemVer upgrades cannot silently stale the operator surface.


## v7.0.3 (2026-09-19)

### Release bootstrap and self-healing
- Keep source-version/bootstrap verification stdlib-only so exact-tag identity checks cannot depend on package dependencies that have not been installed yet.
- Move full synchronized version projection verification after CI dependency installation while preserving tag->commit and source-version guards before install/build work.
- Add exact-tag/manual repair inputs and automatic v7+ tagged-but-unreleased discovery; successful main promotion audits annotated tags, source versions, immutable Releases and exact asset sets, then reuses the canonical release workflow to repair missing Releases without moving tags.
- Preserve the failed v7.0.2 annotated tag at its exact source commit and allow the new self-heal path to publish its missing immutable Release from that source.


## v7.0.2 (2026-09-19)

### Complete version identity projections
- Move version verify/sync into typed `agent_dev_kit.versioning` and make the shell version manager a thin wrapper.
- Include the Software M5 campaign ID in synchronized source identity so the documented upgrade path cannot leave the repository in a guaranteed-failing state.
- Tighten canonical SemVer validation, align release checks with the same identity authority, and keep current documentation neutral to repository visibility.


## v7.0.1 (2026-09-19)

### Pre-merge release identity
- Require every pull request merged into protected `main` to advance source SemVer relative to its exact base before the required `contract-py3.11` check can pass.
- Centralize SemVer precedence in typed `agent_dev_kit.versioning`; release rehearsal and `version-manager compare` consume the same authority.
- Align documentation with the auto-promotion model: persistent main/release divergence is a release blocker rather than an expected steady state.


## v7.0.0 (2026-09-19)

### Release identity hardening
- Promote post-`v6.0.0` breaking cleanup under a new major SemVer identity instead of reusing the immutable 6.0.0 tag.
- Release promotion now fails closed when the source version tag already points to a different commit, creates annotated tags for new versions, and publishes a GitHub Release from the exact validated artifact bundle.
- Existing immutable tags, including `v6.0.0`, are never moved or rewritten.


### Active documentation and projection authority
- Active-document governance now discovers maintained root/docs/runbook/architecture/reference/spec/workflow Markdown automatically instead of relying on a small hand-maintained whitelist.
- Repo-relative `scripts/` and `tests/` references in active docs must resolve to real files; external-project commands use explicit repository/workspace boundaries instead of masquerading as ADK-local paths.
- Historical provenance has one explicit lifecycle exception; adding a historical marker to any other active document fails closed.
- Catalog, workflow matrix and routing matrix are deterministic manifest/frontmatter projections with byte-for-byte drift checks; volatile generation timestamps are removed.
- Current runtime documentation derives active target claims from `manifest.json`; retired Hermes runtime claims and retired validation/matcher/Runtime Control entrypoints are removed from current operational guidance.

### Stable governance-test naming hard-cut
- Renamed the active product-maturity gate to `test_product_maturity.sh` and removed the stale v5 identity from its pass contract.
- Renamed Skill Governance coverage to `test_skill_governance*`, restored it to both quick and full regression suites, and ratcheted the retired v3 entrypoints.
- Removed the no-op `quality-gate-check.sh --strict` compatibility flag; retired use now fails closed instead of being silently accepted.
- Runtime compatibility runbook now derives its target claims from the canonical manifest, removes the retired Hermes target claim and dead verification commands, and is covered by active-doc regression.
- Platform workflow file/display identity is stabilized as `platform`; the job context `platform-vnext` remains intentionally frozen because the active `main` ruleset requires that exact status context.

### ExecutionPolicy Python naming hard-cut
- Renamed the public execution-policy exception from `RuntimeControlError` to `ExecutionPolicyError`; no Python alias is retained.
- Renamed execution-policy regression entrypoints to `test_execution_policy*` while preserving all frozen `runtime_control.*` wire/schema identities.
- Added negative regression coverage so the retired Python symbol and test entrypoints cannot return.

### Validation CLI hard-cut
- Removed the legacy `scripts/validate-assets.sh` shim; `adk validate` now owns typed validation and strict governance orchestration directly.
- Strict summary JSON and process exit status now derive from the same aggregated failure set, preventing a pass JSON from preceding a later governance-gate failure.
- Validation tests, usage guidance and token-budget governance now target the unified CLI and reject reintroduction of the retired shim.

### Canonical matcher authority
- `agent_dev_kit.matcher` now owns Skill Content v2 eligibility, selection-group promotion, effect ceilings and escalation semantics; the old deterministic implementation is internal-only as `_matcher_kernel`.
- Deterministic evaluation, runtime evaluation, CLI routing, phase context and Skill relationships all consume the same matcher authority.
- Retired `matcher_vnext.py`, active `content-architecture-vnext` checker/fixture paths and the `skill_runtime_role` result alias are removed.
- Matcher results expose canonical `runtime_role` and typed `escalation_effects` arrays; Software M5 route-031 now expects its same-group primary `adk-requirements-triage`.

### Match CLI hard-cut
- Removed the standalone `scripts/skill-match.sh` wrapper; all matcher calls now route through the unified `adk match` command.
- Matcher root discovery and argparse identity no longer depend on the retired shell path.
- Match regression and token-context governance tests now exercise the same public CLI surface used by operators.

### Agent Platform stable surface
- Public Platform operations move to the unified `adk platform` command and stable `agent_dev_kit.agent_platform` implementation.
- Retired `platform_vnext.py`, `platform_vnext_cli.py`, `platform-vnext.sh` and `test_platform_vnext.sh` are physically removed.
- Contract registry producers bind to the stable module identity. The workflow file/display identity is `platform`; only the job/check context `platform-vnext` remains frozen because the active `main` ruleset requires that exact status context.

### Shell zero-compat follow-up
- Remove the deprecated `quality-gates.sh` delegate, removed fallback-sunset executable tombstone, and repository-only `bin/agent-dev-kit` alias.
- Removed the retired asset-taxonomy shell shim; taxonomy validation now calls the canonical typed Python contract directly. Remaining shell governance launchers describe their JSON manifest query path as current ownership rather than compatibility shims.
- Active-doc regression centrally rejects retired compatibility paths from returning.

### Export zero-compat follow-up
- `scripts/convert-assets.sh` is removed. `adk export` via the unified CLI is the sole maintained export surface.
- The retired wrapper can no longer advertise or route the removed `hermes-agent` target.

### Installer zero-compat follow-up
- Transactional install/rollback accepts only `adk-install-receipt/v3`; receipt v1/v2 compatibility parsing and rollback branches are removed.
- `scripts/install-assets.sh` is removed. `adk install plan/apply/rollback` via the unified CLI is the sole maintained install surface.

### Zero-compat hard-cut follow-up
- Release rehearsal now accepts only the current strict source contract and release-manifest v2; the executable pre-contract bundle migration path and release-manifest v1 acceptance are removed.
- Software M5 evaluation uses one canonical `manifests/software_m5_eval_contract.json` bound to the current ADK source version; active rc2-rc7/v5 snapshot copies are removed.
- Release source-distribution inventory is fail-closed: every declared source path must exist, and stale `contexts/` / `NAVIGATION.md` inventory entries are removed.

## v6.0.0 (2026-09-18)

### Breaking compatibility cleanup
- `adk` is the single installed CLI. `match`, `phase-context` and `skill-relationships` all resolve through one Python command surface; compatibility console scripts and legacy command aliases are removed.
- Skill relationships are fully typed in `skill_relationship_contracts_v2.json`; `manifest.json` no longer carries `depends_on`.
- Phase context is fully semantic in `phase_context_contract_v2.json`; manifest phase-to-Skill path mirrors are removed.
- `agent_dev_kit.execution_policy` is the only Python execution-policy namespace; the 5.x `agent_dev_kit.runtime_control` facade is removed. Existing versioned wire-schema identities remain unchanged.
- Abandoned manifest physical-split readiness scaffolding is removed. The active manifest contract remains one canonical `manifest.json` with read-only in-memory composition checks.

### Governance
- Contract registry binds routing to `matcher_vnext`, phase/relationship contracts to v2 hard cuts, and execution decisions to `execution_policy`.
- Regression tests now reject reintroduction of legacy dependency metadata, phase path mirrors, retired Python aliases, and multiple installed ADK command surfaces.

## v5.1.0 (2026-09-12)

### Agent Platform vNext
- 收敛 Agent Platform vNext 的平台中立 primitives、Runtime Adapter/Control、Workflow IR、Trace/Eval 与 runtime bundle identity 证据链。
- 强化 direct target、external handoff 与 runtime certification 边界；不把 experimental target 误报为 native/certified。
- MCP 官方资料 freshness 统一由 canonical source 治理，避免平行时间戳和过期状态漂移。

### 治理与供应链
- 增加 Dependabot、CodeQL、dependency review，并保持 Actions SHA pin、最小权限、OIDC/Cosign promotion evidence 与 release provenance attestation。
- Branch GC 升级为 fail-closed exact-head 治理：merged PR head 与显式 reviewed ancestor 都必须在 DELETE 前重新验证；历史 CLI support 分支已由 exact-SHA ancestry proof 退役。
- 版本管理器迁移到 canonical `manifest.json`，并强制 `manifest.json`、`pyproject.toml`、`__version__`、`.version-lock` 与 README 发布身份同步。

### 成熟度语义
- 产品成熟度、ADK 组件发布成熟度和 runtime conformance 分离管理；不再用产品 M3/M5 术语表达组件版本状态。

### 发布边界
- `5.1.0` source candidate 只有在 exact-main fresh CI、signed promotion evidence、`v5.1.0` exact tag、tag-triggered release workflow 与 GitHub Release 均形成证据后才视为远端发布完成。


## v5.0.0-rc.2 (2026-08-30)

### 发布候选加固
- 发布制品默认绑定 clean Git commit、tree 与 source distribution digest；dirty 或非 Git 快照只能显式构建为不可发布制品。
- 本地 CI parity 使用稳定 source snapshot、双 Python 全量回归 receipt 和摘要输出，避免重复验证与无效日志消耗。
- 精确区分 legacy bundle 迁移和不兼容 target contract hard cut，保留 fail-closed 边界。

### 候选边界
- `rc.2` 替代 `rc.1` 作为当前候选身份；不改写 `rc.1` 历史，也不代表 tag、远端 Release、source-to-live 或 Software M5 field certification 已完成。

## v5.0.0-rc.1 (2026-08-30)

### 破坏性变化
- core Profile 收敛为平台中立资产；嵌入式能力仅由显式 Profile 承载。
- target contract 升级到 v2；routing、Workflow IR、Runtime Control 和运行证据合同切换到新版本，不提供隐式旧格式回退。

### 新增
- 增加 Workflow IR v2、Trace Summary v2、Evidence Graph、Run Evidence Composition 与 Effect Comparator。
- 增加 receipt 驱动的 Agent Value 生命周期，显式记录覆盖率、信任级别和评估窗口。
- 增加 native target conformance receipt、privacy reference 和显式 per-run trace emitter。

### 候选边界
- 本版本是本地 release candidate，不代表已完成双运行时 campaign、30 天 field pilot、tag、发布或 source-to-live。
- manifest 数据格式继续使用 `schema_version: 4.0.0`；产品发布版本和 manifest schema 版本独立演进。

## v4.0.0 (2026-08-24)

### Breaking
- Goal、Token、progress、checkpoint、retry、evidence 与 delivery gate 统一由唯一 Runtime Control Engine 决策。
- 删除独立 token monitor / execution guard 实现、CLI、schema 和兼容路径。
- Codex runtime 通过 pinned ADK package 使用 Engine；不保留 fallback、alias、dual-read 或 dual-write。

## v3.1.0-rc.7 (2026-08-02)

### 新增
- 增加 task-cost profile 与 CLI receipt，用有界字段表达任务复杂度、上下文预算、验证强度和归档候选要求。
- Knowledge Hub 上下文查询增加显式项目路由、分层 receipt、review SLA packet 与有界 capture summary。

### 改进
- Token 预算门禁区分 soft/hard limit，并为 AGENTS、Skill、Workflow 与 manifest 提供可解释余量。
- 根工作区门禁区分 `working-tree` 与 `release-clean`，开发态绑定同轮 fingerprint，发布态继续要求 ADK clean state。
- Codex 资产交付增加 plan v3 precondition、按需 workflow activation、成本投影和 already-applied no-op 收敛。

### 发布边界
- RC7 使用 checksum-bound RC6 artifact 执行本地升级、候选回滚和 RC6 hash 恢复演练。
- 本轮授权 source commit 与 push；不创建 tag、远端 Release，不提升 Knowledge Hub active 状态。

## v3.1.0-rc.6 (2026-07-31)

### 新增
- MCP `2026-07-28` protocol governance contract 经固定 Go SDK 的 schema、client/server、auth 和 rollback 证据后激活；runtime 与 Tasks、Apps、extensions 继续关闭。
- 嵌入式远程调试增加分层连通性、设备失联熔断、artifact/mutation gate 和 HIL 分阶段扩大合同。
- 目标架构报告支持由机器 SSOT 管理连续 G11+ 项目级优化条目。

### 发布边界
- RC6 通过 RC5 到 RC6 本地 artifact 升级/回滚演练建立新 release baseline。
- Codex source-to-live 未自动执行，保持独立 owner 授权门禁。

## v3.1.0-rc.5 (2026-07-19)

### 新增
- 增加平台中立 `skill_invocation` SSOT 和 direct-target mapping；Claude Code 支持 `explicit-only`，未核验等价字段的 target fail closed，Codex 继续由 external handoff adapter 承接。
- 增加 task-package v2 typed validator，区分 decision/research/prototype/implementation，并用 permission/exit gate 阻止探索票直接进入实现。
- 增加 architecture hotspot/YAGNI scope 与 prototype evidence provenance/retention 合同。

### 破坏性变化
- 删除 task-package v1 活跃合同与 reader，不补默认字段、不双写；所有机器消费任务包必须迁移到 v2。
- Codex Skill metadata 硬切官方嵌套 `interface` 结构；顶层 legacy metadata 与显式 `allow_implicit_invocation: true` 不再接受。

### 门禁
- 新增 invocation target mapping、未知 override、work-item 越权、prototype 缺 provenance、架构无理由扩域的正负回归。
- external source 只吸收方法，不安装、复制或运行 `mattpocock/skills`、Claude plugin、hook/MCP 或 in-progress Skill。

## v3.1.0-rc.4 (2026-07-19)

### 新增
- 增加 `external-practice-curator`、显式 opt-in 的 `adk-external-practice-absorption` 和 `external-practice-absorption` Workflow，统一承接 GitHub、GitLab、Gitee、OpenAI/Codex 官方、Anthropic/Claude 官方、微信公众号与人工证据的候选审查和独立决策 handoff。
- 增加 `research-intake` profile 的 Agent 默认 Skill 闭包，并保留 optional Skill 必须显式选择的安装边界。

### 破坏性变化
- 删除 `adk-intake-workflow`，不提供别名、warning wrapper 或双写兼容；调用方必须迁移到新的 candidate/decision/change 工作流。
- 外部实践 collector/curator 固定为 `read-only`、`report-only`，不得自批、自动复制、安装、提交、发布或写 live runtime。

### 修复
- file-mode 与 security inventory 在 live Git 工作树中跳过已删除路径的内容扫描，删除本身继续由 status、inventory 和 review 门禁负责；显式只读 inventory 仍对缺失文件 fail closed。
- Workflow 合同与 taxonomy 测试同步一等 Workflow 数量、optional closure 和 lifecycle 顺序。

## v3.1.0-rc.3 (2026-07-18)

### 修复
- 根工作区性能包装器现在执行 quick timing 的严格预算门禁；ADK quick suite 执行 quick manifest validation，把产品成熟度与 catalog/taxonomy 重型回归保留在 full（根性能包装器仍单独执行产品成熟度），避免重复工作并为 120 秒预算保留抖动余量。
- install manifest、Draft 2020-12 schema、copy-only installer 和用户文档统一；关键 routing、dependency、reference、context、change-set 与空 MCP 合同改为 typed fail-closed schema。
- Harness readiness 要求结构化权限边界，拒绝否定语境伪证据，并对未来或超过 freshness 窗口的验证日期输出 blocker。
- Python 打包元数据迁移到 PEP 639 SPDX license 表达式，并增加 Python 3.11/3.12 Docker 本地 CI parity runner：源码快照只读、固定非 root 身份、gates 无网络、dependency audit 独立联网，并核验 base/definition/image identity；本地结果不能替代 release provenance 或远端 CI 状态。

### 破坏性变化
- 发布支持基线提升到 Python 3.11+，运行依赖固定为 `PyYAML==6.0.3` 与 `jsonschema==4.26.0`；CI 最低版本同步到 3.11。
- 关键 nested manifest object 现在执行 typed schema 并拒绝未知字段；自定义 manifest 升级前需运行 `bash scripts/devkit.sh validate --strict`，修正错误类型，并把确需保留的产品级扩展迁移到顶层 `x-<name>` namespace。

## v3.1.0-rc.2 (2026-07-13)

### 修复
- direct target 输出改由 versioned `TargetContract` 与单一 `TargetAdapter` 生成；Claude Code/OpenCode 使用原生 `agents/<name>.md` 与 `skills/<name>/SKILL.md`，Hermes 明确为 Skill-only。
- Agent/Skill frontmatter 补齐目标必需字段、显式 Agent permission profile 和 `metadata.adk` provenance；Skill support directories 随主文件确定性导出。
- export/install 共用 renderer；export manifest 升级到 v2，install plan 升级到 v2，receipt 升级到 v3，并保留 v1/v2 receipt rollback 读取。
- install plan 绑定 active receipt SHA256、UUID、时区时间与 24 小时 TTL 上限；legacy fallback 演练会从保留的 rc.1 artifact 重装并比对 managed hashes。

### 门禁
- direct target 保持 `experimental`，只有真实 runtime discovery/load/trigger/permission smoke 完成后才允许提升 stable。
- manifest schema 升级到 3.1.0，并由 `jsonschema==4.23.0` 按 Draft 2020-12 实际执行。
- CI 增加 ShellCheck、Ruff、pip-audit 和 OpenSSF Scorecard；release build 校验 SPDX SBOM，并由 SHA-pinned `actions/attest` 生成 provenance。
- 性能基准增加 CLI cold-start、10x plan/I/O 与 peak allocation；effect eval 增加 24 个 OOD/adversarial route+safety+trace+outcome case，并要求 routing ablation 至少产生 0.1 的准确率差值。
- `3.1.0-rc.2` 修复 target conformance，不代表 M4/M5 或 terminal maturity 认证。

### 增强
- 新增 `adk-runtime-router` 核心技能，作为 adk-first 运行时路由入口，统一 primary/supporting/fallback 裁决。
- 新增 `adk-test-strategy`、`adk-code-review-loop`、`adk-parallel-agent-governance`、`adk-worktree-governance`、`adk-branch-closeout` 五个核心技能，减少对 Superpowers TDD/review/parallel/worktree/branch closeout fallback 的默认依赖。
- 扩充 `adk-requirements-triage` 与 `adk-systematic-debugging` 自然语言触发覆盖，降低真实任务漏匹配概率。
- 新增 `docs/reference/fallback-sunset-matrix.md` 与 `fallback-sunset-matrix.tsv`，跟踪 fallback 到 adk 原生能力的下线状态。
- 新增 `scripts/check-fallback-sunset.sh`、pilot 证据库和嵌入式优先模板，防止在缺少真实能力面证据时提前宣布 sunset。
- 调整 `adk-test-strategy` 为嵌入式优先、兼容通用工具链脚本的测试策略定位。
- 强化 fallback 下线门禁：逐行执行 `devkit.sh match --text`、校验命中 skill 属于等价能力、检查 active-fallback 复核日期，并输出 routing/profile/pilot/handoff/live replacement score。
- fallback 下线门禁新增 `--score-tsv` 与 `--summary-json`，并检查 pilot index 与 evidence 文件状态、章节是否一致。
- fallback 下线门禁新增 `live_requirement`、按状态评分阈值和 `scripts/pilot-readiness.sh` 独立 pilot 成熟度检查。
- 将 adk 定位修正为嵌入式全栈，覆盖 SoC、MCU、Linux、RTOS、驱动、组件、设备应用、上位机、产测诊断工具和交付验证，不扩展到通用 Web/互联网后端/云原生。
- 扩展嵌入式全栈范围为完整工程闭环：芯片/板级约束、启动链、BSP/rootfs、OS/runtime、验证、发布、量产和现场维护；新增 `adk-production-field-readiness` 承接量产/现场 readiness。
- 为 active-fallback 能力补充 discovery、子代理审查、skill 生命周期、长任务恢复和嵌入式全栈测试矩阵模板。

### 修复
- 生命周期文档移除未落地的 `adk-*workflow` 与 `adk lifecycle` 占位入口，改为当前 `scripts/devkit.sh` 真实命令。
- 维护文档统一使用 `adk-*` 技能名称，减少 Superpowers 迁移期命名漂移。

## v3.1.0-rc.1 (2026-07-13)

### 新增
- 新增 `doctor`、`lock`、`eval campaign/certify` 和 `release rehearse` 公共入口。
- 新增 60 任务、Codex/Claude、baseline/ADK、3 trials 的软件 M5 评测契约，固定模型、预算、重复试验和统计门槛。
- 新增 export/install/rollback/campaign 的 portable single-writer lock，支持显式状态检查和基于 lock ID 的人工清理。
- 新增 checksum 约束的本地 release 升级/回滚演练，校验 top/source manifest、receipt 和受管资产 hash。

### 改进
- 将确定性 matcher 收敛为一次结构化加载的 Python core，保留 `skill-match.sh` 参数、输出和退出码兼容。
- campaign 结果逐任务原子落盘，支持 resume，并绑定 manifest、contract、tasks、frozen plan、runtime 版本、模型和 record hash。
- Claude 主调用与一次重试的最坏费用受 `$150` 总上限约束；重试的 latency、token 和 cost 全部进入非回退门禁。
- 安装 receipt 升级为 `v2`，校验 receipt、替换备份和前序 receipt 的 SHA256，同时保留 `v1` 升级回滚兼容。
- runtime 调用增加有界超时和异常归一化；writer lock 禁止清理仍存活 owner，export 双重故障保留人工恢复目录。

### 成熟度边界
- `3.1.0-rc.1` 是 M5-ready release candidate，不代表已认证 M5 或 terminal maturity。
- 最终 `3.1.0` 仍要求 30 天试点、至少一个独立真实软件仓、第二位 operator、双 runtime campaign 和完整 field evidence。

## v2.9.0 (2026-05-17)

### 破坏性变更
- 移除重复调试技能 `adk-diagnose-loop`，统一由 `adk-systematic-debugging` 承接诊断闭环。
- 移除重复产物门禁 optional skill `adk-artifact-gated-lite`，统一由核心 `adk-artifact-gating` 承接高风险门禁。
- Codex 交付硬切换为 `agent-dev-kit -> ~/codex -> ~/.codex`，禁止直接安装到 `~/.codex`。

### 增强
- manifest 新增一等 `workflows` 与显式空 `mcp_servers` 声明。
- Codex handoff 新增 `workflows.json` 与 `mcp_servers.json` manifest fragment。
- 严格校验新增 context layer 路径、workflow 声明和 SKILL.md 入口长度门禁。
- 长 SKILL.md 拆分到 `references/details.md`，减少默认上下文加载。

## v2.8.0 (2026-05-12)

### 修复
- manifest.yaml: 修复 33 个 skill 的重复 quality_tier YAML 键
- manifest.yaml: 补充 7 个缺失 Profile 定义 (personal-core, embedded-fullstack, team-core, openspec-driven, large-refactor, incident-response, research-intake)
- 文档引用: 修复 7 个文件中的版本锁定引用 (统一为 2.8.0)
- 导航链接: 修复 NAVIGATION.md 3 个断裂 Runbook 链接
- Runbook 索引: 修复 runbooks/README.md 3 个错误文件名
- 脚本引用: 修复 check-global-codex-health.sh 和 check-adk-harden-readiness.sh 路径引用
- 统计数据: 更新 README.md 和 AGENTS.md 中的过时统计数字

### 统计
- Agents: 10 个
- Core Skills: 33 个
- Optional Skills: 9 个
- Profiles: 10 个 (新增 8 个)
- Scripts: 26 个

## v2.7.0 (2026-05-10)

### 增强
- VibeFlow 生命周期框架吸收 (8 阶段: Spark→Design→Tasks→Build→Review→Test→Ship→Reflect)
- Gate 机制设计原则 (4 问评估标准)
- 知识分层架构 (L0-L4) 文档化
- 仓库深度分析报告更新

### 新增
- docs/workflows/lifecycle.md: 生命周期工作流文档
- docs/workflows/gate-design.md: Gate 设计原则文档


## v2.6.0 (2026-05-06)
### 新增
- 脚本 smoke 测试：test_scripts_smoke.sh 覆盖 11 个脚本

## v2.5.0 (2026-05-06)
### 修复
- Trigger 冲突：修复 6 个 skill 的 trigger 重复
- Skills last_updated 日期更新为 2026-05-06

## v2.4.0 (2026-05-06)
### 修复
- manifest.yaml optional_skills 列表错误修正
- Docs 中 7 个脚本引用路径修正
- adk-data-fetch SKILL.md 创建

## v2.3.0 (2026-05-06)
### 增强
- 10 个 Agents 全部充实（50-67L → 103-123L）
- 7 个 Optional Skills 全部充实（59-77L → 128-152L）

## v2.2.0 (2026-05-06)
### 增强
- 28 个 Core Skills 全部充实（65-106L → 80-195L）
- Skill 内容质量测试：test_skill_content.sh（196 检查点）

## v2.1.0 (2026-05-06)
### 增强
- Routing 全覆盖：28/28 skills
- user-story-template 扩充（29L → 235L）

## v2.0.0 (2026-05-05)

### 新增
- Anti-Rationalization 机制：每个 p0 skill 添加"合理化借口拦截"表
- Skill 路由表：manifest.yaml 新增 routing 字段，支持中英文意图映射
- 阻塞模板：templates/blocked.md 和 ready.md
- 执行计划模板：templates/exec-plan.md（六要素）
- 质量评分卡：templates/quality-score.md（五维度）
- Agent 交接协议：templates/agent-handoff.md
- 健壮性规范：SKILL.md 新增 robustness 章节要求
- 渐进式披露：skill references/ 子目录支持
- Profile 冲突检测：manifest.yaml conflicts_with 字段
- Skill 依赖图：manifest.yaml depends_on/enables 字段
- 新增 Skill: adk-structured-requirements-questioning, adk-code-simplification, adk-context-engineering
- 新增 Skill: adk-chinese-commit-conventions, adk-chinese-code-review
- 新增 Optional Skill: adk-fetch-url-content, adk-email-imap-fetch
- 文档导航: docs/NAVIGATION.md
- 测试: test_anti_rationalization.sh, test_routing.sh, test_skill_dependencies.sh, test_profile_conflicts.sh

### 统计
- Agents: 10 个（不变）
- Core Skills: 28 个（+6）
- Optional Skills: 9 个（+2）
- Profiles: 10 个（不变，新增 trigger_examples）
- Templates: 5 个（新增）
- Routing: 21 条意图映射（新增）
- Tests: 25 个测试文件（+4）

### 修复
- 版本撕裂：manifest(1.0.0) vs README(0.3.0) 统一为 2.0.0
- 配置冲突：manifest default_mode 从 symlink 改为 copy

### 改进
- 42 个文档新增统一导航索引
- Profile 支持中文触发词路由（intent_zh + trigger_examples）
- 生产运维脚本验证和测试覆盖

## v1.0.0 (2026-05-02)

- 初始生产级发布
- 10 Agent + 22 Skill + 7 Optional Skill + 10 Profile
- Evidence Index 机制
- propose→apply→verify→review→archive 工作流状态机
- 24 脚本 + 21 测试文件 + 42 文档 + 26 Runbook

---

# 变更日志 - 1.0.0

## 版本信息
- 版本号: 1.0.0
- 发布日期: 2026-05-05
- 维护者: aiot03

## 变更内容

### 新增功能
- 完善使用指南和示例文档
- 增加最佳实践和故障排除指南
- 增加贡献指南
- 完善安装备份、回滚机制
- 增加健康检查和监控能力
- 增加版本锁定和升级路径

### 改进优化
- 增强测试覆盖
- 完善质量门禁
- 优化文档体系

### 已知问题
- 无

## 升级指南
1. 备份当前版本
2. 下载新版本
3. 运行健康检查
4. 验证功能

## 相关链接
- 文档: docs/
- 快速入门: docs/quick-start.md
- 故障排除: docs/troubleshooting.md

- Keep security-negative fixtures below production credential-pattern heuristics; source contract tests must not ship credential-like literals. Nested CLI assignments such as `--env=TOKEN=value` are checked independently, not swallowed by an outer option match.
