"""Check offline antivirus evidence matching with synthetic reports."""
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


SOURCE = Path(__file__).resolve().parents[2] / "distribution" / "check-scan-evidence.py"
spec = importlib.util.spec_from_file_location("check_scan_evidence", SOURCE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class ScanEvidenceTests(unittest.TestCase):
    commit = "1" * 40
    hashes = {"setup": "a" * 64, "portable": "b" * 64}

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.fresh = {"definitions_fresh": True, "definition_age_seconds": 300}
        self.expected_candidate = {"commit": self.commit, "release_approved": False}
        self.rows = [
            {"target": target, "outcome": gate.OK, "exit_code": 0}
            for target in (gate.SETUP, gate.PORTABLE, "Aeris")
        ]
        self.defender = {
            **self.fresh,
            "status": "COMPLETED_NO_MATCHED_DETECTIONS",
            "antivirus_enabled": True,
            "matched_detection_count": 0,
            "runs": self.rows,
            "candidate_package_hashes": self.hashes.copy(),
            "post_scan_integrity": "PASS",
        }
        self.write_report("artifact-inventory.json", [
            {"name": gate.SETUP, "sha256": self.hashes["setup"]},
            {"name": gate.PORTABLE, "sha256": self.hashes["portable"]},
        ])
        self.write_report("clamav-assurance.json", {
            **self.expected_candidate,
            **self.fresh,
            "status": gate.OK,
            "scanner_archive_verified": True,
            "post_scan_integrity": "PASS",
            "targets": self.rows,
            "candidate_package_hashes": self.hashes,
        })

    def write_report(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")

    def errors(self, *, draft=False):
        self.write_report("assurance.json", {
            **self.expected_candidate,
            "status": "EVIDENCE_COLLECTED",
            "defender": self.defender,
        })
        return gate.verify(self.root, self.commit, diagnostic_draft=draft)

    def test_exact_packages_and_post_scan_integrity_accepted(self):
        self.assertEqual(self.errors(), [])

    def test_defender_report_from_different_build_rejected_even_at_same_commit(self):
        self.defender["candidate_package_hashes"]["setup"] = "c" * 64
        self.assertTrue(self.errors())
        self.assertTrue(self.errors(draft=True))

    def test_historical_defender_report_without_hashes_is_inconclusive(self):
        self.defender.pop("candidate_package_hashes")
        self.assertTrue(self.errors())
        self.assertTrue(self.errors(draft=True))

    def test_missing_defender_post_scan_integrity_is_inconclusive(self):
        self.defender.pop("post_scan_integrity")
        self.assertTrue(self.errors())

    def test_historical_diagnostic_path_preserves_draft_only_scope(self):
        self.defender.update(status="INCONCLUSIVE")
        self.defender.pop("candidate_package_hashes")
        self.defender.pop("post_scan_integrity")
        self.rows[0]["outcome"] = "SKIPPED"
        self.write_report("defender-diagnostic/scan-status.json", {
            **self.expected_candidate,
            **self.fresh,
            "ordinary_scan_status": "INCONCLUSIVE",
            "status": "DIAGNOSTIC_SCAN_COMPLETED_REVIEW_REQUIRED",
            "scanner_signature_verified": True,
            "antivirus_enabled": True,
            "positive_control": "PASS",
            "control_exit": 2,
            "setup_exit": 0,
            "portable_exit": 0,
            "extracted_exit": 0,
            "bundle_manifest_count": 10,
            "post_scan_integrity": "PASS",
            "package_hashes": self.hashes,
        })
        self.assertTrue(self.errors())
        self.assertEqual(self.errors(draft=True), [])
