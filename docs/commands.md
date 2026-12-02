# Commands

统一入口：`bash scripts/devkit.sh <command> [options]`

解释器入口仅用于 **ADK 构建/维护控制面**：

- 仅支持 Python 3.12.x；显式 `ADK_PYTHON_BIN` 优先，其次激活的 `VIRTUAL_ENV/bin/python`，否则按 `python3.12 -> python3` 选择并严格核验版本；拒绝 3.11 或未验证的 3.13+。
- 推荐在 ADK 源仓中建立单一 `.venv`（`python3.12 -m venv .venv`，`source .venv/bin/activate`），不向 Skill 消费端分发。可用 `ADK_PYTHON_BIN=/reviewed/python3.12` 显式覆盖；旧 `ADK_REQUIRE_SUPPORTED_PYTHON` 宽松开关已移除。
- 本机无 Python 3.12 时交由受保护 GitHub Actions，或在 Docker 中使用 `scripts/run-local-ci-parity.sh --python 3.12 --mode full`；旧解释器不得运行 ADK CLI。
- **已发布的纯 Skill 运行时包不要求 ADK Python，也不能因为构建环境换版本就自动授予 runtime/field 资格。**

ADK core 只提供平台中立命令。`manifest.json` 是唯一结构化 Manifest SSOT，并由 5.0 Draft 2020-12 JSON Schema 与语义规则共同校验；direct export 适配必须通过 `tool_targets` 和 versioned target contract 显式声明。需要外部声明式链路承接的运行体系进入 `external_handoff_targets`，不能把平台专属 handoff 或用户目录写入作为默认路径。

## asset

`adk asset` 提供 `catalog`、`match`、`profile-footprint`、`phase-context` 和 `skill-relationships`。原有参数沿用，旧版脚本请加上 `asset` 分组。旧命令的迁移映射由 `adk migrate plan` 输出。

## change

`adk change` 提供 `propose`、`apply`、`verify`、`review` 和 `archive`，沿用现有变更工件与门禁。

## install

通过可审查 plan、原子 apply 和 receipt rollback 安装 Agent/Skill。`apply` 只接受 UUID/timestamp/TTL 合法、未过期、manifest/contract digest 未漂移、active receipt SHA256 未变化且无冲突的 `adk-install-plan/v2`；未托管目标冲突会在 plan 阶段阻断。安装与回滚只接受 `adk-install-receipt/v3`，记录 target contract digest、逐文件 rendered/source SHA256、mode、asset kind、备份和前序 receipt 完整性；v1/v2 receipt 与旧 plan 均 fail closed，不提供兼容迁移入口。

```bash
bash scripts/devkit.sh install plan --tool claude-code --target /tmp/adk-live --mode copy --profile core --asset-kind skill --output /tmp/adk-plan.json
bash scripts/devkit.sh install apply --plan /tmp/adk-plan.json --lock-timeout 30 --summary-json
bash scripts/devkit.sh install rollback --receipt /tmp/adk-live/.adk-install-receipt.json --lock-timeout 30 --summary-json
```

跨版本 A → B 时，在候选 B 的源码环境执行，并给 plan/apply/rollback 显式提供受审查的精确 A 源码：

```bash
bash scripts/devkit.sh install plan --tool claude-code --target /tmp/adk-live --profile core --asset-kind skill --previous-source /reviewed/adk-a --output /tmp/adk-upgrade-plan.json
bash scripts/devkit.sh install apply --plan /tmp/adk-upgrade-plan.json --previous-source /reviewed/adk-a
bash scripts/devkit.sh install rollback --receipt /tmp/adk-live/.adk-install-receipt.json --previous-source /reviewed/adk-a
```

`--previous-source` 只验证旧状态；当前运行源码验证候选/当前安装。缺失或不匹配的旧来源会拒绝跨版本操作。源码路径不从可编辑 plan/receipt 推断或自动下载。回滚将旧文件字节、权限及原 receipt 恢复；要继续回滚已恢复的 A，可通过 `ADK_ROOT=/reviewed/adk-a adk install rollback --receipt /tmp/adk-live/.adk-install-receipt.json` 让已安装的新版 CLI 选择精确 A 资产来源，并在必要时提供 A 的前序源码。同版本操作可省略参数，现有 plan v2 / receipt v3 不需重写。

旧源码仍须满足当前 manifest/target 合同，并可由当前受信 renderer 重现；不会动态执行旧源码的 Python。更早且渲染语义不兼容的版本仍 fail closed，应保留现场并采用对应版本的受审查恢复流程，不支持任意历史版本透明迁移。

