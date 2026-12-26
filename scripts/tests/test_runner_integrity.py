#!/usr/bin/env python3
"""Cheater-RED integrity tests proving the runner catches broken/faked validators and corrupted fixtures."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from adapters.kosit import KositResult
from adapters.verapdf import PdfA3Result
from runner import evaluate_pdfa3_case, evaluate_xml_case, run_suite


class RunnerCheaterRedTests(unittest.TestCase):
    """Verify every failure mode turns RED instead of silently passing."""

    def setUp(self) -> None:
        self.repo_root = SCRIPTS_DIR.parent
        self.sample_error_case = {
            "id": "01_br_de_1",
            "rule": "BR-DE-1",
            "format": "UBL 2.1",
            "invalidFile": "cases/01_br_de_1/invalid.xml",
            "validFile": "cases/01_br_de_1/valid.xml",
            "expected": {"invalidMode": "error", "invalidErrors": ["BR-DE-1"], "invalidWarnings": []},
        }

    def test_all_accept_cheater_fails_red(self) -> None:
        """A rubber-stamp validator that accepts everything MUST fail 13/13 cases."""
        always_accept_xml = lambda _p: KositResult("mock", 200, 0, True, "accept", True, "mock", [], [])
        always_accept_pdf = lambda _p, _e=None: PdfA3Result("mock-pdf", True, [], [], "factur-x.xml", "abc", "/Alternative", True, True, True)
        summary = run_suite(self.repo_root, always_accept_xml, always_accept_pdf, engine_mode="kosit")
        self.assertEqual(summary["status"], "FAIL")
        self.assertEqual(summary["failed"], 13)

    def test_all_reject_cheater_fails_red(self) -> None:
        """A rubber-stamp validator that rejects everything MUST fail 13/13 cases."""
        always_reject_xml = lambda _p: KositResult("mock", 406, 1, False, "reject", True, "mock", ["BR-DE-1"], [])
        always_reject_pdf = lambda _p, _e=None: PdfA3Result("mock-pdf", False, ["KIT-PDFA3-AFREL"], [], "factur-x.xml", "abc", "", True, True, True)
        summary = run_suite(self.repo_root, always_reject_xml, always_reject_pdf, engine_mode="kosit")
        self.assertEqual(summary["status"], "FAIL")
        self.assertEqual(summary["failed"], 13)

    def test_wrong_error_code_fails_red(self) -> None:
        """Rejecting with the wrong rule ID MUST fail RED."""
        inv = KositResult("mock", 406, 1, False, "reject", True, "mock", ["BR-DE-15"], [])
        val = KositResult("mock", 200, 0, True, "accept", True, "mock", [], [])
        res = evaluate_xml_case(self.sample_error_case, inv, val)
        self.assertEqual(res["status"], "FAIL")

    def test_extra_unexpected_error_fails_red(self) -> None:
        """Non-isolated defects triggering extra rules MUST fail RED."""
        inv = KositResult("mock", 406, 1, False, "reject", True, "mock", ["BR-DE-1", "BR-DE-2"], [])
        val = KositResult("mock", 200, 0, True, "accept", True, "mock", [], [])
        res = evaluate_xml_case(self.sample_error_case, inv, val)
        self.assertEqual(res["status"], "FAIL")

    def test_warning_on_valid_fixture_fails_red(self) -> None:
        """Valid fixtures MUST produce 0 errors AND 0 warnings."""
        inv = KositResult("mock", 406, 1, False, "reject", True, "mock", ["BR-DE-1"], [])
        val = KositResult("mock", 200, 0, True, "accept", True, "mock", [], ["BR-DE-17"])
        res = evaluate_xml_case(self.sample_error_case, inv, val)
        self.assertEqual(res["status"], "FAIL")

    def test_warning_instead_of_error_fails_red(self) -> None:
        """A warning-only result MUST NOT satisfy a hard error expectation."""
        inv = KositResult("mock", 200, 0, True, "accept", True, "mock", [], ["BR-DE-1"])
        val = KositResult("mock", 200, 0, True, "accept", True, "mock", [], [])
        res = evaluate_xml_case(self.sample_error_case, inv, val)
        self.assertEqual(res["status"], "FAIL")

    def test_pdfa3_embedded_xml_hash_mismatch_fails_red(self) -> None:
        """Case 10 MUST fail RED if embedded XML differs between invalid.pdf and valid.pdf."""
        case10 = {
            "id": "10_zugferd_pdfa3",
            "rule": "KIT-PDFA3-AFREL",
            "format": "ZUGFeRD 2.3",
            "invalidFile": "cases/10_zugferd_pdfa3/invalid.pdf",
            "validFile": "cases/10_zugferd_pdfa3/valid.pdf",
            "embeddedXmlFile": "cases/10_zugferd_pdfa3/embedded.xml",
            "expected": {"invalidMode": "pdfa3_error", "invalidErrors": ["KIT-PDFA3-AFREL"]},
        }
        inv_pdf = PdfA3Result("mock", False, ["KIT-PDFA3-AFREL"], [], "factur-x.xml", "hash_a", "", True, True, True)
        val_pdf = PdfA3Result("mock", True, [], [], "factur-x.xml", "hash_b", "/Alternative", True, True, True)
        emb_xml = KositResult("mock", 200, 0, True, "accept", True, "EN16931 (CII)", [], [])
        res = evaluate_pdfa3_case(case10, inv_pdf, val_pdf, emb_xml)
        self.assertEqual(res["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
