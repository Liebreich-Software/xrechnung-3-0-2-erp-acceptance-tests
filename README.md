# XRechnung 3.0.2 & ZUGFeRD 2.3 — ERP Acceptance Tests

13 reproduzierbare Rechnungsfehler mit synthetischen Testdateien (`invalid.*` vs. `valid.*`), minimalen `correction.diff`-Dateien, 4 kopierbaren GitHub-Actions-CI-Templates (**Shopware 6, JTL-Wawi 2.2, Odoo 18, DATEV**), werbefreien ERP-Support-Ticket-Vorlagen und Offline-Regressionstest-Runner — für ERP-Integratoren, Steuerkanzlei-IT, Faktura-Teams und CI/CD-Pipelines vor dem Stichtag **01.01.2027** (`> 800.000 €` Vorjahresumsatz, § 27 Abs. 38 UStG).

> **Transparenz & Prüf-Referenz:** Alle Testfälle wurden real gegen den **Open-Source-KoSIT-Validator v1.6.3 / XRechnung 3.0.2** (Konfiguration `2026-08-31`) verifiziert — **unabhängiger privater Anbieter** (kein amtliches oder behördliches Prüfsiegel, keine Rechts- oder Steuerberatung). Alle Rechnungsdaten sind zu **100 % synthetisch** (`Musterwerk GmbH` / `Beispiel AG`, `DE000000003`, `DE36000000000000000000`, `*.invalid`).

---

## 1-Befehl-Test: Erst die Prüfkette testen, dann Ihren eigenen Export

> **Erst die Prüfkette testen (`cases/06_br_co_10` muss rot schlagen, korrigierte Datei grün), dann Ihren eigenen Export — lokal, 0 Upload.**

```bash
# 13 synthetische Paare komplett lokal prüfen (Python 3, 0 Netzwerkzugriff, 0 Upload)
git clone https://github.com/Liebreich-Software/xrechnung-3-0-2-erp-acceptance-tests.git && cd xrechnung-3-0-2-erp-acceptance-tests && ./run-tests.sh --engine preflight
```

Einzelprobe des `BR-CO-10`-Summenfehlers (`199.99` statt `200.00 €`) ohne Python mit der Zero-Dep-CLI:

```bash
npx -y github:Liebreich-Software/xrechnung-cli cases/06_br_co_10/invalid.xml   # erwartet: Exit 1 (ROT: BR-CO-10, BR-S-08)
npx -y github:Liebreich-Software/xrechnung-cli cases/06_br_co_10/valid.xml     # erwartet: Exit 0 (GRÜN: 0 Fehler)
npx -y github:Liebreich-Software/xrechnung-cli /pfad/zu/eigenem-export.xml     # eigener anonymisierter Export — lokal, 0 Upload
```

