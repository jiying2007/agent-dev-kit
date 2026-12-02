import unittest
import json
import os
import subprocess
import tempfile
from pathlib import Path
from agent_dev_kit.boundary_rehearsal import mcp_conformance_evidence, mcp_observation, rehearse
from agent_dev_kit.model import ManifestError


class BoundaryRehearsalTests(unittest.TestCase):
    def test_all_declared_fault_cases_and_authority_boundary(self):
        value = rehearse()
        self.assertEqual(value["status"], "pass")
        self.assertEqual(value["passed"], value["total"])
        self.assertGreaterEqual(value["total"], 20)
        self.assertFalse(value["external_effect_performed"])
        self.assertFalse(value["network_called"])
        self.assertFalse(value["release_authorized"])

    def test_stdio_transport_is_bounded_and_stateful_caller_is_checked(self):
        base = dict(server_audience="", token_audience="", principal_id="caller")
        self.assertEqual(mcp_observation("stdio", [], {}, **base)["decision"], "test-observation-valid")
        self.assertEqual(mcp_observation("stdio", ["https://public.test"], {}, **base)["decision"], "deny")
        self.assertEqual(mcp_observation("stdio", [], {}, **base, handle_owner="other")["decision"], "deny")
        self.assertEqual(mcp_observation("unknown", [], {}, **base)["decision"], "deny")

    def test_canonical_cli_from_non_repository_cwd(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(["bash", str(root / "scripts/devkit.sh"), "eval", "boundaries", "--summary-json"],
                                cwd="/tmp", text=True, capture_output=True, check=True, timeout=30)
        value = json.loads(result.stdout)
        self.assertEqual(value["passed"], value["total"])
        self.assertFalse(value["runtime_enabled"])

    def test_mcp_observations_require_exact_identity_and_all_scenarios(self):
        identity = {"binary_sha256": "a" * 64, "suite_revision": "b" * 40,
                    "protocol_version": "2026-07-28", "role": "client"}
        package = {"requirements": {**identity, "required_scenarios": ["initialize", "tools-list"]},
                   "observed": {**identity, "scenarios": [{"id": "initialize", "status": "pass"}]}}
        value = mcp_conformance_evidence(package)
        self.assertEqual(value["status"], "incomplete")
        self.assertEqual(value["scenarios"]["tools-list"], "not-run")
        package["observed"]["scenarios"].append({"id": "tools-list", "status": "pass"})
        value = mcp_conformance_evidence(package)
        self.assertEqual(value["status"], "pass")
        self.assertFalse(value["release_authorized"])
        self.assertFalse(value["runtime_enabled"])
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "observation.json"
            source.write_text(json.dumps(package), encoding="utf-8")
            result = subprocess.run(["bash", str(root / "scripts/devkit.sh"), "eval", "boundaries",
                                     "--mcp-evidence", str(source)], cwd=directory, text=True,
                                    capture_output=True, check=True, timeout=30)
            self.assertEqual(json.loads(result.stdout), value)

        package["observed"]["scenarios"][1]["id"] = "initialize"
        with self.assertRaisesRegex(ManifestError, "scenario result"):
            mcp_conformance_evidence(package)
        package["observed"]["binary_sha256"] = "c" * 64
        with self.assertRaisesRegex(ManifestError, "identity differs"):
            mcp_conformance_evidence(package)

    def test_mcp_cli_rejects_fifo_without_waiting_for_a_writer(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input-fifo"
            os.mkfifo(source)
            result = subprocess.run(["bash", str(root / "scripts/devkit.sh"), "eval", "boundaries",
                                     "--mcp-evidence", str(source)], cwd=directory, text=True,
                                    capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "invalid")


if __name__ == "__main__":
    unittest.main()