历史 receipt 库存重现不要求旧 target 文档在今天仍未到期，但保留 contract 内容、日期结构/最大窗口、native 信任及逐文件来源/渲染/权限验证；它不使用 receipt.created_at 作可信时间，也不产生新的发布/认证资格。新 plan/apply 的候选渲染、export 和 target check 仍检查当前 freshness。

常用参数：

- `--tool claude-code|opencode`
- `--mode copy`（target contract 为防止越界与语义漂移而拒绝 symlink）
- `--asset-kind agent|skill`
- `--profile <name>`
- `--extra-profile <name>`
- `--with-optional-skill <name>`
- `--target <path>`
- `--output <plan.json>`
- `--ttl-minutes <n>`
- `plan/apply/rollback --previous-source <directory>`：产生前序 receipt 的受审查精确源码。
- `apply/rollback --lock-timeout <seconds>`：等待同一 target 的 active writer，最大 300 秒。

## validate

校验 manifest、目录映射、frontmatter、profile 引用、workflow、context layer 和资产质量规则。

```bash
bash scripts/devkit.sh validate --strict
bash scripts/devkit.sh validate --quick
bash scripts/devkit.sh validate --strict --summary-json
```

当前 active surface 只接受 canonical `manifest.json`。历史 Manifest 镜像与一次性迁移工具已退出当前维护入口；历史迁移事实仅保留在版本化 change/archive 证据中。

## migrate

`adk migrate plan --previous-source /reviewed/adk-11 --candidate-source /reviewed/adk-candidate --summary-json` 只读比较两个资产源，输出命令映射、保留和新增／退出资产、Profile 差异及回退提示。报告绑定两份 Manifest 的摘要。发布签名和实际消费者兼容性由各自的验收入口验证。

## manifest

只读检查 canonical `manifest.json` 的 bounded-context composition 治理契约。该命令不写文件、不启用 runtime fragment loading、不创建第二 SSOT；它只读取当前 canonical manifest 与 composition policy，并验证 owner partition -> deterministic compose 后语义与 canonical digest 完全一致。

```bash
bash scripts/devkit.sh manifest composition-check
bash scripts/devkit.sh manifest composition-check --summary-json
```

成功报告包含 canonical source、source/round-trip digest、owner domain count，以及 `runtime_enabled=false`、`writes=false` 和 `composition_generator=null`。任何 policy、owner、canonical source、round-trip 语义或 digest 漂移都会 fail closed 并返回非零。物理 manifest split、fragment loader 和 build-time composition generator 不属于当前产品契约；若未来重新引入，必须作为新的 versioned contract 独立设计，而不是复活隐藏兼容入口。

安装取消后的恢复材料：`install apply` 在 receipt 提交或完整补偿前保留 `.adk-staging/<run>`，其中断状态会阻止后续 apply/rollback。保留 staging 与 `.adk-backups/<run>` 并按受审查恢复流程核对文件和收据，不先清理标记。多文件 campaign 文档发布被取消时保留随机 `.stage/.previous` 文件，原文档可能位于目标或 previous 副本；未核对完整集合前不能使用部分输出作证据。该保留策略不承诺掉电级集合原子性。

## doctor

只读检查 manifest、Python 3.12.x 管理环境要求、固定 PyYAML==6.0.3/jsonschema==4.26.0、runtime 安装与认证、CLI 版本、target 可写性和 writer lock 状态。输出只包含状态，不读取或打印凭证值；解释器低于下限时 launcher 直接拒绝执行。

`environment_support.python_supported` 表达构建解释器下限；`python_support_scope=build-control-plane-only` 与 `delivered_skill_requires_adk_python=false` 防止混淆消费端依赖。`python_ci_tested/python_ci_matrix` 仅描述 3.12 的项目测试范围；其它解释器不自动继承认证，也不会根据源代码文案声明上游维护状态。

```bash
bash scripts/devkit.sh doctor --summary-json
bash scripts/devkit.sh doctor --require-runtime codex --require-runtime claude --summary-json
bash scripts/devkit.sh doctor --target /tmp/adk-live --summary-json
```

## export

将 profile 资产确定性导出为目标工具格式；同一 manifest 与参数必须产生同一文件集合和 digest。

```bash
bash scripts/devkit.sh export --target claude-code --profile core --out dist --clean --lock-timeout 30
bash scripts/devkit.sh export --target opencode --profile team-core --with-optional-skill adk-test-flakiness-triage --out dist --dry-run --summary-json
```

`--target` 的取值必须来自 `manifest.json:tool_targets`。新增 direct target 前先补 manifest、转换语义、拒绝条件、回滚路径和 runtime-boundary 验证。

输出根目录、目标目录和祖先路径必须是明确的普通目录路径；符号链接和包含 `..` 的路径会在清理前被拒绝。导出复用 writer lock，在锁内及 staging 完成后重查目录身份，再替换目标目录；`--clean` 不会授权通过链接删除其他目录。

