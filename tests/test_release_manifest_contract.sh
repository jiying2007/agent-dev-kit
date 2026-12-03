#!/usr/bin/env bash
set -euo pipefail

python3 -m unittest discover -s tests -p test_archive_resource_bounds.py
python3 -m unittest discover -s tests -p test_release_ci_authority.py
python3 -m unittest discover -s tests -p test_release_integrity.py

python3 - <<'PY'
from __future__ import annotations

import io
import json
import sys
import tarfile
import tempfile
from pathlib import Path

from agent_dev_kit.distribution import validate_release_artifact, validate_release_manifest
from agent_dev_kit.distribution.release_artifacts import SOURCE_DISTRIBUTION_DIRECTORIES, SOURCE_DISTRIBUTION_FILES

sys.path.insert(0, str(Path.cwd() / "tests"))
from release_archive_fixture import release_fixture

root = Path.cwd()
assert (root / "manifest.json").is_file(), "canonical manifest.json is missing"
assert not (root / "manifest.yaml").exists(), "retired manifest.yaml surface returned"
assert not (root / "scripts/release-manager.sh").exists(), "legacy shell release manager returned"
assert (root / "src/agent_dev_kit/release.py").is_file(), "canonical Python release control plane is missing"
release_source = (root / "src/agent_dev_kit/release.py").read_text(encoding="utf-8")
release_artifacts_source = (root / "src/agent_dev_kit/distribution/release_artifacts.py").read_text(encoding="utf-8")
for retired in (
    "_install_legacy_release_bundle",
    "_previous_release_migration",
    "legacy-bundle-v2",
    "target-contract-hard-cut",
    "enforce_current_contract",
):
    assert retired not in release_source, f"retired release compatibility path returned: {retired}"
assert "schema_version\") not in {1, 2}" not in release_artifacts_source
assert "schema_version\") != 2" in release_artifacts_source
for relative in SOURCE_DISTRIBUTION_DIRECTORIES:
    assert (root / relative).is_dir(), f"declared release source directory is missing: {relative}"
for relative in SOURCE_DISTRIBUTION_FILES:
    assert (root / relative).is_file(), f"declared release source file is missing: {relative}"
assert "contexts" not in SOURCE_DISTRIBUTION_DIRECTORIES
assert "NAVIGATION.md" not in SOURCE_DISTRIBUTION_FILES
workflow = (root / ".github/workflows/release.yml").read_text(encoding="utf-8")
assert "scripts/devkit.sh release check" in workflow, "release workflow bypasses canonical release check"
assert "scripts/devkit.sh release build --out dist" in workflow, "release workflow bypasses canonical release build"
trigger_section = workflow.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
assert trigger_section.startswith("  workflow_call:\n"), "canonical publisher must be reusable-call only"
assert "  push:" not in trigger_section and "  workflow_dispatch:" not in trigger_section
assert "github.event_name == 'workflow_run'" in workflow and "github.ref == 'refs/heads/main'" in workflow
assert 'git merge-base --is-ancestor "$CALLED_RELEASE_COMMIT" refs/remotes/origin/main' in workflow
assert "orphan repair cannot borrow another commit's CI evidence" in workflow
assert "successful_main_ci_run_id:" in workflow, "release workflow missing successful-main CI reuse contract"
assert "- name: Validate successful main CI reuse" in workflow, "release workflow missing independent CI reuse verification"
assert "bash tests/run_all.sh --quick" in workflow, "trusted main release path missing quick regression smoke"
assert "bash tests/run_all.sh" in workflow, "untrusted release path missing full regression"
assert "release-manager.sh" not in workflow, "release workflow references retired shell release manager"
assert "manifest.yaml" not in workflow, "release workflow references retired YAML manifest"
assert "- name: Publish GitHub Release" in workflow, "release workflow does not publish a GitHub Release"
assert 'gh release create "$RELEASE_TAG"' in workflow, "release workflow missing GitHub Release creation"
assert 'gh release download "$RELEASE_TAG"' in workflow, "release retry does not verify existing GitHub Release assets"
assert 'cmp "$archive"' in workflow and 'cmp "$checksum"' in workflow and 'cmp "$contract"' in workflow, "release retry must compare all validated assets"

release_manifest, members = release_fixture()
version = release_manifest["version"]
assert validate_release_manifest(release_manifest)["status"] == "pass"

mismatch = json.loads(json.dumps(release_manifest))
mismatch["release_eligible"] = True
validation = validate_release_manifest(mismatch)
assert validation["status"] == "fail"
assert any("release_eligible must match" in item for item in validation["failures"])

with tempfile.TemporaryDirectory() as temp:
    artifact = Path(temp) / f"agent-dev-kit-{version}.tar.gz"
    with tarfile.open(artifact, "w:gz") as archive:
        for name, payload in members + [("release-manifest.json", json.dumps(release_manifest).encode())]:
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    result = validate_release_artifact(artifact)
    assert result["status"] == "pass"
    assert result["manifest_sha256"] == release_manifest["manifest_sha256"]
    assert result["sbom_sha256"] == release_manifest["sbom"]["sha256"]

print("[PASS] canonical Python release control plane and release manifest identities are fail-closed")
PY

python3 tests/test_install_upgrade.py ReleaseUpgradeRehearsalTest

python3 - <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from agent_dev_kit.wheel_reproducibility import _difference, _freeze

with TemporaryDirectory() as directory:
    left, right = (Path(directory) / filename for filename in ("left.whl", "right.whl"))
    with ZipFile(left, "w") as archive:
        archive.writestr(ZipInfo("stable.py", (2026, 1, 1, 0, 0, 0)), "same")
        archive.writestr("changed.py", "before")
        archive.writestr("removed.py", "old")
    with ZipFile(right, "w") as archive:
        archive.writestr("changed.py", "after")
        archive.writestr(ZipInfo("stable.py", (2026, 1, 2, 0, 0, 0)), "same")
        archive.writestr("added.py", "new")
    delta = _difference(left, right)
    assert delta["added"] == ["added.py"] and delta["removed"] == ["removed.py"]
    assert delta["entry_order_changed"]
    by_path = {item["path"]: item["fields"] for item in delta["changed"]}
    assert "content" in by_path["changed.py"]
    assert by_path["stable.py"] == ["timestamp"]

with TemporaryDirectory() as directory:
    root = Path(directory)
    source = root / "source"
    (source / "src").mkdir(parents=True)
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        (source / name).write_text("test\n", encoding="utf-8")
    module = source / "src" / "data.py"
    module.write_text("payload\n", encoding="utf-8")
    module.chmod(0o664)
    baseline = _freeze(source, root / "baseline")
    module.chmod(0o644)
    assert _freeze(source, root / "normalized") == baseline
    module.chmod(0o755)
    assert _freeze(source, root / "executable") != baseline
PY
