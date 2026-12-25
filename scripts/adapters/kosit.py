"""KoSIT Validator 1.6.3 adapter (supports both HTTP daemon and standalone CLI JAR)."""

from __future__ import annotations

import subprocess
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass
class KositResult:
    engine: str
    http_status: Optional[int]
    exit_code: int
    accepted: bool
    recommendation: str
    scenario_matched: bool
    scenario_name: str
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    raw_report: str = ""


def parse_kosit_report_xml(report_bytes: bytes, http_status: Optional[int] = None, exit_code: int = 0) -> KositResult:
    """Parse KoSIT Validator rep:report XML into a normalized KositResult."""
    text = report_bytes.decode("utf-8", errors="replace")
    try:
        root = ET.fromstring(report_bytes)
    except ET.ParseError:
        return KositResult(
            engine="kosit",
            http_status=http_status,
            exit_code=exit_code,
            accepted=False,
            recommendation="parse_error",
            scenario_matched=False,
            scenario_name="",
            errors=["KOSIT-REPORT-PARSE-ERROR"],
            warnings=[],
            raw_report=text[:2000],
        )

    scenario_name = ""
    scenario_matched = False
    recommendation = "unknown"
    errors: List[str] = []
    warnings: List[str] = []

    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag == "scenarioMatched":
            scenario_matched = True
            for child in el.iter():
                ctag = child.tag.split("}")[-1]
                if ctag == "name" and child.text and not scenario_name:
                    scenario_name = child.text.strip()
        elif tag == "noScenarioMatched":
            scenario_matched = False
        elif tag in ("accept", "acceptRecommendation"):
            recommendation = "accept"
        elif tag in ("reject", "rejectRecommendation"):
            recommendation = "reject"
        elif tag == "message":
            code = (el.attrib.get("code") or "").strip()
            level = (el.attrib.get("level") or "").strip().lower()
            if not code:
                continue
            if level in ("error", "fatal"):
                errors.append(code)
            elif level == "warning":
                warnings.append(code)
        elif tag == "failed-assert":
            rid = (el.attrib.get("id") or "").strip()
            flag = (el.attrib.get("flag") or "error").strip().lower()
            if not rid:
                continue
            if flag in ("error", "fatal"):
                errors.append(rid)
            elif flag == "warning":
                warnings.append(rid)
        elif tag == "xmlSyntaxError":
            errors.append("XML-SYNTAX-ERROR")

    accepted = recommendation == "accept" and len(errors) == 0 and scenario_matched
    return KositResult(
        engine="kosit",
        http_status=http_status,
        exit_code=exit_code,
        accepted=accepted,
        recommendation=recommendation,
        scenario_matched=scenario_matched,
        scenario_name=scenario_name,
        errors=errors,
        warnings=warnings,
        raw_report=text,
    )


def validate_via_daemon(xml_path: Path, daemon_url: str, timeout: int = 20) -> KositResult:
    """Validate an XML file against a running KoSIT Validator HTTP daemon."""
    payload = xml_path.read_bytes()
    url = daemon_url.rstrip("/") + "/"
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/xml"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            body = resp.read()
        return parse_kosit_report_xml(body, http_status=status, exit_code=0)
    except urllib.error.HTTPError as exc:
        body = exc.read()
        return parse_kosit_report_xml(body, http_status=exc.code, exit_code=1)


def validate_via_jar(xml_path: Path, jar_path: Path, scenarios_xml: Path, repo_dir: Optional[Path] = None, timeout: int = 60) -> KositResult:
    """Validate an XML file by invoking the standalone KoSIT Validator JAR."""
    with tempfile.TemporaryDirectory(prefix="kosit_out_") as tmpdir:
        out_dir = Path(tmpdir)
        cmd = [
            "java",
            "-jar",
            str(jar_path),
            "-s",
            str(scenarios_xml),
            "-o",
            str(out_dir),
        ]
        if repo_dir is not None:
            cmd.extend(["-r", str(repo_dir)])
        cmd.append(str(xml_path))
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        reports = sorted(out_dir.glob("*-report.xml"))
        if reports:
            return parse_kosit_report_xml(reports[0].read_bytes(), http_status=None, exit_code=proc.returncode)
        return KositResult(
            engine="kosit-jar",
            http_status=None,
            exit_code=proc.returncode,
            accepted=False,
            recommendation="no_report",
            scenario_matched=False,
            scenario_name="",
            errors=["KOSIT-NO-REPORT"],
            warnings=[],
            raw_report=(proc.stdout + "\n" + proc.stderr)[:2000],
        )