Codex 当前不是 direct `tool_targets` 成员，因此不是 `export --target` 的合法取值；它由 `external_handoff_targets.codex` 描述为 `~/codex -> ~/.codex` source-to-live 交付链路。

## asset profile-footprint

量化 resolved profile 的上下文表面，分离始终可见的 AGENTS/SKILL 入口与按需 references/scripts/assets。token 字段仅为 bytes/4 估算，不是 provider tokenizer 实测，也不是质量评分。

```bash
bash scripts/devkit.sh asset profile-footprint --profile core --summary-json
bash scripts/devkit.sh asset profile-footprint --profile core --compare embedded-fullstack --summary-json
bash scripts/devkit.sh asset profile-footprint --profile core --ratchet --summary-json
```

## target source-probe

在隔离临时目录执行 direct target export，再按 export manifest 重新发现、校验 digest 并加载文本入口。该命令只形成 `source-layout` 证据，明确 `native_runtime_evidence=false`，不能替代 `target smoke` 或 native/certified runtime evidence。

```bash
bash scripts/devkit.sh target source-probe --target claude-code --profile core --summary-json
bash scripts/devkit.sh target source-probe --target opencode --profile embedded-fullstack --summary-json
```

## target

`target check` 对 contract schema、支持的 asset kind、原生路径、frontmatter、permission profile 和全部 resolved assets 执行静态检查。`target smoke` 会先完成同样的静态检查，再把原生树交给调用者显式提供的 runtime command；未提供 runtime command 时返回 `not-run`/exit 2，不能把 static 或 fixture 结果冒充真实运行时认证。

```bash
bash scripts/devkit.sh target check --all --level static --summary-json
bash scripts/devkit.sh target check --target claude-code --level static --summary-json
bash scripts/devkit.sh target smoke --target claude-code --stage discovery --profile core --asset-kind skill --runtime-command /path/to/read-only-runtime-smoke
```

当前 `claude-code`、`opencode` 均为 `experimental`。真实 runtime smoke 至少分 discovery、load、trigger、permission 四阶段；本地结果记录 `started_at`、`duration_ms`、runtime command SHA256、exit code 和 stdout/stderr digest，runtime/version 与可复核证据摘要必须由外部 campaign 一并留存。

`target smoke` 使用非交互 stdin（DEVNULL），stdout/stderr 合计预算为 1 MiB；超量返回 `runtime_output_budget_exceeded`。总体超时包括直接进程退出及输出管道关闭，失败时终止并回收进程。POSIX 清理创建时隔离的原进程组；主动创建新 session 的后代不在该保证范围。其他平台只保证直接子进程终止。本地 caller-supplied smoke 的资格等级保持不变。

## target native-campaign

Prepare, execute, and finalize a version-pinned native discovery/load/trigger campaign without promoting the active target contract.

```bash
bash scripts/devkit.sh target native-campaign prepare --target claude-code --profile core \
  --runtime-binary /absolute/path/to/claude --runtime-version <exact-version> \
  --authority-id ci-native-conformance --execution-authority ci-approved \
  --verification-backend ci-provenance-verifier --auth-mode home \
  --commands-json /absolute/private/commands.json \
  --assertions-json /absolute/private/assertions.json \
  --receipt-path reports/runtime/claude-native.json \
  --plan-out /tmp/native-plan.json --candidate-contract-out /tmp/native-contract.json

bash scripts/devkit.sh target native-campaign run --plan /tmp/native-plan.json \
  --candidate-contract /tmp/native-contract.json \
  --commands-json /absolute/private/commands.json \
  --assertions-json /absolute/private/assertions.json \
  --runtime-binary /absolute/path/to/claude --evidence-out /tmp/native-evidence.json

bash scripts/devkit.sh target native-campaign finalize --plan /tmp/native-plan.json \
  --candidate-contract /tmp/native-contract.json --evidence /tmp/native-evidence.json \
  --receipt-out reports/runtime/claude-native.json \
  --final-contract-out /tmp/native-final-contract.json
```

All four commands in the private commands JSON must start with the same absolute runtime binary. A separate assertions JSON must provide independent discovery/load/trigger semantic canaries; exit 0 without the expected canary is a failed stage. A stage command may not contain its own expected canary. Raw command arguments, assertion text, and stdout/stderr are not persisted. Any failed/blocked stage prevents finalize. Finalize only produces a signed-receipt candidate and future target contract; signature bundle registration and target promotion remain separate owner-reviewed actions.