Bleiben eigene Exportvarianten nach dem Test rot? → [ERP-E-Rechnungs-Regressionstest (bis zu 5 anonymisierte Musterdateien, 390 € Endpreis gemäß § 19 UStG)](https://liebreichsoftware.com/de/erp-erechnung-regressionstest/?src=erp-test). *Keine echten Kundenrechnungen in öffentliche Issues, PRs oder CI-Logs laden.*

---

## Die 13 verifizierten Testfälle (`expected-results.json`)

| # | Fall-ID | Regel / Code | Feld (BT / BG) | Format | Empirisches Ergebnis `invalid` (KoSIT `v1.6.3` / PDF/A-3) | Ergebnis `valid` | Fehler-Doku |
|---|---|---|---|---|---|---|---|
| 01 | `01_br_de_1` | `BR-DE-1` | `BG-16 / BT-81` | UBL 2.1 | `HTTP 406 REJECTED` · isoliert `BR-DE-1` | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-DE-1 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-1-zahlungsbedingungen/) |
| 02 | `02_br_de_2` | `BR-DE-2` | `BG-6` | UBL 2.1 | `HTTP 406 REJECTED` · isoliert `BR-DE-2` | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-DE-2 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-2-verkaeufer-kontakt/) |
| 03 | `03_br_de_15` | `BR-DE-15` | `BT-10` | UBL 2.1 | `HTTP 406 REJECTED` · isoliert `BR-DE-15` | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-DE-15 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-15-leitweg-id/) |
| 04 | `04_br_de_17` | `BR-DE-17` | `BT-3` | UBL 2.1 | `HTTP 200` · isolierte Warnung **`BR-DE-17` (`flag="warning"`)** → Strict-Gate `REJECTED`¹ | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-DE-17 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-17/) |
| 05 | `05_br_de_21` | `BR-DE-21` | `BT-24` | UBL 2.1 | `HTTP 406 REJECTED` · **`noScenarioMatched`** (`...xrechnung_3.0.2`) / Pre-Flight `BR-DE-21`² | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-DE-21 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-21/) |
| 06 | `06_br_co_10` | `BR-CO-10` | `BT-106 / BT-131` | UBL 2.1 | `HTTP 406 REJECTED` · isoliert `BR-CO-10` | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-CO-10 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-co-10-summenfehler/) |
| 07 | `07_br_co_15` | `BR-CO-15` | `BT-112` | UBL 2.1 | `HTTP 406 REJECTED` · isoliert `BR-CO-15` | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-CO-15 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-co-15/) |
| 08 | `08_peppol_en16931_r008` | `PEPPOL-EN16931-R008` | Leeres XML-Tag | UBL 2.1 | `HTTP 406 REJECTED` · isoliert `PEPPOL-EN16931-R008` | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [R008 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/peppol-en16931-r008/) |
| 09 | `09_bt_10_cii` | `BR-DE-15` | `BT-10 (CII)` | UN/CEFACT CII | `HTTP 406 REJECTED` · isoliert `BR-DE-15` | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-DE-15 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-15-leitweg-id/) |
| 10 | `10_zugferd_pdfa3` | `KIT-PDFA3-AFREL` | `/AFRelationship` | ZUGFeRD 2.3 PDF/A-3b | Container `REJECTED` (`KIT-PDFA3-AFREL`), eingebettetes XML = KoSIT `200 ACCEPTED`³ | Container `ACCEPTED` + XML `200 ACCEPTED` | [PDF/A-3 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/zugferd-pdfa3-fehler/) |
| 11 | `11_br_s_08` | `BR-S-08` | `BG-23 / BT-116` | UBL 2.1 | `HTTP 406 REJECTED` · isoliert `BR-S-08` (`205.00 ≠ 200.00`)⁴ | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-S-08 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-s-08/) |
| 12 | `12_br_co_17` | `BR-CO-17` | `BG-23 / BT-117` | UBL 2.1 | `HTTP 406 REJECTED` · `BR-CO-17` + `BR-S-09` (`39.00 ≠ 38.00`)⁴ | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-CO-17 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-co-17/) |
| 13 | `13_br_de_18_skonto` | `BR-DE-18` | `BT-20 (#SKONTO#)` | UBL 2.1 | `HTTP 406 REJECTED` · isoliert `BR-DE-18` (fehlender Zeilenumbruch `\n`)⁵ | `HTTP 200 ACCEPTED` (`0` err, `0` warn) | [BR-DE-18 Guide](https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-18/) |

⁴ **Zu Testfällen 11–12 (`BR-S-08`, `BR-CO-17` / `BR-S-09`):** Empirisch gegen KoSIT `v1.6.3` / XRechnung `3.0.2` (`2026-08-31`) gemessen: Differenzen `< 1,00 €` passieren `HTTP 200` (`BT-116 = 199.90` / `200.01`, `BT-117 = 38.01..38.50`), ab exakt `1,00 €` schlägt KoSIT hart mit `HTTP 406` fehl (`199.00` / `201.00` / `205.00` → `BR-S-08`; `39.00` → `BR-CO-17` + `BR-S-09`).  
⁵ **Zu Testfall 13 (`BR-DE-18` `#SKONTO#`):** Eine `#SKONTO#`-Zeile ohne abschließenden Zeilenumbruch (`#SKONTO#TAGE=14#PROZENT=2.00#`) oder mit deutschem Dezimalkomma (`2,00`) wird isoliert mit `HTTP 406 BR-DE-18` abgewiesen; mit Dezimalpunkt und `\n` besteht sie `HTTP 200` (`0` Fehler, `0` Warnungen).

