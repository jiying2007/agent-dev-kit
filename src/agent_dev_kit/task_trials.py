"""Bind task input/state/assigned exposure before the existing trial comparator.

An adk-task-trials/v1 document extends a frozen effect plan with task_bindings
(task_id, input_snapshot_sha256, workspace_snapshot_sha256, source_sha), a
grader_id, provenance and two conditions mapping each task_id to its assigned
(target_skill, expected, content_sha256). Trials use digest-bound observation
references. The plan's dataset_ref binds all these controls. Registration
remains caller declared. source_sha is the initial TASK repository commit;
ADK old/new versions are identified by the existing asset bundle digests.
Missing actual Skill loads stay in the assigned population; wrong versions,
control contamination and state drift fail closed. No candidate is executed.
"""

from __future__ import annotations

import re
from itertools import zip_longest
from pathlib import Path
from typing import Any

from .agent_value_contracts import load_contract
from .effect_trials import _compare_effect_trials
from .model import Manifest, ManifestError, canonical_json_bytes, sha256_bytes
from .privacy_ref import validate_identifier, validate_sha256
from .strict_json import loads
from .task_evidence import (
    ImportedTaskEvidence, _Package, _choice, _list, _object, _read_task_evidence, _reference, _timestamp,
    publish_task_report,
)

MAX_OBSERVATIONS = 120
MAX_CAMPAIGN_BYTES = 64 * 1024 * 1024


def _ref(value: Any) -> str:
    return "ref:" + sha256_bytes(canonical_json_bytes(value))


def task_trial_controls_ref(document: dict[str, Any]) -> str:
    """Bind the predeclared task population and assignment into dataset_ref."""
    value = {"schema_version": "adk-task-trial-controls/v1", **{key: document[key] for key in (
        "task_bindings", "conditions", "grader_id", "provenance",
    )}}
    if "failure_replay" in document:
        value["failure_replay"] = document["failure_replay"]
    return _ref(value)


def _task_bindings(value: Any) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for raw in _list(value, 128, "task bindings"):
        item = _object(raw, {"task_id", "input_snapshot_sha256", "workspace_snapshot_sha256", "source_sha"},
                       "task binding")
        task_id = validate_identifier(item["task_id"], "planned task id")
        if task_id in result:
            raise ManifestError("task trials: duplicate task binding")
        for key in ("input_snapshot_sha256", "workspace_snapshot_sha256"):
            validate_sha256(item[key], "planned snapshot digest")
        if not isinstance(item["source_sha"], str) or re.fullmatch(r"[0-9a-f]{40}", item["source_sha"]) is None:
            raise ManifestError("task trials: invalid planned source SHA")
        result[task_id] = item
    if not result:
        raise ManifestError("task trials: missing task bindings")
    return result


def _conditions(value: Any, tasks: dict[str, dict[str, Any]]) -> dict[str, Any]:
    result = _object(value, {"baseline", "candidate"}, "assigned conditions")
    for side in result:
        assigned = _object(result[side], set(tasks), "per-task assignments")
        for condition in assigned.values():
            item = _object(condition, {"target_skill", "expected", "content_sha256"}, "assigned exposure")
            validate_identifier(item["target_skill"], "planned skill")
            _choice(item["expected"], {"loaded", "absent"}, "planned exposure")
            validate_sha256(item["content_sha256"], "planned skill digest")
    if any(result["baseline"][task]["target_skill"] != result["candidate"][task]["target_skill"] for task in tasks):
        raise ManifestError("task trials: conditions must target the same skill for each task")
    return result


def _first_divergence(before: ImportedTaskEvidence, after: ImportedTaskEvidence, *,
                      infrastructure_ok: bool) -> dict[str, Any]:
    refs = {"baseline_events_ref": before.report["bindings"]["events_ref"],
            "candidate_events_ref": after.report["bindings"]["events_ref"]}
    if not infrastructure_ok:
        return {"status": "insufficient-evidence", "reason": "infrastructure-failed", **refs}
    include_model = before.model_events_complete and after.model_events_complete
    sides = [
        (item for item in evidence.projected_events if include_model or item[1] != "model-call")
        for evidence in (before, after)
    ]
    scope = "recorded-events" if include_model else "process-events-only"
    for position, (left, right) in enumerate(zip_longest(*sides), 1):
        if left is not None and right is not None and left[1:] == right[1:]:
            continue
        return {"status": "diverged", "scope": scope, "position": position, **refs,
                "baseline": None if left is None else {"sequence": left[0], "kind": left[1]},
                "candidate": None if right is None else {"sequence": right[0], "kind": right[1]}}
    return {"status": "match" if include_model else "insufficient-evidence",
            "scope": scope, **refs}


