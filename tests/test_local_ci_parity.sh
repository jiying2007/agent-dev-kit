#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RUNNER="$ROOT_DIR/scripts/run-local-ci-parity.sh"
DOCKERFILE="$ROOT_DIR/tools/local-ci/Dockerfile"
ENTRYPOINT="$ROOT_DIR/tools/local-ci/entrypoint.sh"
HOSTED_CI="$ROOT_DIR/.github/workflows/ci.yml"
WAIVER="$ROOT_DIR/docs/changes/adk-terminal-contract-hardening/ci-waiver.json"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

for required in "$RUNNER" "$DOCKERFILE" "$ENTRYPOINT" "$HOSTED_CI" "$WAIVER" "$ROOT_DIR/docs/runbooks/local-ci-parity.md"; do
  [[ -f "$required" ]] || {
    echo "[FAIL] local CI parity contract file is missing: $required" >&2
    exit 1
  }
done

for package in binutils build-essential cmake file jq ninja-build; do
  rg -q "^[[:space:]]+${package}[[:space:]]" "$DOCKERFILE" || {
    echo "[FAIL] local CI image omits validation dependency: $package" >&2
    exit 1
  }
done
rg -Fq -- 'for tool in cc make cmake ctest ninja file size objdump python3 mktemp jq; do' "$ENTRYPOINT"

plan="$(bash "$RUNNER" --python 3.12 --mode full --dry-run)"
for token in \
  'transport=docker' \
  'source_mount=read-only' \
  'work_copy=isolated-tmpfs' \
  'network=gates-none,audit-bridge,prepare-build-network' \
  'credentials=not-mounted' \
  'release_authority=none' \
  'file_mode_inventory=git-index-bound' \
  'container_user=65532:65532' \
  'python=3.12'; do
  rg -Fq -- "$token" <<<"$plan" || {
    echo "[FAIL] local CI dry-run omitted boundary: $token" >&2
    exit 1
  }
done

fake_bin="$TMP_DIR/fake-bin"
mkdir -p "$fake_bin"
cat >"$fake_bin/docker" <<'SH'
#!/usr/bin/env bash
echo "[FAIL] unexpected Docker execution" >&2
exit 95
SH
cat >"$TMP_DIR/python-old" <<'SH'
#!/usr/bin/env bash
if [[ "${1:-}" == "-c" ]]; then echo "3.11.14 0"; exit 0; fi
echo "[FAIL] unsupported Python reached module call" >&2
exit 96
SH
chmod +x "$fake_bin/docker" "$TMP_DIR/python-old"
if ADK_PYTHON_BIN="$TMP_DIR/python-old" PATH="$fake_bin:$PATH" \
  bash "$RUNNER" --mode quick >"$TMP_DIR/host-old.out" 2>&1; then
  echo "[FAIL] local parity accepted unsupported host Python" >&2
  exit 1
fi
rg -Fq -- "ADK requires CPython 3.12.x" "$TMP_DIR/host-old.out"
rg -Fq -- 'source "${SCRIPT_DIR}/lib-python-runtime.sh"' "$RUNNER"
rg -Fq -- 'adk_select_python' "$RUNNER"
if rg -q '(^|[[:space:]])python3[[:space:]]+-[cm]' "$RUNNER"; then
  echo "[FAIL] local parity retained implicit python3 module calls" >&2
  exit 1
fi
for unsupported in 3.8 3.10 3.11 all; do
  if bash "$RUNNER" --python "$unsupported" --dry-run >/dev/null 2>&1; then
    echo "[FAIL] local CI parity accepted retired Python $unsupported" >&2
    exit 1
  fi
done

for token in \
  '--read-only' \
  '--network none' \
  '--network bridge' \
  '--user 65532:65532' \
  '--cap-drop ALL' \
  'no-new-privileges' \
  '--tmpfs /work:rw,exec,nosuid,nodev,size=2g,mode=1777' \
  'dst=/source,readonly' \
  'python:3.12-slim@sha256:'; do
  rg -Fq -- "$token" "$RUNNER" || {
    echo "[FAIL] local CI runner omitted hardening token: $token" >&2
    exit 1
  }
done

[[ "$(rg -c -- '--network none' "$RUNNER")" == "1" ]] || {
  echo "[FAIL] local CI runner must have exactly one offline gates container" >&2
  exit 1
}
[[ "$(rg -c -- '--network bridge' "$RUNNER")" == "1" ]] || {
  echo "[FAIL] local CI runner must limit bridge to one dependency audit container" >&2
  exit 1
}
for token in \
  'ADK_LOCAL_CI_PHASE=gates' \
  'ADK_LOCAL_CI_PHASE=audit' \
  'io.agent-dev-kit.local-ci.definition-sha256' \
  'tool_image_id[$version]=' \
  'local CI image contract mismatch'; do
  rg -Fq -- "$token" "$RUNNER" || {
    echo "[FAIL] local CI runner omitted phase or image identity contract: $token" >&2
    exit 1
  }