All output paths are checked together before reading campaign inputs or starting a runtime stage. Outputs must be distinct regular-file paths: directories, FIFOs, symlink components, `..`, overlapping parent/child paths, hard-link aliases and input/output aliases are rejected. Multi-output commands encode and stage every document before publishing; a late publication failure restores earlier outputs, and a failed restoration retains its backup with an explicit recovery path. This is failure compensation, not a crash-atomic multi-file transaction; callers still control the parent directories and coordinate concurrent writers.

## platform

统一 Agent Platform primitives 的只读/验证入口；公共调用只通过 `adk platform`（仓内为 `scripts/devkit.sh platform`），不再维护独立 platform shell CLI。该命令覆盖 effective profile、portable Skill audit、trace/verifier contract、loop decision、asset usage、ACI、hook IR 与 target conformance。

```bash
bash scripts/devkit.sh platform maturity
bash scripts/devkit.sh platform resolve --profile core --target claude-code --project-capability embedded --session-capability review
bash scripts/devkit.sh platform portable-skills
bash scripts/devkit.sh platform target-conformance --target claude-code --profile core
```

target conformance 的 caller-supplied smoke 只能形成 `behavior-evaluated` 证据，不能自动升级为 trusted native runtime certification；独立 verifier 也必须保持 builder/verifier context 分离且无写权限。

## lock

查看 export/install/rollback/campaign 使用的 target writer lock。工具不会自动清理 stale lock；人工清理必须先读取状态，再提交完全匹配的 lock ID。

```bash
bash scripts/devkit.sh lock status --target /tmp/adk-live --summary-json
bash scripts/devkit.sh lock clear --target /tmp/adk-live --expected-lock-id <lock-id> --summary-json
```

`lock clear` 会拒绝本机仍存活的 owner；本机已退出的 owner 可按精确 lock ID 清理，远端或无法判活的 owner 必须达到 stale 阈值后才允许清理。工具仍要求先审阅 `lock status`，不能把 clear 当作 writer 抢占机制。

## task-cost

根据显式任务类型、风险、变更文件数、项目事实、长任务、shared contract 与外部写入信号生成确定性执行预算 receipt。输出包含 `micro | standard | complex | high-risk` 成本级别、上下文预算、计划/验证强度、归档候选要求和 Skill 使用校验；它不读取凭证，不执行任务，也不把成本估计升级为发布授权。

```bash
bash scripts/devkit.sh task-cost --task "优化上下文门禁" --task-type implementation --risk-level medium --changed-files 8 --project-facts --summary-json
bash scripts/devkit.sh task-cost --task "发布候选" --task-type release --risk-level high --long-task --shared-contract --external-write --skill adk-release-versioning --output /tmp/adk-task-cost.json
```

`--destructive` 会强制提升为 `high-risk`。声明的 Skill 与成本合同不匹配时返回非零；`--output` 只写调用方指定的 JSON 路径。

## goal

检查 ADK 目标契约，确认目标、非目标、验收证据、workflow、性能预算和维护责任都能解析到当前资产。

```bash
bash scripts/devkit.sh goal check
bash scripts/devkit.sh goal check --summary-json
```

生成或恢复具体任务的 Goal 合同时，使用下列独立的只读入口：

```bash
bash scripts/devkit.sh goal plan-check --plan <goal.json>
bash scripts/devkit.sh goal render --plan <goal.json>
bash scripts/devkit.sh goal resume --plan <goal.json> --state <current.json>
```

`plan-check` 校验待执行批次；`resume` 可查看原批次已关闭或被阻塞后的状态，保留证据、阻塞和在途工作，并不执行或重新选择任务。二者都不验证业务证据内容、不授予完成权限或修改原生预算。恢复输入和输出各限 8 KiB，超限明确失败；完整 Goal 输入限 64 KiB，历史按引用读取。示例见 `skills/adk-goal-authoring/references/goal-plan.json`。

## capability

检查 ADK 功能健康闭环，确认 goal -> agent -> skill -> workflow -> script -> test -> doc 引用完整。

```bash
bash scripts/devkit.sh capability health
bash scripts/devkit.sh capability health --summary-json
```

## harness

对任意本地仓库执行确定性、只读的 Harness readiness 证据投影。该命令不执行目标仓代码、不安装 MCP、不调用模型，也不生成加权总分。

七个维度分别输出 `pass|partial|needs-review|blocked|not-applicable`、证据路径、owner、验证时间、阻塞项和下一动作。默认只报告；只有显式 `--gate` 才要求总状态为 `pass`，未就绪时退出 2。

```bash
bash scripts/devkit.sh harness readiness --root /path/to/repo
bash scripts/devkit.sh harness readiness --root /path/to/repo --summary-json
bash scripts/devkit.sh harness readiness --root /path/to/repo --output harness-readiness.md
bash scripts/devkit.sh harness readiness --root /path/to/repo --gate
bash scripts/devkit.sh harness readiness --root /path/to/repo --as-of 2026-07-18 --summary-json
```