¹ **Zu Testfall 04 (`BR-DE-17`):** In der XRechnung-3.0.2-Schematron-Konfiguration (`2026-08-31`) ist `BR-DE-17` als `flag="warning"` definiert. Mit `InvoiceTypeCode = 82` (in EN 16931 zulässig, in XRechnung nicht empfohlen) meldet KoSIT v1.6.3 exakt diese eine Warnung (`0` andere Fehler); strenge Portale und CI-Gates (`--fail-on-warning`) lehnen den Beleg ab.  
² **Zu Testfall 05 (`BR-DE-21`):** In KoSIT `scenarios.xml` erfolgt die Szenario-Auswahl über exakten String-Vergleich auf `...xrechnung_3.0`. Die häufige Fehl-URN `...xrechnung_3.0.2` scheitert daher im Standard-KoSIT-Lauf bereits **vor** dem Schematron mit `HTTP 406 REJECTED` (`noScenarioMatched`), während direkte Schematron-/Pre-Flight-Prüfer `BR-DE-21` melden.  
³ **Zu Testfall 10 (`10_zugferd_pdfa3`):** Beide PDF-Dateien betten das **byte-identische** `factur-x.xml` (`SHA-256 == embedded.xml`, KoSIT `EN16931 (CII)` `HTTP 200 ACCEPTED`) ein. Nur `invalid.pdf` lässt im `/Filespec` das nach ISO 19005-3 vorgeschriebene `/AFRelationship` weg.

---

## Schnellstart (100 % offline)

```bash
git clone https://github.com/Liebreich-Software/xrechnung-3-0-2-erp-acceptance-tests.git
cd xrechnung-3-0-2-erp-acceptance-tests

# 1. Integrität der Testfälle, Diffs & synthetischen Daten prüfen
python3 scripts/verify_fixtures.py

# 2. Cheater-RED-Tests des Runners ausführen (beweist: Fake-Validatoren fallen ROT durch)
python3 -m unittest -v scripts/tests/test_runner_integrity.py

# 3a. Gegen laufenden lokalen KoSIT-Daemon (z. B. v1.6.3 auf Port 8796)
./run-tests.sh --engine kosit --kosit-url http://127.0.0.1:8796/

# 3b. Gegen lokale KoSIT Standalone-JAR (vollständig offline)
./run-tests.sh --engine kosit \
  --kosit-jar /pfad/zu/validator-1.6.3-standalone.jar \
  --kosit-scenarios /pfad/zu/config/scenarios.xml

# 3c. Ohne Java: schneller Python-Pre-Flight-Lauf + PDF/A-3-Container-Prüfung
./run-tests.sh --engine preflight
```

Details zu Offline-Installation, Pinned-Hashes und CI-Integration stehen in:
- [`docs/offline-setup.md`](docs/offline-setup.md)
- [`docs/validation-contract.md`](docs/validation-contract.md)
- [`docs/synthetic-data.md`](docs/synthetic-data.md)
- [`docs/erp-mapping.md`](docs/erp-mapping.md)
- [`SUPPORT_TICKET_TEMPLATE.md`](SUPPORT_TICKET_TEMPLATE.md) *(100 % werbefreie Copy-Paste-Vorlagen DE/EN)*
- [`ACCEPTANCE_CHECKLIST_DE.md`](ACCEPTANCE_CHECKLIST_DE.md) *(herstellerneutrale Kanzlei-/CFO-Abnahmevorlage mit `BR-CO-10` 1-Cent-Negativkontrolle, `CC0-1.0`)*

---

## GitHub Actions CI-Gate & Copy-Paste-Templates (Shopware 6, JTL-Wawi 2.2, Odoo 18, DATEV)