done
for token in '--check-receipt' '--verbose-success' 'local_ci_receipt' 'tail -n 120' '>"$gate_log" 2>&1'; do
  rg -Fq -- "$token" "$RUNNER" || {
    echo "[FAIL] local CI runner omitted bounded output or receipt contract: $token" >&2
    exit 1
  }
done

for token in \
  'mktemp -d' \
  'source_snapshot_sha256=' \
  'source_transport_tar_sha256=' \
  'file_mode_inventory_sha256=' \
  'sha256sum "$SNAPSHOT_TAR"' \
  'sha256sum "$MODE_INVENTORY"' \
  'src=$SNAPSHOT_SOURCE,dst=/source,readonly'; do
  rg -Fq -- "$token" "$RUNNER" || {
    echo "[FAIL] local CI runner omitted host snapshot boundary: $token" >&2
    exit 1
  }
done
rg -Fq -- 'ADK_FILE_MODE_INVENTORY=/inventory/file-modes.z' "$RUNNER"
rg -Fq -- 'ADK_TIMING_IMAGE_DIGEST=$image_id' "$RUNNER"
rg -Fq -- '"$image_id" >"$gate_log"' "$RUNNER"
for label in contract base-image definition-sha256 python; do
  rg -F "io.agent-dev-kit.local-ci.${label}\" }}" "$RUNNER" | rg -Fq '"$image_id"'
done

for forbidden in 'docker.sock' '.ssh' 'git push' 'release publish' 'software-m5 certify'; do
  if rg -Fq -- "$forbidden" "$RUNNER" "$ENTRYPOINT"; then
    echo "[FAIL] local CI runner contains forbidden authority path: $forbidden" >&2
    exit 1
  fi
done

for excluded in '.git' '.ruff_cache' 'build' 'dist' '*.egg-info' '__pycache__'; do
  rg -Fq -- "$excluded" "$ENTRYPOINT" || {
    echo "[FAIL] local CI work copy omitted residue exclusion: $excluded" >&2
    exit 1
  }
done
rg -Fq -- '--no-same-owner' "$ENTRYPOINT"
rg -Fq -- 'chmod -R u=rwX,go=rX /work/source' "$ENTRYPOINT"
rg -Fq -- 'export TMPDIR=/work/tmp' "$ENTRYPOINT"
rg -Fq -- 'ADK_LOCAL_CI_PHASE' "$ENTRYPOINT"
rg -Fq -- 'io.agent-dev-kit.local-ci.contract="v2"' "$DOCKERFILE"
rg -Fq -- 'useradd --uid 65532 --gid 65532' "$DOCKERFILE"

for token in \
  'setuptools==${SETUPTOOLS_VERSION}' \
  'PyYAML==${PYYAML_VERSION}' \
  'jsonschema==${JSONSCHEMA_VERSION}' \
  'ruff==${RUFF_VERSION}' \
  'pip-audit==${PIP_AUDIT_VERSION}' \
  'mypy==${MYPY_VERSION}' \
  'types-jsonschema==${TYPES_JSONSCHEMA_VERSION}' \
  'types-PyYAML==${TYPES_PYYAML_VERSION}'; do
  rg -Fq -- "$token" "$DOCKERFILE" || {
    echo "[FAIL] local CI image omitted pinned dependency: $token" >&2
    exit 1
  }
done

# Refuse drift between the canonical dependency pins and local Docker tools.
python3 - "$ROOT_DIR/pyproject.toml" "$DOCKERFILE" "$RUNNER" <<'PY'
import pathlib
import re
import sys
import tomllib

project = tomllib.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))["project"]
docker = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8")
runner = pathlib.Path(sys.argv[3]).read_text(encoding="utf-8")
default_base = re.search(r"(?m)^ARG BASE_IMAGE=(\S+)$", docker)
assert default_base is not None and default_base.group(1).startswith("python:3.12-slim@sha256:"), (
    "local Docker default retained an unsupported Python runtime"
)
assert default_base.group(1) in runner, "local Docker default differs from canonical 3.12 image pin"
build_pins = dict(re.findall(r"(?m)^ARG ([A-Z][A-Z_]+)_VERSION=([^\s#]+)$", docker))
bindings = {
    "PyYAML": "PYYAML",
    "jsonschema": "JSONSCHEMA",
    "ruff": "RUFF",
    "pip-audit": "PIP_AUDIT",
    "mypy": "MYPY",
    "types-jsonschema": "TYPES_JSONSCHEMA",
    "types-PyYAML": "TYPES_PYYAML",
}
dependencies = project["dependencies"] + project["optional-dependencies"]["quality"]
assert len(dependencies) == len(bindings), dependencies
for dependency in dependencies:
    name, version = dependency.split("==", 1)
    assert build_pins[bindings[name]] == version, (
        name, "local Docker pin differs from pyproject", version, build_pins[bindings[name]]
    )