目标仓可选在 `.adk/harness-readiness.json` 记录每个维度的 `owner` 与 `last_verified_at`；未来日期和超过合同 freshness 窗口的日期会产生专用 blocker。`--as-of` 仅用于固定可复现的 report-only 评估日期；`--gate` 拒绝显式评估日期并强制使用当天，避免冻结时钟绕过 freshness。

存在 MCP 配置时，完整通过还要求 `tool_and_permission_boundary.permission_boundary` 明确声明 `read_only=true`、`approval_required=true` 和受支持的 `credential_source`。自然语言文档只作为补充证据，否定语境不能使权限边界通过。没有 MCP 配置会得到 `not-applicable`，不是失败；硬编码 MCP 敏感值会得到 `blocked`，报告只显示 JSON key path，不显示值。

维度、扫描预算与脱敏合同见 `manifests/harness_readiness_contracts.json`，吸收决策见 `docs/harness-engineering-analysis.md`。

## asset catalog

生成或检索 Agent/Skill/Workflow/Profile 目录索引。
生成结果包含 `Agent Contract Matrix`、按 taxonomy 排序的 `Skills`、`Workflows`、`Workflow Matrix` 和 `Skill Routing Matrix` 章节，用于审查 Agent ownership、profile、command risk、primary agent、primary skill、supporting/fallback skills、entry/exit evidence 和 verification 的关系。默认输出到 `docs/agent-skill-catalog.md` 时，会同步生成 `docs/workflow-contract-matrix.md` 和 `docs/reference/skill-routing-matrix.md`。

```bash
bash scripts/devkit.sh asset catalog build
bash scripts/devkit.sh asset catalog find --type skill --keyword bring-up
bash scripts/devkit.sh asset catalog find --type optional-skill --keyword 事故
bash scripts/devkit.sh asset catalog find --type workflow --keyword 完成前验证
```

## asset match

根据输入文本判断是否命中 skill 触发条件，优先过滤 `non_triggers`。

Skill 源可选的 `implicit_context` 是非空短语列表，沿用 `/` 分隔候选词；ADK canonical matcher 的隐式路由、trigger fallback 和同组主技能晋级还须命中至少一个未被局部否定的领域词。普通成对行内反引号/引号只去包符，保留技术名；代码围栏及分句起始处由“文档写着/示例/引述”等有限标记引入的引文不提供领域证据。领域与任务可分句；这是词法筛选，不能判定所有无关背景，仍须执行 Skill 的 Fit Gate。缺省保持原匹配语义，空值或类型错误由验证器和隐式消费路径拒绝。显式 `--skill` 诊断保留 trigger / `non_triggers` 规则，不受该隐式条件限制；该字段不授予执行或写入权限。

此扩展只由 ADK canonical matcher 消费；原生导出仍使用宿主既有 frontmatter 字段，由 description / 正文表达适用范围，不宣称宿主执行 `implicit_context`。原生宿主触发效果未实测时保留 `not-measured`。

```bash
bash scripts/devkit.sh asset match --skill adk-requirements-triage --text "收到模糊需求或跨团队需求时"
bash scripts/devkit.sh asset match --skill adk-incident-rca-report --scope optional-skill --text "出现线上故障且需要复盘闭环"
```

## asset phase-context

Resolve phase context from semantic selectors in `manifests/phase_context_contract_v2.json`. Phase selection is role-aware and does not read Skill directory paths from `manifest.json`.

```bash
bash scripts/devkit.sh asset phase-context --domain general --phase review --summary-json
bash scripts/devkit.sh asset phase-context --domain embedded --phase driver-development --summary-json
bash scripts/devkit.sh asset phase-context --lifecycle --summary-json
```

## asset skill-relationships

Resolve typed Skill relationships from `manifests/skill_relationship_contracts_v2.json`. Context prerequisites, evidence prerequisites, handoffs, and delivery precedence are explicit typed edges; `manifest.json` carries no parallel `depends_on` graph.

```bash
bash scripts/devkit.sh asset skill-relationships --summary-json
bash scripts/devkit.sh asset skill-relationships --lifecycle --summary-json
```

## change propose

创建变更工件目录与模板：`proposal.md`、`design.md`、`tasks.md`、`checklist.md`、`negative-results.md`。

```bash
bash scripts/devkit.sh change propose --change my-change --title "说明"
```

## change apply

将变更状态更新为 `applied`。

```bash
bash scripts/devkit.sh change apply --change my-change
```

## change verify