def _compare(package: _Package, manifest: Manifest, *,
             diagnostics: bool = False) -> tuple[dict[str, Any], tuple[Path, ...]]:
    raw = package.read(package.name)
    decoded = loads(raw)
    fields = {"schema_version", "provenance", "plan", "task_bindings", "conditions", "grader_id", "trials"}
    if isinstance(decoded, dict) and "failure_replay" in decoded:
        fields.add("failure_replay")
    data = _object(decoded, fields, "task trial input")
    if data["schema_version"] != "adk-task-trials/v1":
        raise ManifestError("task trials: unsupported schema")
    provenance = _choice(data["provenance"], {"recorded-task", "synthetic-fixture"}, "campaign provenance")
    tasks = _task_bindings(data["task_bindings"])
    replay = None
    if "failure_replay" in data:
        replay = _object(data["failure_replay"], {"task_id", "check"}, "failure replay")
        task = validate_identifier(replay["task_id"], "replay task")
        check = validate_identifier(replay["check"], "replay acceptance check")
        if task not in tasks or not check.startswith("acceptance/"):
            raise ManifestError("task trials: replay must reference a planned acceptance check")
    conditions = _conditions(data["conditions"], tasks)
    grader = validate_identifier(data["grader_id"], "planned grader")
    plan = data["plan"]
    if (not isinstance(plan, dict) or not isinstance(plan.get("controls"), dict)
            or not isinstance(plan.get("task_ids"), list) or any(not isinstance(item, str) for item in plan["task_ids"])
            or set(plan["task_ids"]) != set(tasks)
            or plan["controls"].get("dataset_ref") != task_trial_controls_ref(data)):
        raise ManifestError("task trials: frozen plan must bind the complete task input/state population")
    plan_ref, controls_ref = _ref(plan), _ref(plan["controls"])
    window = plan.get("window")
    if not isinstance(window, dict):
        raise ManifestError("task trials: missing observation window")
    registered = _timestamp(plan.get("registered_at"))
    start, through = (_timestamp(window.get(key)) for key in ("from", "through"))
    contract = load_contract(manifest.root / "manifests/agent_value_contracts.json")
    trials: list[dict[str, Any]] = []
    inputs: list[Path] = []
    observations: set[str] = set()
    observation_refs: list[str] = []
    bytes_read = 0
    acceptance_compositions: dict[str, str] = {}
    replay_counts = {"baseline": 0, "candidate": 0}
    divergences = []
    for raw_trial in _list(data["trials"], 64, "task trials"):
        trial = _object(raw_trial, {"trial_id", "infrastructure_status", "baseline", "candidate"}, "task trial")
        if replay is not None and trial["infrastructure_status"] == "failed":
            raise ManifestError("task trials: infrastructure failure invalidates registered replay")
        composed: dict[str, Any] = {"trial_id": trial["trial_id"], "infrastructure_status": trial["infrastructure_status"]}
        observations_by_side: dict[str, dict[str, ImportedTaskEvidence]] = {"baseline": {}, "candidate": {}}
        for side in ("baseline", "candidate"):
            runs = []
            for reference in _list(trial[side], 128, "task observations"):
                relative, digest = _reference(reference)
                if relative in observations or len(observations) >= MAX_OBSERVATIONS:
                    raise ManifestError("task trials: duplicate or excessive observations")
                observations.add(relative)
                # Descriptor-relative checking first, then the imported binding
                # must match these exact bytes even if the path changes later.
                observation_bytes, observation_ref = package.checked(reference)
                imported = _read_task_evidence(package.directory / relative, manifest, contract,
                                               project_events=diagnostics)
                bytes_read += imported.bytes_read
                if bytes_read + package.total > MAX_CAMPAIGN_BYTES:
                    raise ManifestError("task trials: campaign byte limit")
                report = imported.report
                binding = report["bindings"]
                run = report["run_evidence"]
                task_id = run["trace_summary"]["task_id"]
                if binding["observation_ref"] != "ref:" + digest:
                    raise ManifestError("task trials: observation changed during import")
                if report["provenance"] != provenance:
                    raise ManifestError("task trials: synthetic and recorded provenance must not mix")
                if task_id not in tasks:
                    raise ManifestError("task trials: unexpected task")
                if diagnostics:
                    observations_by_side[side][task_id] = imported
                expected = tasks[task_id]
                if (binding["input_snapshot_ref"] != "ref:" + expected["input_snapshot_sha256"]
                        or binding["workspace_snapshot_ref"] != "ref:" + expected["workspace_snapshot_sha256"]
                        or binding["source_sha"] != expected["source_sha"]):
                    raise ManifestError("task trials: input or initial workspace/source drift")
                if report["assigned_exposure"] != conditions[side][task_id] or binding["grader_id"] != grader:
                    raise ManifestError("task trials: assignment or grader differs from frozen controls")
                observation = loads(observation_bytes)["run"]
                started, finished = (_timestamp(observation[key]) for key in ("started_at", "finished_at"))
                if not registered <= start <= started <= finished <= through:
                    raise ManifestError(f"task trials: {task_id} run falls outside the registered observation window")
                summary = run["trace_summary"]
                if replay is not None and replay["task_id"] == task_id:
                    observed = [item["status"] for item in summary["verification"]
                                if item["name"] == replay["check"] and item["evidence_ref"]]
                    expected_status = "failed" if side == "baseline" else "passed"
                    if observed != [expected_status]:
                        raise ManifestError(f"task trials: registered failure replay differs on {side}")
                    replay_counts[side] += 1
                # Names bind composition only. Status and evidence differ by run;
                # identical names do not attest to identical grader semantics.
                composition = _ref({
                    "checks": sorted(item["name"] for item in summary["verification"]
                                     if item["name"].startswith("acceptance/")),
                    "guardrails": sorted(item["name"] for item in summary["guardrails"]
                                         if item["name"].startswith("artifact/")),
                })
                if acceptance_compositions.setdefault(task_id, composition) != composition:
                    raise ManifestError(f"task trials: {task_id} acceptance composition differs across observations")
                # Do not filter by primary_skill, wrong_skill, task outcome or
                # whether a load happened. Compare the entire assigned group.
                runs.append({"run": run, "plan_ref": plan_ref, "controls_ref": controls_ref})
                inputs.extend(imported.inputs)
                observation_refs.append(observation_ref)
            composed[side] = runs
        trials.append(composed)
        if diagnostics:
            baseline, candidate = observations_by_side["baseline"], observations_by_side["candidate"]
            for task_id in sorted(baseline.keys() & candidate.keys()):
                divergences.append({"trial_id": trial["trial_id"], "task_id": task_id, **_first_divergence(
                    baseline[task_id], candidate[task_id], infrastructure_ok=trial["infrastructure_status"] == "ok"
                )})
    comparison = _compare_effect_trials({"schema_version": "adk-effect-trials/v1", "plan": plan, "trials": trials},
                                        manifest, contract)
    if replay is not None and not all(replay_counts.values()):
        raise ManifestError("task trials: replay observations are incomplete")
    result = {
        "schema_version": "adk-task-trial-comparison/v1", "status": "compared", "verdict": comparison["verdict"],
        "provenance": provenance, "trust": "caller-observed", "evidence_scope": "test-only",
        "quality_evidence_eligible": False, "release_authorized": False, "raw_content_stored": False,
        "lifecycle_authority": "none-evidence-only", "pairing_authority": "caller-observed-state-and-assignment-checked",
        "population": "all-assigned-observations", "task_plan_ref": _ref({key: data[key] for key in (
            "plan", "task_bindings", "conditions", "grader_id", "provenance",
        )}), "input_ref": "ref:" + sha256_bytes(raw), "observation_refs": observation_refs,
        "comparison": comparison,
    }
    if replay is not None:
        result["failure_replay"] = {**replay, "matched_observations": replay_counts,
                                    "status": "observed-check-reproduced-and-passed"}
    if diagnostics:
        result["event_comparisons"] = divergences
    inputs.extend(package.directory / name for name in package.cache)
    return result, tuple(inputs)


def compare_task_trials(input_path: Path, manifest: Manifest, *, output_path: Path | None = None,
                        diagnostics: bool = False) -> dict[str, Any]:
    """Import complete assigned task populations and reuse existing statistics.

    Identity separation, chronology, native skill loading and capture completeness
    remain caller observations. This checks supplied bytes and consistency, not
    native attestation or production eligibility.
    """
    package = _Package(input_path)
    try:
        report, inputs = _compare(package, manifest, diagnostics=diagnostics)
        if output_path is not None:
            publish_task_report(report, output_path, inputs + (
                manifest.root / "manifest.json", manifest.root / "manifests/agent_value_contracts.json",
            ))
        return report
    finally:
        package.close()