PY

for kernel_path in \
  'src/agent_dev_kit/contracts' \
  'src/agent_dev_kit/evidence' \
  'src/agent_dev_kit/target_adapters' \
  'src/agent_dev_kit/distribution' \
  'src/agent_dev_kit/execution_policy'; do
  rg -Fq -- "$kernel_path" "$HOSTED_CI" || {
    echo "[FAIL] hosted focused kernel omitted: $kernel_path" >&2
    exit 1
  }
  rg -Fq -- "$kernel_path" "$ENTRYPOINT" || {
    echo "[FAIL] local focused kernel omitted: $kernel_path" >&2
    exit 1
  }
done
for quality_token in \
  'python -m compileall -q' \
  'CORE_KERNEL_PATHS=(' \
  'EXECUTION_POLICY_PATH=src/agent_dev_kit/execution_policy' \
  '--select E4,E7,E9,F,B,UP,SIM,I' \
  'ruff check "$EXECUTION_POLICY_PATH" --select E4,E7,E9,F,B,UP,SIM,I' \
  'mypy'; do
  rg -Fq -- "$quality_token" "$HOSTED_CI" || {
    echo "[FAIL] hosted focused quality gate omitted: $quality_token" >&2
    exit 1
  }
  rg -Fq -- "$quality_token" "$ENTRYPOINT" || {
    echo "[FAIL] local focused quality gate omitted: $quality_token" >&2
    exit 1
  }
done

if rg -Fq -- '--select E4,E7,E9,F,B,SIM' "$HOSTED_CI" "$ENTRYPOINT"; then
  echo "[FAIL] staged execution-policy Ruff selector remains" >&2
  exit 1
fi

python3 - "$WAIVER" <<'PY'
import datetime as dt
import json
import sys

waiver = json.load(open(sys.argv[1], encoding="utf-8"))
assert waiver["schema_version"] == "adk-ci-continuation-waiver/v1", waiver
assert waiver["effect"] == "local-development-continuation-only", waiver
assert waiver["authorized_by"] == "user", waiver
issued = dt.date.fromisoformat(waiver["authorized_at"])
expires = dt.date.fromisoformat(waiver["expires_at"])
assert dt.timedelta(0) < expires - issued <= dt.timedelta(days=7), waiver
assert set(waiver["scope"]["allow"]) == {"local-development", "local-test", "local-review"}, waiver
denied = set(waiver["scope"]["deny"])
for required in {
    "remote-ci-pass-claim",
    "release",
    "publish",
    "tag",
    "software-m5-certification",
    "field-evidence",
    "source-to-live",
}:
    assert required in denied, (required, waiver)
assert waiver["transport"]["source_mount"] == "host-snapshot-read-only", waiver
assert waiver["transport"]["credentials"] == "not-mounted", waiver
assert waiver["alternative_evidence"]["status"] in {"pending", "pass", "fail"}, waiver
PY

receipt="$TMP_DIR/full-receipt.json"
PYTHONPATH="$ROOT_DIR/src" python3 -m agent_dev_kit.local_ci_receipt --root "$ROOT_DIR" write \
  --receipt "$receipt" --mode full \
  --source-snapshot-sha256 "$(printf 'a%.0s' {1..64})" \
  --file-mode-inventory-sha256 "$(printf 'b%.0s' {1..64})" \
  --definition-sha256 "$(printf 'c%.0s' {1..64})" \
  --record "3.12|3.12.15|sha256:image|$(printf 'd%.0s' {1..64})|$(printf 'e%.0s' {1..64})|$(printf 'f%.0s' {1..64})|68|68|30|30" \
  --summary-json >/dev/null
PYTHONPATH="$ROOT_DIR/src" python3 -m agent_dev_kit.local_ci_receipt --root "$ROOT_DIR" check \
  --receipt "$receipt" --mode full \
  --source-snapshot-sha256 "$(printf 'a%.0s' {1..64})" \
  --file-mode-inventory-sha256 "$(printf 'b%.0s' {1..64})" \
  --definition-sha256 "$(printf 'c%.0s' {1..64})" \
  --python-image "3.12=sha256:image" --summary-json >/dev/null
if PYTHONPATH="$ROOT_DIR/src" python3 -m agent_dev_kit.local_ci_receipt --root "$ROOT_DIR" check \
  --receipt "$receipt" --mode full \
  --source-snapshot-sha256 "$(printf '9%.0s' {1..64})" \
  --file-mode-inventory-sha256 "$(printf 'b%.0s' {1..64})" \
  --definition-sha256 "$(printf 'c%.0s' {1..64})" \
  --python-image "3.12=sha256:image" --summary-json >/dev/null 2>&1; then
  echo "[FAIL] local CI receipt accepted a drifted source snapshot" >&2
  exit 1
fi

echo "Local CI parity contract tests passed"