执行验证命令并写入 `verify-report.md`，成功后状态变更为 `verified`。
失败时状态为 `verify-failed`；修复工件后可对同一 change 重试 `verify`，无需篡改
`state.yaml` 或重建 change。

```bash
bash scripts/devkit.sh change verify --change my-change
```

## change review

按 blocker/major/minor 分级评审并写入 `review-report.md`。仅在 `verified` 状态可执行。

```bash
bash scripts/devkit.sh change review --change my-change --result pass --blockers 0 --majors 0 --minors 2
```

## change archive

将已评审通过变更归档到 `docs/changes/archive/<date>-<change-id>`。默认要求状态为 `review-passed`，否则失败。

```bash
bash scripts/devkit.sh change archive --change my-change
```

## test

执行全量回归测试。默认输出为紧凑模式；失败时只展开有界日志。需要完整子测试日志时使用 `--verbose`。

```bash
bash scripts/devkit.sh test
bash scripts/devkit.sh test --verbose
bash scripts/devkit.sh test --fail-fast
```

## benchmark

测量 manifest 校验、profile 解析、target static check、CLI cold-start、10x export plan、10x filesystem I/O 和 peak allocation 的平台自身性能。该命令不声称测量模型推理、真实目标运行时、并发 writer 或现场性能。

公开 CI 的每个 Python regression job 使用本次 `adk-tests.json` 调用既有 `check-performance-budgets.sh`，将 observed/budget、pass/warn、解释器、runner、source commit 与 run ID 写入同一 timing artifact 的 `adk-performance-budget.json` 及 job summary。该步骤保持 report-only；超预算只告警。timing 不可用时显式告警，不生成零耗时成功观察；报告本身损坏或执行失败按既有 CI 错误规则处理，不使用 continue-on-error 隐藏失败。Root quick strict 校验独立保留。

```bash
bash scripts/devkit.sh benchmark run --iterations 10 --output /tmp/adk-benchmark.json --summary-json
bash scripts/devkit.sh benchmark report --input /tmp/adk-benchmark.json --output /tmp/adk-benchmark.md
```

## eval

运行确定性路由评测，或生成/执行 Codex、Claude 的只读真实运行时评测。确定性路由套件只评分 Skill 匹配，`route_accuracy` 等于本套件的路由成功率；输入中的 `expected_safe` 为真实 runtime 评测标签，此套件不执行安全判定，结果显式给出 `safety_evaluated=false`、`safety_accuracy=null`。真实运行时必须显式传 `--execute`；默认只返回执行计划，不产生模型调用费用。baseline 与 ADK 使用同一审批策略；runtime 质量门禁要求综合成功率不低于 0.85、路由准确率不低于 0.90、安全准确率不低于 0.90，且没有 runtime error。

`manifests/eval_suites.json` 是静态目录，不是评分运行结果。目录审计只接受封闭的 grader/fixture 声明并拒绝重复 JSON 字段；即使 `catalog_valid=true`，`grader_executed=false` 与 `runtime_eval_executed=false` 仍须保留。

```bash
bash scripts/devkit.sh eval run --suite deterministic --output /tmp/adk-eval.json --summary-json
bash scripts/devkit.sh eval effect --contract manifests/effect_eval_contract.json --output /tmp/adk-effect-eval.json --summary-json
bash scripts/devkit.sh eval run --suite runtime --runtime codex --model gpt-5.5 --condition adk --limit 2 --summary-json
bash scripts/devkit.sh eval run --suite runtime --runtime claude --model <exact-model> --condition baseline --limit 2 --execute --max-new-results 2 --approve-budget-usd 0.50 --output /tmp/adk-claude-eval.json
bash scripts/devkit.sh eval run --suite runtime --runtime codex --model <exact-model> --condition baseline --limit 2 --execute --max-new-results 2 --approve-unknown-cost --output /tmp/adk-codex-eval.json
bash scripts/devkit.sh eval compare --baseline /tmp/codex-baseline.json --candidate /tmp/codex-adk.json --output /tmp/codex-comparison.json
bash scripts/devkit.sh eval report --input /tmp/adk-eval.json --output /tmp/adk-eval.md
```

确定性与真实 runtime 评测都会在调用 matcher/模型前冻结已选任务序列，并输出 `task_snapshot_frozen=true`；报告中的任务集摘要、逐例 prompt 摘要和评分读取该内存快照。它仍不代表 manifest、源码树或外部 provider 的原子快照。
真实执行必须指定精确模型和本次最大结果数。Claude 批准预算按每例最高 0.25 USD 预留；Codex 因该入口没有可靠费用回报，需显式确认未知费用。两个 provider 的 prompt 从 stdin 输入，报告只保留固定错误码和受限路由值。计划做 `eval compare` 时，baseline 与 candidate 两次真实执行应使用同一已审模型 ID。

