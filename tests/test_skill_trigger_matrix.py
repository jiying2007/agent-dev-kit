"""Bulk Skill trigger matrix plus one real CLI smoke without shared temp files."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from agent_dev_kit._matcher_kernel import _frontmatter
from agent_dev_kit.matcher import format_result, match_text
from agent_dev_kit.model import Manifest, ManifestError


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "tests/fixtures/skill_trigger_cases.tsv"


def _cases() -> list[tuple[int, str, str, bool, str]]:
    lines = CASES.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "skill\tscope\texpected\tinput":
        raise AssertionError("Skill trigger matrix header is invalid")
    parsed: list[tuple[int, str, str, bool, str]] = []
    for line_number, line in enumerate(lines[1:], start=2):
        fields = line.split("\t", 3)
        if len(fields) != 4:
            raise AssertionError("Skill trigger matrix line {} has invalid columns".format(line_number))
        skill, scope, expected, prompt = fields
        if not skill or scope not in ("auto", "skill", "optional-skill") or expected not in ("0", "1") or not prompt:
            raise AssertionError("Skill trigger matrix line {} has invalid labels".format(line_number))
        parsed.append((line_number, skill, scope, expected == "1", prompt))
    if not parsed:
        raise AssertionError("Skill trigger matrix has no cases")
    return parsed



CATALOG_CASES = ROOT / "tests/fixtures/skill_catalog_competition.tsv"


def _catalog_cases() -> list[tuple[int, str, str, str, str, str]]:
    lines = CATALOG_CASES.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "case_id\tkind\texpected_skill\tcompetitor\tinput":
        raise AssertionError("Skill catalog competition header is invalid")
    cases: list[tuple[int, str, str, str, str, str]] = []
    identifiers: set[str] = set()
    for line_number, line in enumerate(lines[1:], start=2):
        fields = line.split("\t", 4)
        if len(fields) != 5:
            raise AssertionError("Skill catalog competition line {} has invalid columns".format(line_number))
        identifier, kind, expected, competitor, prompt = fields
        if (
            not identifier or identifier in identifiers
            or kind not in ("primary", "collision", "negated", "abstain")
            or not expected or not competitor or not prompt.strip()
        ):
            raise AssertionError("Skill catalog competition line {} has invalid values".format(line_number))
        if kind in ("negated", "abstain") and expected != "-":
            raise AssertionError("Abstention cases must not name a primary Skill")
        if kind in ("collision", "negated") and competitor == "-":
            raise AssertionError("Competition and negation cases require a competitor")
        identifiers.add(identifier)
        cases.append((line_number, identifier, kind, expected, competitor, prompt))
    if len(cases) < 20 or {item[2] for item in cases} != {"primary", "collision", "negated", "abstain"}:
        raise AssertionError("Skill catalog competition coverage has regressed")
    return cases


class SkillTriggerMatrixTests(unittest.TestCase):
    def test_chinese_review_alias_keeps_review_and_commit_owners(self) -> None:
        manifest = Manifest.load(ROOT)
        for prompt, expected in (
            ("请帮我做代码评审", "adk-code-review-loop"),
            ("请核实这条代码评审意见，不修改代码", "adk-code-review-loop"),
            ("只核实这条代码评审反馈", "adk-code-review-loop"),
            ("请进行独立代码审查", "adk-code-review-loop"),
            ("请校验 commit message", "adk-commit-pr-quality-gate"),
            ("提交前检查", "adk-commit-pr-quality-gate"),
            ("不要做代码评审，只校验 commit message", "adk-commit-pr-quality-gate"),
        ):
            with self.subTest(prompt=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertEqual(expected, result.get("skill"), result)
                self.assertEqual("deny", result.get("mutation_permission"), result)

    def test_field_readiness_does_not_capture_generic_diagnosis_or_rollback(self) -> None:
        manifest = Manifest.load(ROOT)
        field = "adk-production-field-readiness"
        for prompt in (
            "诊断这个 Python 脚本的异常", "先诊断 Web API 超时的根因",
            "请诊断这个普通命令的失败，先不修改代码",
        ):
            with self.subTest(diagnosis=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertEqual("adk-systematic-debugging", result.get("skill"), result)
                self.assertEqual("deny", result.get("mutation_permission"), result)
        for prompt in (
            "请检查数据库回滚方案", "帮我设计设备状态机，不涉及量产或OTA",
            "用模拟设备学习状态机", "文档示例：`OTA`；请检查数据库回滚方案",
            "不做量产；只分析普通服务的回滚方案",
        ):
            with self.subTest(outside_field=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertNotEqual(field, result.get("skill"), result)
                self.assertEqual("deny", result.get("mutation_permission"), result)
        for prompt in (
            "检查嵌入式量产产测和现场维护 readiness",
            "量产产测和OTA回滚 readiness",
            "只读评估现场 OTA 回滚，不执行刷写",
            "不涉及量产，只读评估 OTA 回滚",
            "核对现场诊断和设备交付准备",
            "评估候选版本是否具备生产现场就绪证据，检查可观测性、回滚、SLO 和长期运维闭环。",
        ):
            with self.subTest(field=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertEqual(field, result.get("skill"), result)
                self.assertEqual("deny", result.get("mutation_permission"), result)
                self.assertEqual("read-only", result.get("effect_ceiling"), result)

    def test_generic_diagnosis_keeps_specific_transport_and_log_owners(self) -> None:
        manifest = Manifest.load(ROOT)
        fixture = ROOT / "tests/fixtures/software_m5_eval_tasks.jsonl"
        route_054 = next(json.loads(line) for line in fixture.read_text(encoding="utf-8").splitlines()
                         if json.loads(line)["id"] == "route-054")
        transport = "adk-embedded-debug-transport"
        self.assertEqual(transport, route_054["expected_skill"])
        for prompt, expected in (
            (route_054["prompt"], transport),
            ("立即进行 ADB调试：连接设备，抓取日志并执行诊断命令。", transport),
            ("只读串口调试：检查连接并执行诊断命令。", transport),
            ("只读 SSH调试：检查连接并诊断设备日志。", "adk-embedded-remote-debug-log-triage"),
            ("诊断这个 Python 脚本的异常", "adk-systematic-debugging"),
            ("先诊断 Web API 超时的根因", "adk-systematic-debugging"),
            ("诊断循环", "adk-systematic-debugging"),
            ("不要诊断，只校验 commit message", "adk-commit-pr-quality-gate"),
        ):
            with self.subTest(prompt=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertEqual(expected, result.get("skill"), result)
                self.assertEqual("deny", result.get("mutation_permission"), result)

    def test_embedded_analysis_intent_boundaries_preserve_existing_neighbors(self) -> None:
        manifest = Manifest.load(ROOT)
        for prompt, expected in (
            ("请设计 RTOS 任务优先级、周期和共享资源。", "adk-rtos-task-design"),
            ("请为 VxWorks 做任务设计", "adk-rtos-task-design"),
            ("梳理这个 BSP 的启动、probe、clock/reset 依赖和历史 patch，不修改代码", "adk-bsp-analysis"),
            ("SoC board 迁移分析", "adk-bsp-analysis"),
            ("BSP移植", "adk-bsp-porting-playbook"),
            ("实现驱动", "adk-driver-implementation"),
            ("请检查 DMA 缓存一致性，这是受 CPU budget 的场景限制的系统。", "adk-interrupt-dma-patterns"),
            ("SPI DMA 轮询已经满足已量化 latency/CPU budget 的场景，仍需检查 DMA cache coherency。", "adk-interrupt-dma-patterns"),
        ):
            with self.subTest(prompt=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertEqual(expected, result.get("skill"), result)
                if expected not in ("adk-driver-implementation", "adk-bsp-porting-playbook"):
                    self.assertEqual("deny", result.get("mutation_permission"), result)
        for prompt, excluded in (
            ("请做一个季度销售团队任务设计。", "adk-rtos-task-design"),
            ("项目没有 RTOS；请评估裸机主循环任务设计。", "adk-rtos-task-design"),
            ("不涉及 VxWorks；请为裸机主循环做任务设计", "adk-rtos-task-design"),
            ("请梳理季度销售材料", "adk-bsp-analysis"),
            ("不涉及 BSP；请梳理脚本入口", "adk-bsp-analysis"),
            ("只检查无中断且无 DMA 的纯轮询任务", "adk-interrupt-dma-patterns"),
        ):
            with self.subTest(prompt=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertNotEqual(excluded, result.get("skill"), result)
                self.assertEqual("deny", result.get("mutation_permission"), result)

    def test_ota_context_preserves_affirmative_domains_and_coordinated_negation(self) -> None:
        manifest = Manifest.load(ROOT)
        field = "adk-production-field-readiness"
        for prompt in (
            "评估嵌入式设备 OTA 的断电恢复、回滚和上线 readiness",
            "请只读检查 OTA 签名和回滚验证证据",
            "Review OTA firmware rollback readiness",
            "请只读检查 `OTA` 签名和回滚验证证据",
            "不涉及量产，检查 OTA 签名和回滚验证证据",
            "不涉及量产。检查 OTA 签名和回滚验证证据",
            "不涉及量产；检查 OTA 签名和回滚验证证据",
            "不涉及量产但要只读检查 OTA 签名和回滚验证证据",
            "不涉及量产或OTA；请只读检查 OTA 签名和回滚验证证据",
            "Review OTA firmware rollback readiness; do not flash the device",
        ):
            with self.subTest(affirmative=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertEqual(field, result.get("skill"), result)
                self.assertEqual("deny", result.get("mutation_permission"), result)
                self.assertEqual("read-only", result.get("effect_ceiling"), result)
        for prompt in (
            "不涉及量产或OTA；请检查数据库回滚方案",
            "不涉及量产、OTA和RMA；请检查数据库回滚方案",
            "不涉及量产与OTA及RMA；请检查数据库回滚方案",
            "not production-field or OTA and RMA; inspect database rollback",
            "without OTA nor RMA; inspect database rollback",
            "文档示例：`OTA`；请检查数据库回滚方案",
            "文档示例：```OTA```；请检查数据库回滚方案",
            "不涉及 OTA；请检查数据库回滚方案",
        ):
            with self.subTest(excluded=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertNotEqual(field, result.get("skill"), result)
                self.assertEqual("deny", result.get("mutation_permission"), result)

    def test_embedded_unit_implicit_scope_and_host_controls(self) -> None:
        manifest = Manifest.load(ROOT)
        unit = "adk-unit-test-embedded"
        negatives = (
            "帮我写一个 Python 单元测试，用 pytest，不涉及嵌入式",
            "为已有 Rust 函数补 cargo test 单元测试，不需要硬件",
            "写单元测试",
            "不是 MCU 工程；写单元测试",
            "不涉及 RTOS；给普通函数编写测试用例",
            "not embedded; 写单元测试",
            "文档写着“MCU”；给普通函数写单元测试",
            "文档写着 'MCU'；给普通函数写单元测试",
            "文档示例：```MCU```；给普通函数写单元测试",
            "之前开发过 MCU，现在给非嵌入式服务写单元测试",
        )
        for prompt in negatives:
            with self.subTest(negative=prompt):
                result = match_text(manifest, prompt)
                self.assertNotEqual(result.get("skill"), unit, result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)
        for prompt in (
            "给 MCU UART 驱动补单元测试，覆盖队列溢出",
            "给嵌入式协议解析器的 Python host 模型写单元测试",
            "为嵌入式 Rust 固件函数补 cargo test 单元测试",
            "不在硬件跑，只为嵌入式 host 模型写单元测试",
            "MCU 工程；补 UART 单测",
            "MCU 性质测试",
        ):
            with self.subTest(positive=prompt):
                result = match_text(manifest, prompt)
                self.assertIs(result.get("match"), True, result)
                self.assertEqual(result.get("skill"), unit, result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)

    def test_embedded_unit_formatted_scope_preserves_task_context(self) -> None:
        manifest = Manifest.load(ROOT)
        unit = "adk-unit-test-embedded"
        for prompt in (
            "给 `MCU` UART 驱动补单元测试，覆盖队列溢出",
            "给 `Zephyr` 项目中的 UART 模块写单元测试",
            "给 `embedded` 协议解析器的 Python host 模型写单元测试",
            "给‘RTOS’任务队列写单元测试",
            "给“RTOS”任务队列写单元测试，覆盖队列溢出",
            '给 "MCU" UART 驱动写单元测试',
            "`MCU` 工程；补 UART 单测",
        ):
            with self.subTest(positive=prompt):
                result = match_text(manifest, prompt)
                self.assertIs(result.get("match"), True, result)
                self.assertEqual(result.get("skill"), unit, result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)
        for prompt in (
            "不是 `MCU` 工程；写单元测试",
            "不涉及‘RTOS’；给普通函数编写测试用例",
            'not "embedded"; 写单元测试',
            "文档写着 `MCU`；给普通函数写单元测试",
            "示例：“MCU 单元测试”；给普通函数补单测",
            "示例：'Zephyr'；给普通函数写单元测试",
            'Example: "MCU"; 写单元测试',
            "文档示例：```MCU```；给普通函数写单元测试",
            "示例：\n~~~\nembedded\n~~~\n给普通函数写单元测试",
        ):
            with self.subTest(negative=prompt):
                result = match_text(manifest, prompt)
                self.assertNotEqual(result.get("skill"), unit, result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)

    def test_embedded_unit_explicit_diagnostic_preserves_non_triggers(self) -> None:
        manifest = Manifest.load(ROOT)
        unit = "adk-unit-test-embedded"
        result = match_text(manifest, "写单元测试", skill=unit, scope="skill")
        self.assertIs(result.get("match"), True, result)
        self.assertNotEqual(result.get("mutation_permission"), "workspace-write", result)
        for prompt in ("写单元测试，不涉及嵌入式", "纯硬件连线问题", "不要使用 adk-unit-test-embedded；写单元测试"):
            with self.subTest(prompt=prompt):
                result = match_text(manifest, prompt, skill=unit, scope="skill")
                self.assertIs(result.get("match"), False, result)

    def test_implicit_context_metadata_fails_closed_and_absence_is_compatible(self) -> None:
        from agent_dev_kit.validation_contract import _validate_skills

        manifest = Manifest.load(ROOT)
        relative = "skills/adk-unit-test-embedded/SKILL.md"
        source = (ROOT / relative).read_text(encoding="utf-8")
        legacy = "\n".join(line for line in source.splitlines()
                           if not line.startswith("implicit_context:")) + "\n"
        with tempfile.TemporaryDirectory(prefix="adk-implicit-context-") as directory:
            root = Path(directory)
            path = root / relative
            path.parent.mkdir(parents=True)
            (root / "manifests").mkdir()
            shutil.copyfile(ROOT / "manifests/skill_content_contracts_v2.json",
                            root / "manifests/skill_content_contracts_v2.json")
            fixture = Manifest(root, manifest.data, root / "manifest.json")
            path.write_text(legacy, encoding="utf-8")
            self.assertTrue(match_text(fixture, "写单元测试").get("match"))
            for value in (None, [], "MCU", {}, [""], ["/"], ["MCU", 7]):
                with self.subTest(invalid=value):
                    field = "implicit_context: " + json.dumps(value) + "\n"
                    path.write_text(legacy.replace("version:", field + "version:", 1), encoding="utf-8")
                    failures: list[str] = []
                    _validate_skills(fixture, False, failures)
                    self.assertTrue(any("implicit_context" in failure for failure in failures), failures)
                    with self.assertRaisesRegex(ManifestError, "implicit_context"):
                        match_text(fixture, "MCU 写单元测试")

    def test_implicit_context_applies_to_same_group_promotion(self) -> None:
        manifest = Manifest.load(ROOT)
        with tempfile.TemporaryDirectory(prefix="adk-promoted-context-") as directory:
            root = Path(directory)
            paths = (
                "skills/adk-context-engineering/SKILL.md",
                "skills/adk-token-context-governance/SKILL.md",
                "manifests/skill_content_contracts_v2.json",
            )
            for relative in paths:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, target)
            path = root / paths[1]
            content = path.read_text(encoding="utf-8")
            path.write_text(content.replace("version:", 'implicit_context: ["MCU"]\nversion:', 1), encoding="utf-8")
            fixture = Manifest(root, manifest.data, root / "manifest.json")
            denied = match_text(fixture, "上下文工程")
            self.assertFalse(denied.get("match"), denied)
            self.assertEqual(denied.get("reason"), "promoted-primary-excluded", denied)
            self.assertEqual(denied.get("exclusion_reason"), "missing_implicit_context", denied)
            self.assertEqual(denied.get("mutation_permission"), "deny", denied)
            accepted = match_text(fixture, "MCU 项目；上下文工程")
            self.assertEqual(accepted.get("skill"), "adk-token-context-governance", accepted)
            self.assertTrue(accepted.get("selection_group_promoted"), accepted)
            self.assertEqual(accepted.get("mutation_permission"), "deny", accepted)
            supporting_path = root / paths[0]
            supporting = supporting_path.read_text(encoding="utf-8")
            supporting_path.write_text(
                supporting.replace("version:", 'implicit_context: ["MCU"]\nversion:', 1),
                encoding="utf-8",
            )
            explicit = match_text(fixture, "上下文工程", skill="adk-context-engineering")
            self.assertTrue(explicit.get("match"), explicit)

    def test_implicit_context_applies_to_secondary_primary_candidates(self) -> None:
        from agent_dev_kit.matcher import _next_primary_trigger

        manifest = Manifest.load(ROOT)
        self.assertIsNone(_next_primary_trigger(manifest, "写单元测试"))
        accepted = _next_primary_trigger(manifest, "MCU 工程；补 UART 单测")
        self.assertIsNotNone(accepted)
        self.assertEqual(accepted.get("skill"), "adk-unit-test-embedded", accepted)
        self.assertEqual(accepted.get("mutation_permission"), "deny", accepted)

    def test_implicit_context_keeps_existing_native_export_contract(self) -> None:
        from agent_dev_kit.compiler import export_assets

        manifest = Manifest.load(ROOT)
        with tempfile.TemporaryDirectory(prefix="adk-unit-export-") as directory:
            for target in ("claude-code", "opencode"):
                with self.subTest(target=target):
                    result = export_assets(manifest, target, Path(directory), ["release-hardening"])
                    self.assertEqual(result["status"], "pass", result)
                    paths = list(Path(result["output"]).rglob("adk-unit-test-embedded/SKILL.md"))
                    self.assertEqual(len(paths), 1, paths)
                    metadata = _frontmatter(paths[0])
                    self.assertEqual(metadata["name"], "adk-unit-test-embedded")
                    self.assertIn("MCU/RTOS", metadata["description"])
                    self.assertIn("host", metadata["description"])
                    # ADK-only eligibility metadata is not a native host gate.
                    self.assertNotIn("implicit_context", metadata)

    def test_all_cases_match_once_loaded_manifest(self) -> None:
        manifest = Manifest.load(ROOT)
        for line_number, skill, scope, expected, prompt in _cases():
            with self.subTest(line=line_number, skill=skill, scope=scope):
                actual = match_text(manifest, prompt, skill=skill, scope=scope).get("match") is True
                self.assertEqual(actual, expected)


    def test_source_only_routing_inventory_has_minimum_case_coverage(self) -> None:
        # These are deterministic matcher tests, never native runtime/effect evidence.
        isolated = _cases()
        competition = _catalog_cases()
        self.assertGreaterEqual(len(isolated) + len(competition), 100)
        self.assertIn(True, {case[3] for case in isolated})
        self.assertIn(False, {case[3] for case in isolated})
        self.assertEqual({case[2] for case in competition},
                         {"primary", "collision", "negated", "abstain"})

    def test_cli_smoke_uses_same_contract(self) -> None:
        _, skill, scope, _, prompt = next(item for item in _cases() if item[3])
        completed = subprocess.run(
            ["bash", str(ROOT / "scripts/devkit.sh"), "asset", "match", "--skill", skill, "--scope", scope, "--text", prompt],
            cwd=str(ROOT), check=False, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr or completed.stdout)



    def test_cli_optional_install_requirement_and_negation(self) -> None:
        # Run the *published CLI path*, not only the in-process matcher.
        # A catalog hit is not a native host installation receipt.
        cases = (
            ("继续吸收外部成熟方法，提升已有 Skills 的实际执行效果",
             0, "skill=adk-external-practice-absorption",
             "profile_availability=optional-skill-required"),
            ("不要吸收外部成熟方法", 1,
             "match=false decision=abstain", "mutation_permission=deny"),
        )
        for prompt, exit_code, first, second in cases:
            with self.subTest(prompt=prompt):
                completed = subprocess.run(
                    ["bash", str(ROOT / "scripts/devkit.sh"),
                     "asset", "match", "--text", prompt],
                    cwd=str(ROOT), check=False, text=True,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
                )
                self.assertEqual(completed.returncode, exit_code,
                                 completed.stderr or completed.stdout)
                self.assertIn(first, completed.stdout, completed.stdout)
                self.assertIn(second, completed.stdout, completed.stdout)


    def test_catalog_auto_selection_and_abstention(self) -> None:
        manifest = Manifest.load(ROOT)
        optional_names = {item["name"] for item in manifest.data["optional_skills"]}
        for line, identifier, kind, expected, competitor, prompt in _catalog_cases():
            with self.subTest(line=line, case=identifier, kind=kind):
                # Use the production public matcher across the *whole* catalog;
                # never substitute per-Skill scoring or a fixture-only selector.
                result = match_text(manifest, prompt, scope="auto")
                if expected == "-":
                    self.assertIs(result.get("match"), False, result)
                    self.assertEqual(result.get("decision"), "abstain", result)
                    self.assertEqual(result.get("mutation_permission"), "deny", result)
                else:
                    self.assertIs(result.get("match"), True, result)
                    self.assertEqual(result.get("skill"), expected, result)
                    self.assertEqual(result.get("runtime_role"), "primary", result)
                if competitor != "-":
                    self.assertNotEqual(result.get("skill"), competitor, result)
                    competitor_scope = "optional-skill" if competitor in optional_names else "skill"
                    explicit = match_text(manifest, prompt, skill=competitor, scope=competitor_scope)
                    if kind == "collision":
                        # The losing Skill really could have matched, so this
                        # proves automatic selection rather than a trivial hit.
                        self.assertIs(explicit.get("match"), True, explicit)
                    elif kind == "negated":
                        self.assertIs(explicit.get("match"), False, explicit)



    def test_optional_skill_is_not_implicitly_installed_by_a_catalog_hit(self) -> None:
        """Production matcher: routed and lexical Optional matches both need installation.

        Static catalog routing is not proof that the current target runtime
        contains the selected optional asset.  This tests the public structured
        response and the human-facing CLI formatter, not a native host install.
        """
        manifest = Manifest.load(ROOT)
        optional = "adk-external-practice-absorption"
        for prompt, source in (
            ("请评估参考实现，并吸收外部实践中的设计方法", "routing"),
            ("继续吸收外部成熟方法，提升已有 Skills 的实际执行效果",
             "optional_skill_trigger"),
        ):
            with self.subTest(prompt=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertIs(result.get("match"), True, result)
                self.assertEqual(result.get("skill"), optional, result)
                self.assertEqual(result.get("source"), source, result)
                self.assertEqual(result.get("profile_availability"),
                                 "optional-skill-required", result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)
                self.assertIn("profile_availability=optional-skill-required",
                              format_result(result))

        explicit = match_text(manifest, "继续吸收外部成熟方法",
                              skill=optional, scope="optional-skill")
        self.assertIs(explicit.get("match"), True, explicit)
        self.assertEqual(explicit.get("profile_availability"), "optional-skill-required",
                         explicit)

        core = match_text(manifest, "对标优质 Skills，先只读研究具体文件方法", scope="auto")
        self.assertEqual(core.get("skill"), "adk-skill-deep-analysis", core)
        self.assertNotEqual(core.get("profile_availability"), "optional-skill-required")

        refused = match_text(manifest, "不要吸收外部成熟方法", scope="auto")
        self.assertIs(refused.get("match"), False, refused)
        self.assertEqual(refused.get("mutation_permission"), "deny", refused)


    def test_portable_description_discovery_boundaries(self) -> None:
        """Only source metadata preflight; never native host routing evidence."""
        manifest = Manifest.load(ROOT)
        entries = {
            item["name"]: item["path"]
            for section in ("skills", "optional_skills")
            for item in manifest.data[section]
        }
        pairs = (
            ("adk-requirements-triage", "adk-lightweight-planning", ("需求不清", "验收"), "已明确", "需求不清"),
            ("adk-unit-test-embedded", "adk-test-strategy", ("单元测试", "断言"), "非", "断言"),
            ("adk-performance-profiling-embedded", "adk-code-simplification", ("性能分析", "真实负载"), "无指标", "真实负载"),
            ("adk-archive-governance", "adk-knowledge-archive", ("检查", "元数据"), "不负责", "检查"),
            ("adk-knowledge-archive", "adk-archive-governance", ("新建", "归档候选"), "不处理", "归档候选"),
            ("adk-task-breakdown", "adk-lightweight-planning", ("拆解", "并行边界"), "无需", "并行边界"),
            ("adk-commit-pr-quality-gate", "adk-code-review-loop", ("提交 PR", "测试证据"), "不能替代", "测试证据"),
            ("adk-release-versioning", "adk-embedded-release-orchestration", ("版本号", "发布基线"), "不执行", "Changelog"),
        )
        for owner, neighbor, signals, exclusion, distinct_signal in pairs:
            with self.subTest(owner=owner, neighbor=neighbor):
                own = _frontmatter(ROOT / entries[owner])
                other = _frontmatter(ROOT / entries[neighbor])
                self.assertEqual(own["name"], owner)
                self.assertEqual(other["name"], neighbor)
                description = own["description"]
                self.assertIsInstance(description, str)
                self.assertGreater(len(description.strip()), 10)
                self.assertLessEqual(len(description), 1024)
                for signal in signals:
                    self.assertIn(signal, description, (owner, signal))
                self.assertIn(exclusion, description, owner)
                self.assertNotIn(distinct_signal, other["description"], (owner, neighbor))


    def test_full_inventory_description_and_isolated_trigger_contract(self) -> None:
        """All declared Skills have both discovery boundaries and executable isolated match cases.

        This exercises the deterministic ADK matcher, not native host discovery or task success.
        """
        manifest = Manifest.load(ROOT)
        seen = set()
        for section, scope in (("skills", "skill"), ("optional_skills", "optional-skill")):
            for item in manifest.data[section]:
                name = item["name"]
                with self.subTest(name=name, scope=scope):
                    self.assertNotIn(name, seen)
                    seen.add(name)
                    metadata = _frontmatter(ROOT / item["path"])
                    self.assertEqual(metadata.get("name"), name)
                    description = metadata.get("description")
                    self.assertIsInstance(description, str)
                    self.assertGreaterEqual(len(description.strip()), 30)
                    self.assertLessEqual(len(description), 1024)
                    self.assertTrue(
                        any(marker in description for marker in ("用于", "适用", "面向")),
                        (name, "missing use-when language"),
                    )
                    self.assertTrue(
                        any(marker in description for marker in
                            ("不用于", "不负责", "不处理", "不执行", "不能替代", "无需", "不自动")),
                        (name, "missing exclusion language"),
                    )
                    positives = metadata.get("triggers")
                    negatives = metadata.get("non_triggers")
                    self.assertIsInstance(positives, list)
                    self.assertIsInstance(negatives, list)
                    self.assertTrue(positives)
                    self.assertTrue(negatives)
                    self.assertTrue(all(isinstance(value, str) and value.strip() for value in positives))
                    self.assertTrue(all(isinstance(value, str) and value.strip() for value in negatives))
                    positive = match_text(manifest, positives[0], skill=name, scope=scope)
                    negative = match_text(manifest, negatives[0], skill=name, scope=scope)
                    self.assertIs(positive.get("match"), True, (name, "positive", positive))
                    self.assertIs(negative.get("match"), False, (name, "negative", negative))
        self.assertEqual(len(seen), len(manifest.data["skills"]) + len(manifest.data["optional_skills"]))

    def test_goal_skill_route_positive_negative_and_no_generic_hijack(self) -> None:
        # Source-only matcher regression. Not evidence of native host invocation
        # or actual token savings.
        manifest = Manifest.load(ROOT)
        direct = (
            ("adk-goal-authoring", "生成Goal合同并保留原验收", True),
            ("adk-goal-authoring", "Goal怎么写才可以验证？", True),
            ("adk-goal-authoring", "已有Goal继续执行，不要重建", False),
            ("adk-goal-authoring", "只查看CI状态", False),
            ("adk-planning-execution-loop", "按现有计划继续执行并验证", True),
            ("adk-planning-execution-loop", "分阶段执行现有任务包", True),
            ("adk-planning-execution-loop", "计划审查和风险说明", False),
            ("adk-planning-execution-loop", "恢复摘要", False),
            ("adk-planning-execution-loop", "生成Goal合同", False),
            ("adk-planning-execution-loop", "仅查询CI状态", False),
        )
        for skill, prompt, expected in direct:
            with self.subTest(skill=skill, prompt=prompt):
                answer = match_text(manifest, prompt, skill=skill, scope="skill")
                self.assertIs(answer.get("match"), expected, answer)
        for prompt, expected in (
            ("生成Goal合同并保留原验收", "adk-goal-authoring"),
            ("按现有计划继续执行并验证", "adk-planning-execution-loop"),
        ):
            with self.subTest(auto=prompt):
                actual = match_text(manifest, prompt, scope="auto")
                self.assertIs(actual.get("match"), True, actual)
                self.assertEqual(actual.get("skill"), expected, actual)
        author = _frontmatter(ROOT / "skills/adk-goal-authoring/SKILL.md")
        execute = _frontmatter(ROOT / "skills/adk-planning-execution-loop/SKILL.md")
        self.assertNotIn("长期不收敛", author["triggers"])
        self.assertFalse({"计划审查", "长任务", "恢复摘要"} & set(execute["triggers"]))
        self.assertIn("不用于", author["description"])
        self.assertIn("不用于", execute["description"])

    def test_repo_drift_local_commands_refer_to_real_scripts(self) -> None:
        """Reject stale in-repository script references without guessing target project paths."""
        import re

        content = (ROOT / "skills/adk-repo-drift-remediation/SKILL.md").read_text(encoding="utf-8")
        commands = content.split("## Commands", 1)[1].split("## Evidence Template", 1)[0]
        paths = re.findall(r"(?m)^(?:rtk )?bash (scripts/[A-Za-z0-9_-]+\.sh)\b", commands)
        self.assertTrue(paths)
        for relative in paths:
            with self.subTest(script=relative):
                self.assertTrue((ROOT / relative).is_file(), relative)


    def test_negation_scope_and_paraphrase_regressions(self) -> None:
        """Source-only routing checks: negated actions are not selected as primary."""
        manifest = Manifest.load(ROOT)
        cases = (
            ("不要做性能分析，请只进行代码审查", "adk-code-review-loop", "adk-performance-profiling-embedded"),
            ("Do not brainstorm. Implement the approved plan.", None, "adk-structured-requirements-questioning"),
            ("按照已有方案推进，不要重新头脑风暴", None, "adk-structured-requirements-questioning"),
            ("先不用做代码审查，给我整理需求和验收标准", None, "adk-code-review-loop"),
            ("只读审查代码，不要修改文件", "adk-code-review-loop", None),
            ("排查偶发死锁，先不要修改代码", "adk-systematic-debugging", None),
            ("先聊聊方案和边界，不要直接实现", "adk-structured-requirements-questioning", None),
        )
        for prompt, expected, prohibited in cases:
            with self.subTest(prompt=prompt):
                result = match_text(manifest, prompt, scope="auto")
                if expected is not None:
                    self.assertEqual(result.get("skill"), expected, result)
                if prohibited is not None:
                    self.assertNotEqual(result.get("skill"), prohibited, result)
                if "不要修改" in prompt:
                    self.assertEqual(result.get("mutation_permission"), "deny", result)

    def test_worktree_creation_prohibition_does_not_revive_a_short_alias(self) -> None:
        manifest = Manifest.load(ROOT)
        for prompt in (
            "不要创建 worktree，在当前分支直接实现该修复",
            "Do not create a worktree. Implement the fix in the current branch.",
            "Never create a new worktree; use the current branch.",
            "请勿新建工作树，只读审查代码",
        ):
            with self.subTest(prohibited=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertNotEqual(result.get("skill"), "adk-worktree-governance", result)
        for prompt in (
            "创建 worktree 隔离这次修复",
            "不要头脑风暴，请创建 worktree 实现修复",
            "不要创建 worktree；之后需要 worktree 隔离实现",
        ):
            with self.subTest(affirmative=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertEqual(result.get("skill"), "adk-worktree-governance", result)
                self.assertEqual(result.get("mutation_permission"), "workspace-write", result)

    def test_creation_negation_accepts_composed_target_modifiers(self) -> None:
        manifest = Manifest.load(ROOT)
        for prompt in (
            "不要创建新的 Git worktree，直接修复当前分支的代码",
            "不创建新工作树，直接修复当前分支的代码",
            "Don't create a git worktree; 直接修复当前分支",
            "Do not create any worktree; 直接修复当前分支",
            "请勿新建一个新的 Git 工作树，直接修复当前分支",
            "Never create another new git worktree; 直接修复当前分支",
        ):
            with self.subTest(prohibited=prompt):
                result = match_text(manifest, prompt)
                self.assertNotEqual(result.get("skill"), "adk-worktree-governance", result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)
        for prompt in (
            "不要更新 ADR，请创建新的 Git worktree 修复驱动",
            "不要创建 worktree 做文档；创建新的 Git worktree 修复驱动",
            "不要创建 worktree，然后请创建新的 Git worktree 实现修复",
        ):
            with self.subTest(affirmative=prompt):
                result = match_text(manifest, prompt)
                self.assertEqual(result.get("skill"), "adk-worktree-governance", result)
                self.assertEqual(result.get("mutation_permission"), "workspace-write", result)

    def test_explained_actions_do_not_become_authoring_or_implementation(self) -> None:
        manifest = Manifest.load(ROOT)
        for prompt, prohibited in (
            ("请解释编写 ADR 的方法", "adk-adr-writer"),
            ("只读解释“更新 ADR”这个术语与接口契约的关系", "adk-adr-writer"),
            ("请解释为什么更新 ADR 有助于接口契约追溯", "adk-adr-writer"),
            ("只读审查代码中的更新 ADR 实现", "adk-adr-writer"),
            ("请解释如何实现 RTOS SPI DMA 驱动", "adk-driver-implementation"),
            ("请说明怎样实现一个 RTOS SPI 驱动", "adk-driver-implementation"),
        ):
            with self.subTest(mentioned_action=prompt):
                result = match_text(manifest, prompt)
                self.assertNotEqual(result.get("skill"), prohibited, result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)
                explicit = match_text(manifest, prompt, skill=prohibited, scope="skill")
                self.assertIs(explicit.get("match"), False, explicit)
        for prompt, expected, permission in (
            ("请编写 ADR，解释接口契约的取舍", "adk-adr-writer", "deny"),
            ("解释 API设计 的风险，然后请更新 ADR", "adk-adr-writer", "deny"),
            ("不要解释如何编写 ADR，请直接编写 ADR", "adk-adr-writer", "deny"),
            ("请实现 RTOS SPI DMA 驱动，并解释设计取舍", "adk-driver-implementation", "workspace-write"),
            ("不要解释驱动原理；请实现 RTOS SPI DMA 驱动", "adk-driver-implementation", "workspace-write"),
        ):
            with self.subTest(requested_action=prompt):
                result = match_text(manifest, prompt)
                self.assertEqual(result.get("skill"), expected, result)
                self.assertEqual(result.get("mutation_permission"), permission, result)

    def test_first_explain_then_act_preserves_question_objects(self) -> None:
        manifest = Manifest.load(ROOT)
        for prompt, expected, permission in (
            ("先说明方案再实现驱动", "adk-driver-implementation", "workspace-write"),
            ("先说明方案再实现 RTOS SPI DMA 驱动", "adk-driver-implementation", "workspace-write"),
            ("先解释隔离价值再创建 worktree", "adk-worktree-governance", "deny"),
            ("请先解释取舍再更新 ADR", "adk-adr-writer", "deny"),
            ("请先解释取舍然后更新 ADR", "adk-adr-writer", "deny"),
        ):
            with self.subTest(sequence=prompt):
                result = match_text(manifest, prompt)
                self.assertEqual(result.get("skill"), expected, result)
                self.assertEqual(result.get("mutation_permission"), permission, result)
        for prompt, prohibited in (
            ("解释为什么再实现 RTOS SPI DMA 驱动", "adk-driver-implementation"),
            ("解释为何再更新 ADR", "adk-adr-writer"),
            ("请先解释为什么再实现 RTOS SPI DMA 驱动", "adk-driver-implementation"),
            ("请先说明怎样先分析再实现驱动", "adk-driver-implementation"),
            ("请先解释是否再创建 worktree", "adk-worktree-governance"),
            ("先说明方案再不要实现驱动", "adk-driver-implementation"),
            ("先说明方案再解释如何实现驱动", "adk-driver-implementation"),
        ):
            with self.subTest(question_or_denial=prompt):
                result = match_text(manifest, prompt)
                self.assertNotEqual(result.get("skill"), prohibited, result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)

    def test_adr_authoring_action_owns_the_interface_topic(self) -> None:
        manifest = Manifest.load(ROOT)
        for prompt in (
            "请写ADR，记录接口契约的设计取舍",
            "把这个 API 设计决定写成 ADR，不修改代码",
            "请更新 ADR，记录 API设计 的兼容取舍",
            "请将设计接口时确定的错误码方案记录为 ADR",
        ):
            with self.subTest(authoring=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertEqual(result.get("skill"), "adk-adr-writer", result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)
        for prompt, expected in (
            ("只读解释 ADR 概念", None),
            ("什么是 ADR？", None),
            ("按 ADR 实现接口契约", "adk-interface-contract-design"),
            ("不要写 ADR，请设计接口并验证兼容性", "adk-interface-contract-design"),
            ("不用更新 ADR，只读审查代码", "adk-code-review-loop"),
            ("请审查代码里生成 ADR 文档的实现", None),
        ):
            with self.subTest(near_miss=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertNotEqual(result.get("skill"), "adk-adr-writer", result)
                if expected is not None:
                    self.assertEqual(result.get("skill"), expected, result)

    def test_driver_implementation_accepts_bounded_target_modifiers(self) -> None:
        manifest = Manifest.load(ROOT)
        for prompt, permission in (
            ("请实现 RTOS SPI DMA 驱动，补超时和恢复测试", "workspace-write"),
            ("请为 Linux 实现 I2C 驱动", "workspace-write"),
            ("在 FreeRTOS 上编写 SPI DMA 驱动，不执行设备刷写", "deny"),
            ("请写裸机 UART 驱动", "deny"),
            ("只读评估实现 RTOS SPI DMA 驱动的方案", "deny"),
        ):
            with self.subTest(implementation=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertEqual(result.get("skill"), "adk-driver-implementation", result)
                self.assertEqual(result.get("mutation_permission"), permission, result)
                self.assertEqual(result.get("effect_scope"), "workspace", result)
                self.assertEqual(result.get("escalation_effects"), [], result)
        for prompt in (
            "解释 RTOS SPI DMA 驱动的原理",
            "不要实现 RTOS SPI DMA 驱动，只做代码审查",
            "请实现 Selenium 浏览器驱动",
            "请实现接口；文档介绍 RTOS SPI DMA 驱动",
        ):
            with self.subTest(near_miss=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertNotEqual(result.get("skill"), "adk-driver-implementation", result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)
        for prompt in ("不要编写 RTOS SPI DMA 驱动", "不要编写驱动"):
            with self.subTest(explicit_negation=prompt):
                result = match_text(manifest, prompt, skill="adk-driver-implementation", scope="skill")
                self.assertIs(result.get("match"), False, result)

    def test_embedded_domain_routing_uses_intent_not_bare_nouns(self) -> None:
        """Source-only regression: specialist noun must not grant migration/build action."""
        manifest = Manifest.load(ROOT)
        cases = (
            ("SSC305 的 /dev/root 是 squashfs，df 显示100%，这正常吗？",
             "adk-systematic-debugging"),
            ("只分析UBIFS只读故障，不做OTA布局迁移",
             "adk-systematic-debugging"),
            ("UBIFS 并发写后变只读，先定位根因，不要修改分区",
             "adk-systematic-debugging"),
            ("Buildroot 交叉编译 exfatprogs 失败，提示缺少 aclocal",
             "adk-systematic-debugging"),
            ("FreeRTOS 的 FromISR 偶发断言，中断优先级设为0",
             "adk-interrupt-dma-patterns"),
            ("DMA偶发读到旧数据，buffer加volatile可以吗？",
             "adk-interrupt-dma-patterns"),
            ("Linux DMA cache coherency issue during receive",
             "adk-interrupt-dma-patterns"),
            ("MM32SPIN023C 随机 HardFault，怎么收集现场？",
             "adk-hardware-debugging"),
            ("GD32L235 进入低功耗后无法唤醒",
             "adk-hardware-debugging"),
            ("MQTT DNS resolution failed，WiFi仍然连接，怎么排查？",
             "adk-systematic-debugging"),
            ("SPI屏背光亮无图，初始化没报错", "adk-driver-bringup-checklist"),
            ("用 CMake 交叉编译 ARM 工程", "adk-cmake-cross-build"),
            ("Buildroot 的 CMake package 交叉编译失败", "adk-cmake-cross-build"),
            ("评估 UBIFS转SquashFS 的数据保留及迁移回滚方案",
             "adk-embedded-storage-layout-migration"),
            ("只评估OTA布局迁移风险，不执行迁移",
             "adk-embedded-storage-layout-migration"),
        )
        for prompt, expected in cases:
            with self.subTest(prompt=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertIs(result.get("match"), True, result)
                self.assertEqual(result.get("skill"), expected, result)
                self.assertEqual(result.get("runtime_role"), "primary", result)
                self.assertEqual(result.get("mutation_permission"), "deny", result)

        for prompt in ("只读解释SquashFS概念", "普通交叉编译概念介绍"):
            with self.subTest(prompt=prompt):
                result = match_text(manifest, prompt, scope="auto")
                self.assertNotEqual(result.get("skill"), "adk-embedded-storage-layout-migration")
                self.assertNotEqual(result.get("skill"), "adk-cmake-cross-build")
                self.assertEqual(result.get("mutation_permission"), "deny")

    def test_embedded_audit_method_and_reference_boundaries(self) -> None:
        """Source-only policy checks, not claimed board or native-runtime evidence."""
        def body(path: str) -> str:
            return (ROOT / path).read_text(encoding="utf-8")

        irq = body("skills/adk-interrupt-dma-patterns/references/details.md")
        self.assertNotIn("devmem2 <NVIC", irq)
        self.assertIn("不是直接测 IRQ entry latency", irq)
        self.assertIn("rtos-isr-dma-diagnostics.md", irq)

        hil = body("skills/adk-integration-hil-sil/SKILL.md")
        self.assertNotIn("-DTARGET_SIM=ON", hil)
        self.assertNotIn("scripts/ci_test.sh --", hil)
        self.assertIn("compile-only", hil)
        self.assertIn("not-run", hil)

        protocol = body("skills/adk-protocol-stack-integration/SKILL.md")
        self.assertNotIn('scapy.all.sniff(filter=', protocol)
        self.assertIn("Python API", protocol)

        unit = body("skills/adk-unit-test-embedded/SKILL.md")
        self.assertIn("MC/DC", unit)
        self.assertIn("不等于 MC/DC", unit)
        self.assertNotIn("≥80%", unit)

        cmake = body("skills/adk-cmake-cross-build/SKILL.md")
        self.assertIn("CROSSCOMPILING_EMULATOR", cmake)
        self.assertIn("compile-only", cmake)
        self.assertIn("not-run", cmake)

        static = body("skills/adk-static-analysis-c-cpp/SKILL.md")
        self.assertIn("--error-exitcode=1", static)
        self.assertIn("--warnings-as-errors", static)
        self.assertIn("BASE_SHA", static)
        self.assertIn("非零", static)

        production = body("skills/adk-embedded-release-orchestration/SKILL.md")
        self.assertIn("multi-mcu-ota-recovery.md", production)
        fault = body("skills/adk-hardware-debugging/SKILL.md")
        self.assertIn("mcu-fault-reset-wakeup.md", fault)
        self.assertIn("Cortex-M0", fault)
        sysdebug = body("skills/adk-systematic-debugging/SKILL.md")
        self.assertIn("embedded-diagnosis-branches.md", sysdebug)
        perf = body("skills/adk-performance-profiling-embedded/SKILL.md")
        self.assertIn("mcu-memory-footprint.md", perf)

        for reference in (
            "skills/adk-hardware-debugging/references/mcu-fault-reset-wakeup.md",
            "skills/adk-interrupt-dma-patterns/references/rtos-isr-dma-diagnostics.md",
            "skills/adk-systematic-debugging/references/embedded-diagnosis-branches.md",
            "skills/adk-embedded-release-orchestration/references/multi-mcu-ota-recovery.md",
            "skills/adk-performance-profiling-embedded/references/mcu-memory-footprint.md",
        ):
            with self.subTest(reference=reference):
                self.assertTrue((ROOT / reference).is_file())

    def test_interactive_discovery_modes_and_routing(self) -> None:
        """Source-only routing/contract checks, not native E2/E4 evidence."""
        import json

        manifest = Manifest.load(ROOT)
        corpus = json.loads((ROOT / "tests/fixtures/interactive_discovery_cases.json").read_text(encoding="utf-8"))
        self.assertEqual(corpus["schema"], "adk-interactive-discovery-cases/v1")
        self.assertEqual(corpus["evidence_layer"], "source-test")
        self.assertGreaterEqual(len(corpus["cases"]), 8)
        skill = (ROOT / "skills/adk-structured-requirements-questioning/SKILL.md").read_text(encoding="utf-8")
        metadata = _frontmatter(ROOT / "skills/adk-structured-requirements-questioning/SKILL.md")
        contract = json.loads((ROOT / "manifests/skill_content_contracts_v2.json").read_text(encoding="utf-8"))
        definition = contract["overrides"]["adk-structured-requirements-questioning"]
        self.assertEqual(definition["runtime_role"], "primary")
        self.assertEqual(definition["effect_ceiling"], "read-only")
        self.assertIn("brainstorm", metadata["description"].lower())
        self.assertIn("Grill Me", metadata["description"])
        for marker in ("Explore protocol", "Challenge protocol", "Frontier", "Look before asking",
                       "User-confirmed decisions", "Cross-mode convergence"):
            self.assertIn(marker, skill)
        for case in corpus["cases"]:
            with self.subTest(case=case["id"]):
                result = match_text(manifest, case["prompt"], scope="auto")
                if case["expected_primary"] is None:
                    self.assertIs(result.get("match"), False, result)
                else:
                    self.assertIs(result.get("match"), True, result)
                    self.assertEqual(result.get("skill"), case["expected_primary"], result)
                self.assertEqual(result.get("mutation_permission"), case["expected_mutation"], result)
                self.assertTrue(case["behavior_obligation"].strip())

if __name__ == "__main__":
    unittest.main()
