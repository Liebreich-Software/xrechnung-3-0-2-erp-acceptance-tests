"""Optional lightweight pure-Python EN 16931 / XRechnung 3.0.2 pre-flight adapter (zero Java required).

Used as fallback in CI environments without KoSIT JAR/daemon; NEVER pretends to be KoSIT.
Explicitly reports engine="builtin-xml-preflight" so results stay 100 % distinguishable.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import List

from .kosit import KositResult

XRECHNUNG_30_URN = "urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0"
ALLOWED_TYPE_CODES = {"326", "380", "384", "389", "381", "875", "876", "877"}


def _local(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def _dec(text: str | None) -> Decimal | None:
    if text is None or not text.strip():
        return None
    try:
        return Decimal(text.strip())
    except InvalidOperation:
        return None


def validate_xml_preflight(xml_path: Path) -> KositResult:
    """Run deterministic structural/EN-16931 pre-flight checks without Java/KoSIT."""
    raw = xml_path.read_bytes()
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return KositResult(
            engine="builtin-xml-preflight",
            http_status=None,
            exit_code=1,
            accepted=False,
            recommendation="reject",
            scenario_matched=False,
            scenario_name="",
            errors=["XML-SYNTAX-ERROR"],
        )

    root_local = _local(root.tag)
    errors: List[str] = []
    warnings: List[str] = []
    scenario_matched = True

    if root_local == "Invoice":
        scenario_name = "EN16931 XRechnung (UBL Invoice) [preflight]"
        spec = root.findtext(".//{*}CustomizationID") or ""
        if spec.strip() != XRECHNUNG_30_URN:
            scenario_matched = False
            errors.append("BR-DE-21")
        if not (root.findtext(".//{*}BuyerReference") or "").strip():
            errors.append("BR-DE-15")
        type_code = (root.findtext(".//{*}InvoiceTypeCode") or "").strip()
        if type_code and type_code not in ALLOWED_TYPE_CODES:
            warnings.append("BR-DE-17")
        if root.find(".//{*}PaymentMeans") is None:
            errors.append("BR-DE-1")
        supplier = root.find(".//{*}AccountingSupplierParty")
        if supplier is None or supplier.find(".//{*}Contact") is None:
            errors.append("BR-DE-2")

        # Empty XML leaf elements (PEPPOL-EN16931-R008)
        for el in root.iter():
            if len(el) == 0 and (el.text is None or not el.text.strip()) and not el.attrib:
                errors.append("PEPPOL-EN16931-R008")
                break

        # Monetary totals (BR-CO-10, BR-CO-15)
        line_sum = Decimal("0.00")
        for line in root.findall("./{*}InvoiceLine"):
            v = _dec(line.findtext("./{*}LineExtensionAmount"))
            if v is not None:
                line_sum += v
        lmt = root.find("./{*}LegalMonetaryTotal")
        if lmt is not None:
            bt106 = _dec(lmt.findtext("./{*}LineExtensionAmount"))
            bt109 = _dec(lmt.findtext("./{*}TaxExclusiveAmount"))
            bt112 = _dec(lmt.findtext("./{*}TaxInclusiveAmount"))
            bt110 = _dec(root.findtext("./{*}TaxTotal/{*}TaxAmount"))
            if bt106 is not None and bt106 != line_sum:
                errors.append("BR-CO-10")
            if bt109 is not None and bt110 is not None and bt112 is not None and bt112 != (bt109 + bt110):
                errors.append("BR-CO-15")

        # VAT breakdown checks (BR-S-08, BR-CO-17, BR-S-09; EN 16931 < 1.00 EUR tolerance verified on KoSIT v1.6.3)
        for sub in root.findall("./{*}TaxTotal/{*}TaxSubtotal"):
            cat_id = (sub.findtext("./{*}TaxCategory/{*}ID") or "").strip()
            rate = _dec(sub.findtext("./{*}TaxCategory/{*}Percent"))
            taxable = _dec(sub.findtext("./{*}TaxableAmount"))
            tax_amt = _dec(sub.findtext("./{*}TaxAmount"))
            if cat_id == "S" and rate is not None and taxable is not None:
                cat_line_sum = Decimal("0.00")
                for line in root.findall("./{*}InvoiceLine"):
                    l_cat = (line.findtext("./{*}Item/{*}ClassifiedTaxCategory/{*}ID") or "").strip()
                    l_rate = _dec(line.findtext("./{*}Item/{*}ClassifiedTaxCategory/{*}Percent"))
                    l_net = _dec(line.findtext("./{*}LineExtensionAmount"))
                    if l_cat == "S" and l_rate == rate and l_net is not None:
                        cat_line_sum += l_net
                if abs(taxable - cat_line_sum) >= Decimal("1.00"):
                    errors.append("BR-S-08")
                if tax_amt is not None:
                    expected_tax = (taxable * rate / Decimal("100")).quantize(Decimal("0.01"))
                    if abs(tax_amt - expected_tax) >= Decimal("1.00"):
                        errors.append("BR-CO-17")
                        errors.append("BR-S-09")

        # BR-DE-18: #SKONTO# grammar in PaymentTerms/Note (requires dot decimal & trailing newline)
        import re as _re

        skonto_re = _re.compile(
            r"^(#SKONTO#TAGE=[0-9]+#PROZENT=[0-9]+(\.[0-9]{1,2})?#(BASISBETRAG=-?[0-9]+(\.[0-9]{1,2})?#)?\n)+$"
        )
        for note_el in root.findall("./{*}PaymentTerms/{*}Note"):
            note_txt = note_el.text or ""
            if "#SKONTO#" in note_txt and not skonto_re.match(note_txt):
                errors.append("BR-DE-18")
    elif root_local == "CrossIndustryInvoice":
        spec = (root.findtext(".//{*}GuidelineSpecifiedDocumentContextParameter/{*}ID") or "").strip()
        is_xrechnung = "xrechnung" in spec
        scenario_name = (
            "EN16931 XRechnung (CII) [preflight]" if is_xrechnung else "EN16931 (CII) [preflight]"
        )
        if is_xrechnung:
            if spec != XRECHNUNG_30_URN:
                scenario_matched = False
                errors.append("BR-DE-21")
            if not (root.findtext(".//{*}ApplicableHeaderTradeAgreement/{*}BuyerReference") or "").strip():
                errors.append("BR-DE-15")
    else:
        scenario_name = "Unknown XML"
        scenario_matched = False
        errors.append("UNKNOWN-ROOT-ELEMENT")

    accepted = scenario_matched and len(errors) == 0
    return KositResult(
        engine="builtin-xml-preflight",
        http_status=None,
        exit_code=0 if accepted else 1,
        accepted=accepted,
        recommendation="accept" if accepted else "reject",
        scenario_matched=scenario_matched,
        scenario_name=scenario_name,
        errors=errors,
        warnings=warnings,
    )