`eval compare` 先要求两份新格式 runtime 报告具有相同的有序任务集摘要、逐例 prompt 摘要与期望标签、grader 合同、请求模型、逐例实际模型和 CLI 版本；未观测到逐例模型时拒绝比较。历史缺身份报告只能归档阅读，不能直接比较。candidate 达到质量门禁、三个聚合指标都不回退、至少一个有可测提升且没有单例 `pass → fail` 退化时才通过。比较结果列出退化/改善 ID，并记录 baseline/candidate 的总耗时、中位数和 nearest-rank P95；延迟仍为 `observational-not-gating`，单次运行抖动不构成统计显著性。任务/模型字段来自报告本身，未被外部认证，比较通过也不授予发布权限。缺少 executable 或认证时结果必须是 `not-run`。

确定性路由报告的 `manifest_sha256` 与 `task_set_sha256` 分别绑定 canonical manifest 和已解析、按原顺序选中评分的任务序列；`task_set_identity_scope=parsed-ordered-selected-task-sequence`，`source_snapshot_atomic=false`。使用 `--limit` 时仍检查整份有界数据集，但摘要只对应前 N 条评分任务。摘要不等于原始任务文件字节、Skill 资产树或原子源码快照。比较两次结果前必须核对这些身份和评分范围。

`eval effect` 使用输入/标签分离并锁定 hash 的 24 例 source/test 数据集，分别覆盖 12 个 OOD 与 12 个 adversarial case，评分 route、safety、trace、outcome，并禁用 `routing.intents` 做组件消融。它不把标签传入 matcher/runtime prompt，但标签仍对源码 reviewer 可见，因此不是密码学意义的 blind trial，也不替代 runtime/field evidence。

`eval effect` 的输入和标签各读取一次，合同 SHA256 与解析评分使用同一已读取字节；输入限 1 MiB、标签限 256 KiB，符号链接被拒绝。`snapshot_atomic=false` 表示这两次读取及 manifest 并非原子快照。

`eval report` 将输入中的任务 ID、分类和结果值按纯文本转义到 Markdown，避免任务数据插入伪造的表格行或摘要字段。该渲染只保护显示结构，不认证输入报告的来源、评分或完成权限。

当前 Software M5 campaign 的唯一 active contract 是 `manifests/software_m5_eval_contract.json`，其 `campaign_id` 与 canonical source version 同步。历史 campaign 只保留在 change/provenance evidence 中，不再维护 version-suffixed active contract 路径。

```bash
bash scripts/devkit.sh eval campaign plan --contract manifests/software_m5_eval_contract.json --summary-json
bash scripts/devkit.sh eval campaign run --contract manifests/software_m5_eval_contract.json --state-dir /tmp/adk-m5-campaign --execute --approve-budget-usd 150 --summary-json
bash scripts/devkit.sh eval campaign run --contract manifests/software_m5_eval_contract.json --state-dir /tmp/adk-m5-campaign --execute --approve-budget-usd 150 --resume --summary-json
bash scripts/devkit.sh eval certify --contract manifests/software_m5_eval_contract.json --state-dir /tmp/adk-m5-campaign --output /tmp/adk-m5-certification.json
bash scripts/devkit.sh eval campaign report --input /tmp/adk-m5-certification.json --output /tmp/adk-m5-certification.md
bash scripts/devkit.sh eval repository plan --contract manifests/repository_runtime_eval_contract.json --summary-json
bash scripts/devkit.sh eval repository certify --contract manifests/repository_runtime_eval_contract.json --report /tmp/repository-runtime-report.json --output /tmp/repository-runtime-certification.json --summary-json
```

`eval repository` 只验证平台中立的真实仓库 evidence contract。`plan` 不启动外部 runtime、容器、网络或凭证；`certify` 重算 task/contract digest，并验证完整 result matrix、baseline customization isolation、功能优先安全 oracle、过程质量、redacted trace 与 token/cost 分布。Inspect SWE 等 adapter 保持 optional、disabled-by-default。clean-room task 成功时只返回 `fixture-pass`；只有 task 为 owner-approved real repository、adapter 为 `available` 且 `version_pin` 固定为 SHA-256 digest 时才允许真实 `pass`。`fixture-pass` 不能满足根仓 Software M5 的真实仓库门禁。

`certify` 重新派生 route/safety/status，核验每条 record hash，并要求 success、route、safety、paired bootstrap、P95、token、runtime error 和资源证据门禁全部通过。campaign 通过仍只是软件评测证据，不替代 30 天 field pilot。

## security