Direkt kopierbare Offline-Workflows (Zero-Egress, `Liebreich-Software/xrechnung-en16931-action@v1`) — **ausschließlich für anonymisierte/synthetische Testexporte**:

| ERP / System | Workflow-Template | Profil / Gate | Typische Prüfpunkte |
|---|---|---|---|
| **Shopware 6** | [`ci-templates/shopware6-xrechnung.yml`](ci-templates/shopware6-xrechnung.yml) | `xrechnung-3.0` (`fail-on-error: true`) | `BR-CO-10`, `BR-CO-15`, `BR-S-08`, `BR-DE-15` |
| **JTL-Wawi 2.2** | [`ci-templates/jtl-wawi-2-2-xrechnung.yml`](ci-templates/jtl-wawi-2-2-xrechnung.yml) | `auto` (`fail-on-error: true`) | `BR-CO-10` (Rundung), `BR-DE-15`, `BR-DE-18` (`#SKONTO#\n`) |
| **Odoo 18** | [`ci-templates/odoo18-xrechnung.yml`](ci-templates/odoo18-xrechnung.yml) | `xrechnung-3.0` (`fail-on-error: true`) | `BR-DE-2` (`BG-6`), `BR-DE-15`, `PEPPOL-EN16931-R008` |
| **DATEV-Übergabe** | [`ci-templates/datev-zugferd.yml`](ci-templates/datev-zugferd.yml) | `auto` (`fail-on-warning: true`) | `KIT-PDFA3-AFREL`, `BR-S-08`/`BR-CO-17`, `BR-DE-18` |

Minimal-Snippet:

```yaml
- name: Validate exported XRechnung / ZUGFeRD invoices
  uses: Liebreich-Software/xrechnung-en16931-action@v1
  with:
    files: "exports/**/*.xml"
```

