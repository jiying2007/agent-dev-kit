from __future__ import annotations

import json
import subprocess
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

from agent_dev_kit.model import Manifest
from agent_dev_kit.profile_context_footprint import compare_profiles, enforce_profile_ratchet, profile_footprint

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Manifest.load(ROOT)


class ProfileContextFootprintTest(unittest.TestCase):
    def test_all_profiles_are_deterministic_and_partition_entry_from_support(self) -> None:
        profiles = sorted(MANIFEST.data["profiles"])
        for name in profiles:
            with self.subTest(profile=name):
                first = profile_footprint(MANIFEST, name)
                second = profile_footprint(MANIFEST, name)
                self.assertEqual(first, second)
                self.assertEqual(first["status"], "pass")
                self.assertFalse(first["accounting"]["runtime_initial_context_measured"])
                self.assertFalse(first["frontmatter_surface"]["token_estimate_is_provider_measurement"])
                self.assertEqual(
                    first["potential_full_source_surface"]["bytes"],
                    first["entry_file_surface"]["bytes"] + first["deferred_support_surface"]["bytes"],
                )
                self.assertEqual(
                    first["entry_file_surface"]["bytes"],
                    first["frontmatter_surface"]["bytes"] + first["entry_body_surface"]["bytes"],
                )
                self.assertGreater(first["assets"]["total"], 0)
                self.assertGreater(first["entry_file_surface"]["bytes"], 0)

    def test_embedded_goal_loop_is_available_without_team_profile(self) -> None:
        # Execution remains on-demand: inclusion does not establish that a
        # runtime eagerly loads SKILL.md, dispatches a model or grants writes.
        embedded = MANIFEST.resolve_profiles(["embedded-fullstack"])
        large = MANIFEST.resolve_profiles(["large-refactor"])
        core = MANIFEST.resolve_profiles(["core"])
        team = MANIFEST.resolve_profiles(["team-core"])
        def names(result):
            return {asset.name for asset in result.skills}
        for profile in (embedded, large, team):
            self.assertIn("adk-planning-execution-loop", names(profile))
            self.assertIn("adk-goal-authoring", names(profile))
        self.assertNotIn("adk-planning-execution-loop", names(core))
        self.assertIn("adk-goal-authoring", names(core))
        routing = next(v for v in MANIFEST.data["skill_routing_matrix"]
                       if v["name"] == "long_execution")
        self.assertEqual(routing["profiles"], ["team-core", "embedded-fullstack"])
        self.assertFalse(profile_footprint(MANIFEST, "embedded-fullstack")["accounting"]
                         ["runtime_initial_context_measured"])

    def test_generic_refactor_and_personal_profiles_are_bounded(self) -> None:
        def skills(profile: str) -> set[str]:
            return {asset.name for asset in MANIFEST.resolve_profiles([profile]).skills}

        core = skills("core")
        generic = skills("large-refactor")
        embedded = skills("embedded-fullstack")
        personal = skills("personal-core")
        self.assertEqual(generic - core, {"adk-planning-execution-loop", "adk-code-simplification"})
        self.assertNotIn("adk-bsp-porting-playbook", generic)
        self.assertNotIn("adk-embedded-storage-layout-migration", generic)
        self.assertIn("adk-bsp-porting-playbook", embedded)
        self.assertEqual(personal - core, {"adk-release-versioning"})
        self.assertNotIn("adk-engineering-growth-review", personal)
        self.assertLess(profile_footprint(MANIFEST, "large-refactor")["assets"]["skills"],
                        profile_footprint(MANIFEST, "embedded-fullstack")["assets"]["skills"])
        self.assertFalse(profile_footprint(MANIFEST, "large-refactor")["accounting"]
                         ["runtime_initial_context_measured"])

    def test_all_profile_source_growth_ratchets_hold(self) -> None:
        for name in sorted(MANIFEST.data["profiles"]):
            with self.subTest(profile=name):
                result = enforce_profile_ratchet(MANIFEST, name)
                self.assertEqual(result["status"], "pass", result)
                self.assertFalse(result["runtime_initial_context_claim"])
                self.assertFalse(result["release_authorized"])

    def test_ratchet_fails_on_source_growth(self) -> None:
        actual = profile_footprint(MANIFEST, "core")
        grown = json.loads(json.dumps(actual))
        limit = json.loads((ROOT / "manifests/profile_context_ratchets.json").read_text())["profiles"]["core"]["entry_file_bytes"]
        delta = limit + 1 - actual["entry_file_surface"]["bytes"]
        self.assertGreater(delta, 0)
        grown["entry_file_surface"]["bytes"] += delta
        grown["potential_full_source_surface"]["bytes"] += delta
        with patch("agent_dev_kit.profile_context_footprint.profile_footprint", return_value=grown):
            result = enforce_profile_ratchet(MANIFEST, "core")
        self.assertEqual(result["status"], "fail")
        self.assertTrue(any("entry_file_bytes grew" in item for item in result["failures"]))

    def test_embedded_delta_is_explicit_not_a_quality_score(self) -> None:
        value = compare_profiles(MANIFEST, "core", "embedded-fullstack")
        self.assertEqual(value["status"], "pass")
        self.assertEqual(value["lifecycle_authority"], "none-evidence-only")
        self.assertFalse(value["release_authorized"])
        self.assertGreater(value["delta"]["assets"], 0)
        self.assertGreater(value["delta"]["entry_file_bytes"], 0)
        self.assertIn("not native runtime loading evidence", value["limitations"][0])

    def test_cli_matches_library_and_unknown_profile_fails(self) -> None:
        command = [
            sys.executable, "-m", "agent_dev_kit.cli", "asset", "profile-footprint",
            "--profile", "core", "--compare", "embedded-fullstack", "--summary-json",
        ]
        completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, timeout=30)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        cli = json.loads(completed.stdout)
        self.assertEqual(cli, compare_profiles(MANIFEST, "core", "embedded-fullstack"))

        ratchet = subprocess.run(
            [sys.executable, "-m", "agent_dev_kit.cli", "asset", "profile-footprint",
             "--profile", "core", "--ratchet", "--summary-json"],
            cwd=ROOT, text=True, capture_output=True, timeout=30,
        )
        self.assertEqual(ratchet.returncode, 0, ratchet.stderr)
        self.assertEqual(json.loads(ratchet.stdout)["status"], "pass")

        failed = subprocess.run(
            [sys.executable, "-m", "agent_dev_kit.cli", "asset", "profile-footprint",
             "--profile", "missing-profile", "--summary-json"],
            cwd=ROOT, text=True, capture_output=True, timeout=30,
        )
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(json.loads(failed.stdout)["status"], "fail")


if __name__ == "__main__":
    unittest.main()
