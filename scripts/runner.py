#!/usr/bin/env python3
"""Offline regression test runner for xrechnung-3-0-2-erp-acceptance-tests.

Evaluates every synthetic test case against expected-results.json with strict RED/GREEN contracts:
  - invalid fixture MUST trigger the exact expected error/warning/rejection signature
  - valid fixture MUST pass with 0 errors and 0 warnings
  - any unexpected extra rule violation fails the case (anti-false-positive guarantee)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from adapters.kosit import KositResult, validate_via_daemon, validate_via_jar
from adapters.verapdf import PdfA3Result, validate_pdfa3
from adapters.xrechnung_cli import validate_xml_preflight

REPO_ROOT = Path(__file__).resolve().parent.parent


def evaluate_xml_case(
    case: Dict[str, Any],
    invalid_res: KositResult,
    valid_res: KositResult,
    engine_mode: str = "kosit",
) -> Dict[str, Any]:
    """Compare measured invalid & valid results against the strict contract in expected-results.json."""
    failures: List[str] = []
    contract = case["expected"]
    expected_mode = contract["invalidMode"]  # "error" | "warning_strict_reject" | "no_scenario_or_rule"
    expected_errors = sorted(contract.get("invalidErrors", []))
    expected_warnings = sorted(contract.get("invalidWarnings", []))

    actual_inv_errors = sorted(set(invalid_res.errors))
    actual_inv_warnings = sorted(set(invalid_res.warnings))

    if expected_mode == "error":
        if invalid_res.accepted:
            failures.append("invalid.xml was unexpectedly ACCEPTED")
        if actual_inv_errors != expected_errors:
            failures.append(f"invalid.xml errors mismatch: expected {expected_errors}, got {actual_inv_errors}")
        if actual_inv_warnings:
            failures.append(f"invalid.xml unexpected warnings: {actual_inv_warnings}")
    elif expected_mode == "warning_strict_reject":
        if actual_inv_errors:
            failures.append(f"invalid.xml expected isolated warning {expected_warnings}, got hard errors {actual_inv_errors}")
        if actual_inv_warnings != expected_warnings:
            failures.append(f"invalid.xml warnings mismatch: expected {expected_warnings}, got {actual_inv_warnings}")
    elif expected_mode == "no_scenario_or_rule":
        if invalid_res.accepted:
            failures.append("invalid.xml was unexpectedly ACCEPTED")
        if engine_mode == "kosit":
            if invalid_res.scenario_matched:
                failures.append("invalid.xml unexpectedly matched a KoSIT scenario")
            if invalid_res.recommendation != "reject":
                failures.append(f"invalid.xml recommendation expected 'reject', got '{invalid_res.recommendation}'")
        else:
            if actual_inv_errors != expected_errors:
                failures.append(f"invalid.xml errors mismatch: expected {expected_errors}, got {actual_inv_errors}")
    else:
        failures.append(f"unknown expected_mode: {expected_mode}")

    # Strict GREEN check on valid.xml
    if not valid_res.accepted:
        failures.append(f"valid.xml was REJECTED (errors={valid_res.errors}, recommendation={valid_res.recommendation})")
    if valid_res.errors:
        failures.append(f"valid.xml produced errors: {valid_res.errors}")
    if valid_res.warnings:
        failures.append(f"valid.xml produced warnings: {valid_res.warnings}")

    return {
        "id": case["id"],
        "rule": case["rule"],
        "format": case["format"],
        "status": "PASS" if not failures else "FAIL",
        "engine": invalid_res.engine,
        "invalid": {
            "file": case["invalidFile"],
            "httpStatus": invalid_res.http_status,
            "recommendation": invalid_res.recommendation,
            "scenarioMatched": invalid_res.scenario_matched,
            "scenarioName": invalid_res.scenario_name,
            "errors": actual_inv_errors,
            "warnings": actual_inv_warnings,
            "strictGateVerdict": "REJECTED" if (not invalid_res.accepted or bool(actual_inv_warnings)) else "ACCEPTED",
        },
        "valid": {
            "file": case["validFile"],
            "httpStatus": valid_res.http_status,
            "recommendation": valid_res.recommendation,
            "scenarioMatched": valid_res.scenario_matched,
            "scenarioName": valid_res.scenario_name,
            "errors": sorted(set(valid_res.errors)),
            "warnings": sorted(set(valid_res.warnings)),
        },
        "failures": failures,
    }


def evaluate_pdfa3_case(
    case: Dict[str, Any],
    invalid_pdf_res: PdfA3Result,
    valid_pdf_res: PdfA3Result,
    embedded_xml_res: KositResult,
) -> Dict[str, Any]:
    """Compare measured PDF/A-3 container + embedded XML results against strict contract."""
    failures: List[str] = []
    expected_pdf_errors = sorted(case["expected"].get("invalidErrors", []))

    if invalid_pdf_res.accepted:
        failures.append("invalid.pdf was unexpectedly ACCEPTED")
    for req_err in expected_pdf_errors:
        if req_err not in invalid_pdf_res.errors:
            failures.append(f"invalid.pdf missing expected error {req_err} (got {invalid_pdf_res.errors})")

    if not valid_pdf_res.accepted or valid_pdf_res.errors:
        failures.append(f"valid.pdf failed PDF/A-3 check: {valid_pdf_res.errors}")

    if invalid_pdf_res.embedded_xml_sha256 != valid_pdf_res.embedded_xml_sha256 or not valid_pdf_res.embedded_xml_sha256:
        failures.append("embedded factur-x.xml SHA-256 differs between invalid.pdf and valid.pdf")

    if not embedded_xml_res.accepted or embedded_xml_res.errors or embedded_xml_res.warnings:
        failures.append(
            f"embedded.xml failed XML validation (errors={embedded_xml_res.errors}, warnings={embedded_xml_res.warnings})"
        )

    return {
        "id": case["id"],
        "rule": case["rule"],
        "format": case["format"],
        "status": "PASS" if not failures else "FAIL",
        "engine": f"{valid_pdf_res.engine} + {embedded_xml_res.engine}",
        "invalid": {
            "file": case["invalidFile"],
            "accepted": invalid_pdf_res.accepted,
            "errors": sorted(set(invalid_pdf_res.errors)),
            "afRelationship": invalid_pdf_res.af_relationship,
            "embeddedXmlSha256": invalid_pdf_res.embedded_xml_sha256,
        },
        "valid": {
            "file": case["validFile"],
            "accepted": valid_pdf_res.accepted,
            "errors": sorted(set(valid_pdf_res.errors)),
            "afRelationship": valid_pdf_res.af_relationship,
            "embeddedXmlSha256": valid_pdf_res.embedded_xml_sha256,
        },
        "embeddedXml": {
            "file": case["embeddedXmlFile"],
            "httpStatus": embedded_xml_res.http_status,
            "recommendation": embedded_xml_res.recommendation,
            "scenarioName": embedded_xml_res.scenario_name,
            "errors": sorted(set(embedded_xml_res.errors)),
            "warnings": sorted(set(embedded_xml_res.warnings)),
        },
        "failures": failures,
    }


def run_suite(
    repo_root: Path,
    xml_validator: Callable[[Path], KositResult],
    pdf_validator: Callable[[Path, Optional[Path]], PdfA3Result],
    engine_mode: str = "kosit",
) -> Dict[str, Any]:
    expected_doc = json.loads((repo_root / "expected-results.json").read_text(encoding="utf-8"))
    results: List[Dict[str, Any]] = []

    for case in expected_doc["cases"]:
        if case["kind"] == "xml":
            inv_path = repo_root / case["invalidFile"]
            val_path = repo_root / case["validFile"]
            inv_res = xml_validator(inv_path)
            val_res = xml_validator(val_path)
            results.append(evaluate_xml_case(case, inv_res, val_res, engine_mode=engine_mode))
        elif case["kind"] == "pdfa3":
            inv_pdf = repo_root / case["invalidFile"]
            val_pdf = repo_root / case["validFile"]
            emb_xml = repo_root / case["embeddedXmlFile"]
            inv_pdf_res = pdf_validator(inv_pdf, emb_xml)
            val_pdf_res = pdf_validator(val_pdf, emb_xml)
            emb_xml_res = xml_validator(emb_xml)
            results.append(evaluate_pdfa3_case(case, inv_pdf_res, val_pdf_res, emb_xml_res))
        else:
            raise ValueError(f"Unsupported case kind: {case['kind']}")

    passed = sum(1 for r in results if r["status"] == "PASS")
    failed = len(results) - passed
    return {
        "suite": expected_doc["suite"],
        "version": expected_doc["version"],
        "engineMode": engine_mode,
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "status": "PASS" if failed == 0 else "FAIL",
        "cases": results,
    }


def format_text_report(summary: Dict[str, Any]) -> str:
    lines = [
        f"Suite:   {summary['suite']} v{summary['version']}",
        f"Engine:  {summary['engineMode']}",
        f"Status:  {summary['status']} ({summary['passed']}/{summary['total']} PASS, {summary['failed']} FAIL)",
        "-" * 96,
        f"{'CASE':24s} | {'STATUS':6s} | {'INVALID RESULT':36s} | {'VALID RESULT'}",
        "-" * 96,
    ]
    for c in summary["cases"]:
        inv = c["invalid"]
        val = c["valid"]
        if "recommendation" in inv:
            inv_str = f"HTTP {inv['httpStatus']} {inv['recommendation']} err={inv['errors']} warn={inv['warnings']}"
            val_str = f"HTTP {val['httpStatus']} {val['recommendation']} err={val['errors']} warn={val['warnings']}"
        else:
            inv_str = f"accepted={inv['accepted']} err={inv['errors']} af={inv['afRelationship'] or 'NONE'}"
            emb = c["embeddedXml"]
            val_str = f"accepted={val['accepted']} af={val['afRelationship']} xml=HTTP {emb['httpStatus']} {emb['recommendation']}"
        lines.append(f"{c['id']:24s} | {c['status']:6s} | {inv_str:36s} | {val_str}")
        for fail in c["failures"]:
            lines.append(f"  -> FAIL: {fail}")
    lines.append("-" * 96)
    return "\n".join(lines) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run XRechnung 3.0.2 / ZUGFeRD 2.3 ERP acceptance tests.")
    parser.add_argument("--engine", choices=["kosit", "preflight"], default="kosit")
    parser.add_argument("--kosit-url", default="http://127.0.0.1:8796/", help="KoSIT Validator HTTP daemon URL")
    parser.add_argument("--kosit-jar", type=Path, default=None, help="Path to validator-1.6.3-standalone.jar")
    parser.add_argument("--kosit-scenarios", type=Path, default=None, help="Path to KoSIT scenarios.xml")
    parser.add_argument("--kosit-repo", type=Path, default=None, help="Optional KoSIT repository directory (-r)")
    parser.add_argument("--pdf-engine", choices=["auto", "builtin", "verapdf"], default="auto")
    parser.add_argument("--json-out", type=Path, default=None, help="Write machine-readable JSON summary")
    parser.add_argument("--text-out", type=Path, default=None, help="Write human-readable text summary")
    args = parser.parse_args(argv)

    if args.engine == "kosit":
        if args.kosit_jar is not None:
            if args.kosit_scenarios is None:
                parser.error("--kosit-scenarios is required when using --kosit-jar")
            xml_validator = lambda p: validate_via_jar(p, args.kosit_jar, args.kosit_scenarios, args.kosit_repo)
        else:
            xml_validator = lambda p: validate_via_daemon(p, args.kosit_url)
    else:
        xml_validator = validate_xml_preflight

    pdf_validator = lambda p, emb: validate_pdfa3(p, engine=args.pdf_engine, expected_embedded_xml=emb)

    summary = run_suite(REPO_ROOT, xml_validator, pdf_validator, engine_mode=args.engine)
    text_report = format_text_report(summary)
    print(text_report, end="")

    if args.json_out is not None:
        args.json_out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.text_out is not None:
        args.text_out.write_text(text_report, encoding="utf-8")

    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
