"""PDF/A-3 & ZUGFeRD 2.3 / Factur-X container verifier (veraPDF CLI + built-in pypdf verifier)."""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from pypdf import PdfReader


@dataclass
class PdfA3Result:
    engine: str
    accepted: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    embedded_xml_name: str = ""
    embedded_xml_sha256: str = ""
    af_relationship: str = ""
    has_pdfa3_xmp: bool = False
    has_facturx_xmp: bool = False
    has_af_catalog: bool = False


def extract_embedded_xml(pdf_path: Path) -> tuple[str, bytes, str, bool, bool, bool]:
    """Inspect a PDF/A-3 file via pypdf and extract factur-x.xml + structural metadata."""
    reader = PdfReader(str(pdf_path))
    root = reader.trailer["/Root"].get_object()
    raw_latin1 = pdf_path.read_bytes().decode("latin1", errors="ignore")

    has_pdfa3_xmp = bool(re.search(r"pdfaid:part\s*(?:=\s*['\"]3['\"]|>\s*3\s*<)", raw_latin1, re.I))
    has_facturx_xmp = bool(re.search(r"factur-x\.xml", raw_latin1, re.I)) and bool(
        re.search(r"ConformanceLevel|EN\s*16931", raw_latin1, re.I)
    )
    has_af_catalog = "/AF" in root

    xml_name = ""
    xml_bytes = b""
    af_rel = ""

    names = root.get("/Names")
    if names is not None:
        names_obj = names.get_object()
        ef_tree = names_obj.get("/EmbeddedFiles")
        if ef_tree is not None:
            ef_obj = ef_tree.get_object()
            arr = ef_obj.get("/Names") or []
            for idx in range(0, len(arr), 2):
                fname = str(arr[idx])
                fspec = arr[idx + 1].get_object()
                if fname.lower() in ("factur-x.xml", "zugferd-invoice.xml", "xrechnung.xml"):
                    xml_name = fname
                    rel_val = fspec.get("/AFRelationship")
                    af_rel = str(rel_val) if rel_val is not None else ""
                    ef_dict = fspec.get("/EF")
                    if ef_dict is not None:
                        ef_d = ef_dict.get_object()
                        stream_ref = ef_d.get("/UF") or ef_d.get("/F")
                        if stream_ref is not None:
                            xml_bytes = stream_ref.get_object().get_data()
                    break

    return xml_name, xml_bytes, af_rel, has_pdfa3_xmp, has_facturx_xmp, has_af_catalog


def validate_builtin_pdfa3(pdf_path: Path, expected_embedded_xml: Optional[Path] = None) -> PdfA3Result:
    """Deterministic pure-Python PDF/A-3 container check for ZUGFeRD 2.3 / Factur-X 1.0."""
    errors: List[str] = []
    warnings: List[str] = []

    raw = pdf_path.read_bytes()
    if not raw.startswith(b"%PDF-"):
        return PdfA3Result(engine="builtin-pdfa3-struct", accepted=False, errors=["KIT-PDFA3-NOT-PDF"])

    xml_name, xml_bytes, af_rel, has_pdfa3_xmp, has_facturx_xmp, has_af_catalog = extract_embedded_xml(pdf_path)

    if not has_pdfa3_xmp:
        errors.append("KIT-PDFA3-XMP-MISSING")
    if not has_facturx_xmp:
        errors.append("KIT-PDFA3-FACTURX-XMP-MISSING")
    if not has_af_catalog:
        errors.append("KIT-PDFA3-AF-CATALOG-MISSING")
    if not xml_name or not xml_bytes:
        errors.append("KIT-PDFA3-XML-MISSING")
    if af_rel not in ("/Alternative", "/Data", "/Source"):
        errors.append("KIT-PDFA3-AFREL")

    sha = hashlib.sha256(xml_bytes).hexdigest() if xml_bytes else ""
    if expected_embedded_xml is not None and expected_embedded_xml.is_file():
        expected_sha = hashlib.sha256(expected_embedded_xml.read_bytes()).hexdigest()
        if sha != expected_sha:
            errors.append("KIT-PDFA3-XML-HASH-MISMATCH")

    return PdfA3Result(
        engine="builtin-pdfa3-struct",
        accepted=len(errors) == 0,
        errors=errors,
        warnings=warnings,
        embedded_xml_name=xml_name,
        embedded_xml_sha256=sha,
        af_relationship=af_rel,
        has_pdfa3_xmp=has_pdfa3_xmp,
        has_facturx_xmp=has_facturx_xmp,
        has_af_catalog=has_af_catalog,
    )


def validate_pdfa3(pdf_path: Path, engine: str = "auto", expected_embedded_xml: Optional[Path] = None) -> PdfA3Result:
    """Validate a PDF/A-3 container using veraPDF (if installed & requested) or built-in pypdf verifier."""
    builtin = validate_builtin_pdfa3(pdf_path, expected_embedded_xml=expected_embedded_xml)
    verapdf_bin = shutil.which("verapdf")
    if engine == "builtin" or (engine == "auto" and not verapdf_bin):
        return builtin
    if not verapdf_bin:
        return PdfA3Result(engine="verapdf-missing", accepted=False, errors=["VERAPDF-NOT-INSTALLED"])

    proc = subprocess.run(
        [verapdf_bin, "--flavour", "3b", "--format", "mrr", str(pdf_path)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    errors = list(builtin.errors)
    try:
        root = ET.fromstring(proc.stdout.encode("utf-8"))
        for report in root.iter():
            if report.tag.endswith("validationReport") and report.attrib.get("isCompliant") == "false":
                for rule in report.iter():
                    if rule.tag.endswith("rule") and rule.attrib.get("status") == "failed":
                        clause = rule.attrib.get("clause", "")
                        test_no = rule.attrib.get("testNumber", "")
                        code = f"ISO19005-3:{clause}-{test_no}" if clause else "VERAPDF-FAILED"
                        if code not in errors:
                            errors.append(code)
    except ET.ParseError:
        if proc.returncode != 0:
            errors.append("VERAPDF-EXIT-NONZERO")

    return PdfA3Result(
        engine="verapdf+builtin-pdfa3-struct",
        accepted=len(errors) == 0,
        errors=errors,
        warnings=builtin.warnings,
        embedded_xml_name=builtin.embedded_xml_name,
        embedded_xml_sha256=builtin.embedded_xml_sha256,
        af_relationship=builtin.af_relationship,
        has_pdfa3_xmp=builtin.has_pdfa3_xmp,
        has_facturx_xmp=builtin.has_facturx_xmp,
        has_af_catalog=builtin.has_af_catalog,
    )