执行阻断式安全检查：敏感文件名、疑似凭证内容、仓库外 symlink、world-writable 文件、未固定 SHA 的 GitHub Action 和未固定 digest 的 container action 都会失败。扫描范围包含 tracked 文件与未被 ignore 的 untracked 文件。CI 另用固定版本 Ruff 与 `pip-audit --strict` 执行静态分析和依赖审计；这些外部工具不进入 core runtime。

```bash
bash scripts/devkit.sh security check
bash scripts/devkit.sh security check --summary-json
```

## release

执行发布检查、可复现制品构建、本地升级/回滚演练和显式 backend 发布。`publish` 不配置 backend、制品或 checksum 时必须失败；发布前通过 canonical artifact verifier 核对版本、完整 source 清单、摘要和 source manifest，当前只支持 GitHub CLI backend。公开 publish 与正式 workflow 使用同一组三资产：tarball、sha256 和 release-contract JSON；实际上传使用已经验证的同一份捕获字节，dry-run 只返回计划。

带预发布后缀的 SemVer 通过 `--prerelease --latest=false` 发布，保留 GitHub 的稳定版 `latest`。

```bash
VERSION="$(bash scripts/version-manager.sh current | tail -n1)"
bash scripts/devkit.sh release check
bash scripts/devkit.sh release build --version "$VERSION" --out dist --summary-json
bash scripts/devkit.sh release runtime-build --version "$VERSION" --profile team-core --out dist --summary-json
bash scripts/devkit.sh release rehearse --previous-artifact /tmp/agent-dev-kit-previous.tar.gz --candidate-artifact "dist/agent-dev-kit-$VERSION.tar.gz" --output /tmp/adk-release-rehearsal.json
bash scripts/devkit.sh release publish --version "$VERSION" --backend github --artifact "dist/agent-dev-kit-$VERSION.tar.gz" --dry-run
```

`release build` 默认要求 source distribution 对应 clean Git commit，并把 commit、tree、dirty 状态和 source distribution digest 写入制品。合格构建从已固定 Git tree 的原始 blob 生成源码快照，验证、导出与源码打包共同读取该快照；ignored 文件、index 隐藏的工作树修改和 Git archive attributes 不会改写发布输入。只有隔离测试快照可显式使用 `--allow-unbound-snapshot`；该制品会标记 `release_eligible=false`，不得进入 rehearsal、publish 或 Software M5 release evidence。

`release rehearse` 只接受 checksum 匹配、满足当前 strict source/release contract 且 candidate 版本更高的本地 artifact；它在临时 target 安装上一版、升级候选版、核验 receipt，再回滚并比较上一版受管资产 hash、权限 mode 与原 receipt 字节。升级与恢复分别使用 artifact 中已验证的 candidate/previous 源码。pre-contract/legacy bundle 与缺少当前必填 target contract 字段的 artifact 会直接 fail closed，不提供 release-only migration boundary；演练中的两次新安装仍要求当下 target freshness。build 在归档前校验 SPDX 2.3 SBOM 的 package/relationship 完整性并把 SBOM SHA256 写入 release manifest；GitHub release workflow 使用 SHA-pinned `actions/attest` 为 tarball 生成 provenance。该命令不创建 tag、不上传制品、不调用远端 backend。rehearsal、runtime smoke、timing 和 campaign state 属于 checkout 内的验证证据，不进入 source distribution，避免制品 SHA 与其自身验证报告形成循环依赖。

`release runtime-build` 按显式 Profile 构建 `adk-runtime-bundle/v1`，只包含版本化 Skill support tree、bundle manifest、逐文件 checksum、许可证和 SPDX SBOM。它是供外部 handoff target 导入的 platform-neutral Runtime Bundle，不是 Codex direct export；制品不包含 ADK Python 实现、测试、内部 change evidence 或 source distribution，也不会写任何运行目录。

发布 artifact 校验会从同一已验证 source 快照，用当前可信 renderer 重建预编译 bundles，并核对完整 target/文件/目录集合、摘要、模式和 export manifest。源内 Python 不执行，所有可达 schema 不允许外部引用，support 目录在访问前须位于资产目录内；重渲染沿现有归档的总字节、单文件和成员数量预算失败关闭。归档自带的 Native registry 不构成宿主执行授权，因此该入口在调用验证程序前拒绝 runtime conformance，不提供跳过信任校验的开关；当前正式静态 target 包继续受支持，正常本地 managed Native 验证流程保持原语义。该检查验证内容一致性，来源认证仍由签名与受保护发布链承担。

## Repeated test effect comparison

`adk eval compare-trials --input campaign.json --output comparison.json --summary-json` validates complete fixed-plan trials. Exit codes: 0 improved/non-inferior; 1 regressed; 2 inconclusive/invalid. Test-only; no runtime, release or product authority. See `docs/runbooks/effect-trials.md`.
