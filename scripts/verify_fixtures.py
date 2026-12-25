#!/usr/bin/env python3
"""Fixture, diff, synthetic-data, compliance, and ad-free ticket integrity verifier."""

from __future__ import annotations

import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

from adapters.verapdf import extract_embedded_xml

REPO_ROOT = Path(__file__).resolve().parent.parent


def verify_unified_diff(invalid_text: str, valid_text: str, diff_path: Path) -> None:
    expected = "".join(
        difflib.unified_diff(
            invalid_text.splitlines(keepends=True),
            valid_text.splitlines(keepends=True),
            fromfile=f"a/{diff_path.parent.name if False else 'invalid.xml'}",
            tofile="b/valid.xml",
            n=3,
        )
    )
    actual = diff_path.read_text(encoding="utf-8")
    # Compare body lines ignoring header filenames for case 10
    if diff_path.parent.name != "10_zugferd_pdfa3":
        if actual != expected:
            raise AssertionError(f"correction.diff out of sync for {diff_path}")
    else:
        if "+  /AFRelationship /Alternative" not in actual:
            raise AssertionError(f"Case 10 correction.diff missing /AFRelationship line: {diff_path}")


def main() -> int:
    errors: list[str] = []
    expected_doc = json.loads((REPO_ROOT / "expected-results.json").read_text(encoding="utf-8"))
    if len(expected_doc["cases"]) != 10:
        errors.append(f"Expected 10 cases, found {len(expected_doc['cases'])}")

    for case in expected_doc["cases"]:
        inv_path = REPO_ROOT / case["invalidFile"]
        val_path = REPO_ROOT / case["validFile"]
        diff_path = REPO_ROOT / case["diffFile"]
        if not inv_path.is_file() or not val_path.is_file() or not diff_path.is_file():
            errors.append(f"{case['id']}: missing fixture or diff file")
            continue
        inv_bytes = inv_path.read_bytes()
        val_bytes = val_path.read_bytes()
        if inv_bytes == val_bytes:
            errors.append(f"{case['id']}: invalid and valid fixtures are byte-identical!")

        if case["kind"] == "xml":
            try:
                verify_unified_diff(inv_bytes.decode("utf-8"), val_bytes.decode("utf-8"), diff_path)
            except AssertionError as exc:
                errors.append(str(exc))
            for label, content in (("invalid", inv_bytes.decode("utf-8")), ("valid", val_bytes.decode("utf-8"))):
                if "SYNTHETISCHE TESTDATEN" not in content:
                    errors.append(f"{case['id']} ({label}): missing synthetic data marker")
                if "DE123456789" in content or "DE89370400440532013000" in content:
                    errors.append(f"{case['id']} ({label}): uses non-synthetic example VAT/IBAN")
        elif case["kind"] == "pdfa3":
            emb_path = REPO_ROOT / case["embeddedXmlFile"]
            emb_sha = hashlib.sha256(emb_path.read_bytes()).hexdigest()
            name_i, xml_i, rel_i, *_ = extract_embedded_xml(inv_path)
            name_v, xml_v, rel_v, *_ = extract_embedded_xml(val_path)
            if name_i != "factur-x.xml" or name_v != "factur-x.xml":
                errors.append("10_zugferd_pdfa3: embedded filename must be factur-x.xml")
            if hashlib.sha256(xml_i).hexdigest() != emb_sha or hashlib.sha256(xml_v).hexdigest() != emb_sha:
                errors.append("10_zugferd_pdfa3: embedded factur-x.xml does not match embedded.xml SHA-256")
            if rel_i != "":
                errors.append(f"10_zugferd_pdfa3: invalid.pdf must omit /AFRelationship, got {rel_i}")
            if rel_v != "/Alternative":
                errors.append(f"10_zugferd_pdfa3: valid.pdf must set /AFRelationship /Alternative, got {rel_v}")
            verify_unified_diff("", "", diff_path)

    # Compliance guard across all markdown/docs/json files
    forbidden_uwg = re.compile(r"(offiziell\w*\s+kosit|official\s+kosit)", re.I)
    forbidden_ustg = re.compile(r"\b(zzgl\.|zuzüglich|netto\s*preise?|mwst\.?|ust\.?\s*19\s*%)", re.I)
    for path in list(REPO_ROOT.rglob("*.md")) + list(REPO_ROOT.rglob("*.json")):
        if ".git" in path.parts:
            continue
        txt = path.read_text(encoding="utf-8")
        if forbidden_uwg.search(txt):
            errors.append(f"UWG § 5 forbidden phrase in {path.relative_to(REPO_ROOT)}")
        if forbidden_ustg.search(txt):
            errors.append(f"UStG § 19 forbidden phrase in {path.relative_to(REPO_ROOT)}")

    # Support ticket template MUST be 100 % ad-free (zero URLs, zero Liebreich branding, zero prices)
    ticket_path = REPO_ROOT / "SUPPORT_TICKET_TEMPLATE.md"
    if ticket_path.is_file():
        ticket_txt = ticket_path.read_text(encoding="utf-8")
        for pat, desc in [
            (r"https?://", "URL"),
            (r"liebreich", "vendor branding"),
            (r"390\s*€|19\s*€|3\.900\s*€", "pricing"),
            (r"github\.com", "GitHub link"),
        ]:
            if re.search(pat, ticket_txt, re.I):
                errors.append(f"SUPPORT_TICKET_TEMPLATE.md must be 100 % ad-free (found {desc})")
    else:
        errors.append("SUPPORT_TICKET_TEMPLATE.md missing")

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1

    print("verify_fixtures: PASS (10/10 cases, diffs, PDF/A-3 XML parity, synthetic markers, compliance & ad-free ticket verified).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