**Weitere kostenlose Developer-Installationswege:**
- **Homebrew (macOS/Linux):** `brew install Liebreich-Software/tap/xrechnung-cli` ([`Liebreich-Software/homebrew-tap`](https://github.com/Liebreich-Software/homebrew-tap))
- **Python SDK (`PyPI`):** `pip install liebreich` (`v1.1.8`)
- **MCP Server (`npm` / Official MCP Registry):** `npx -y liebreich-mcp-compliance@1.6.2` · `com.liebreichsoftware/compliance` (`1.6.2`) / `com.liebreichsoftware/compliance` (`1.4.8`)

---

## Lizenz (Dual-License)

- **Testdateien, XMLs, PDFs, Diffs, Dokumentation & Support-Ticket-Vorlagen:** [`CC0-1.0`](LICENSES/CC0-1.0.txt) (gemeinfrei — ohne Namensnennung frei nutzbar, auch in Support-Tickets und internen ERP-Testsuiten)
- **Test-Runner & Skripte (`run-tests.sh`, `scripts/`):** [`MIT`](LICENSES/MIT.txt)

---

## Optional für ERP-Systemhäuser & Agenturen: Mandanten-Regressionstest

Wenn Sie diese 13 Referenzfälle auf **bis zu 5 eigene anonymisierte ERP-Exportdateien** (XRechnung UBL/CII oder ZUGFeRD-PDF) übertragen möchten — inklusive Fehlercluster-Analyse gegen den Open-Source-KoSIT-Validator v1.6.3 (XRechnung 3.0.2), korrigierter Referenz-XMLs (`0` Fehler, SHA-256-Hash) und einer direkt eincheckbaren Zero-Egress-CI-Check-Datei ohne System- oder Quellcode-Zugang (48h-Abnahme-Garantie, `390 € Endpreis · Kauf auf Rechnung · heute 0 € fällig` gemäß § 19 UStG):

→ [ERP-E-Rechnungs-Regressionstest ansehen](https://liebreichsoftware.com/de/erp-erechnung-regressionstest/?src=erp-test)

---

## Production CI Gate & 2027 E-Invoicing Resources

- **Zero-Storage CI-Regressions-Gate (`<= 16 KB` Metadaten, `0` XML-Uploads):** [E-Rechnung Release Gate (`99 €` / `199 €` / Monat, Endpreis gemäß § 19 UStG)](https://liebreichsoftware.com/de/e-rechnung-release-gate/)
- **Kostenloser Zero-Storage KoSIT v1.6.3 Browser Auto-Fix (Server-RAM DE · bis 6 MB ZUGFeRD-PDF / 2 MB XML · `0` Disk-Speicherung · `26` EN-16931-Auto-Fix-Regeln) & KoSIT-Prüfbericht:** [XRechnung- & ZUGFeRD-Prüfer (`19 €` Endpreis gemäß § 19 UStG)](https://liebreichsoftware.com/tools/de/xrechnung-zugferd-pruefen/)
- **Technische Einzelfehler-Diagnose (ohne Originalrechnung · 0 Upload · `19 €` Endpreis gemäß § 19 UStG):** [Fehlercode-Diagnose starten](https://liebreichsoftware.com/tools/de/xrechnung-zugferd-pruefen/#diagnose-ohne-rechnung)
- **Abgelehnte 2027-ERP-Exporte (`48h` XRechnung-/ZUGFeRD-Fix):** [Germany E-Invoicing 2027 XRechnung Fix (EN)](https://liebreichsoftware.com/en/germany-einvoicing-2027-xrechnung-fix/)
- **ERP-Systemhäuser & Integratoren:** [Liebreich ERP-Partnerprogramm](https://liebreichsoftware.com/partner/#erp-partner)

---

## Weiterführende Ressourcen (optional)

- **Kostenloser Client-Side Browser-Validator (0 Upload):** https://liebreichsoftware.com/tools/de/xrechnung-zugferd-validator/ · **23 deutsche Fehler-Hilfen (`BR-DE-*`, `BR-CO-*`, `PEPPOL-*`):** https://liebreichsoftware.com/tools/de/xrechnung-fehler/
- **Werbefreies 1-Seiten-Mandanten-Merkblatt (A4 / PDF für Steuerkanzleien, 0 Preise):** https://liebreichsoftware.com/de/mandanten-merkblatt-erechnung-2027/
- **KoSIT-Validator-Prüfbericht (XRechnung 3.0.2, 3 Prüfläufe im Server-RAM DE bis 6 MB PDF / 2 MB XML, 19 € Endpreis gemäß § 19 UStG):** https://liebreichsoftware.com/tools/de/xrechnung-zugferd-pruefen/#kosit-bridge-title · [Muster-Prüfbericht (Ed25519-signiert, A4)](https://liebreichsoftware.com/beispiele/kosit-pruefbericht-muster.html?src=erp-test)
- **Technische Einzelfehler-Diagnose (ohne Originalrechnung, 0 Upload, 19 € Endpreis gemäß § 19 UStG):** https://liebreichsoftware.com/tools/de/xrechnung-zugferd-pruefen/#diagnose-ohne-rechnung
- **E-Rechnungs-Regressionstest für ERP-Exporter (bis zu 5 anonymisierte Exportdateien + CI-Pipeline, 390 € Endpreis · Kauf auf Rechnung · heute 0 € fällig, gemäß § 19 UStG):** https://liebreichsoftware.com/de/erp-erechnung-regressionstest/?src=erp-test
- **48h-Fixpaket (bis zu 5 anonymisierte Musterdateien, CI-Check, 30 Tage Regression-Check, Stripe oder B2B-Rechnung, 390 € Endpreis gemäß § 19 UStG):** https://liebreichsoftware.com/de/e-rechnung-48h-fix/
- **Empirische KoSIT v1.6.3 Validator-Benchmark-Studie (`XPTY0004` & Blindspots):** [liebreichsoftware.com/studien/kosit-xrechnung-2027-validator-benchmark/](https://liebreichsoftware.com/studien/kosit-xrechnung-2027-validator-benchmark/)
