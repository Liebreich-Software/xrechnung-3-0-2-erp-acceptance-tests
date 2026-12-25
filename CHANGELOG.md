# Changelog

## [1.0.0] — 2026-12-25

### Hinzugefügt
- 10 synthetische ERP-Akzeptanz-Testfälle für XRechnung 3.0.2 (UBL 2.1 & UN/CEFACT CII) sowie ZUGFeRD 2.3 / Factur-X 1.0 (`PDF/A-3b`):
  - `01_br_de_1` (`BG-16` PaymentMeans fehlt)
  - `02_br_de_2` (`BG-6` Verkäufer-Kontakt fehlt)
  - `03_br_de_15` (`BT-10` Käuferreferenz fehlt, UBL)
  - `04_br_de_17` (`BT-3` unzulässiger TypeCode `82`, KoSIT-Warnung + Strict-Gate-Abbruch)
  - `05_br_de_21` (`BT-24` falsche `CustomizationID ...xrechnung_3.0.2` → KoSIT `HTTP 406 noScenarioMatched` / Pre-Flight `BR-DE-21`)
  - `06_br_co_10` (`BT-106 ≠ Σ BT-131`)
  - `07_br_co_15` (`BT-112 ≠ BT-109 + BT-110`)
  - `08_peppol_en16931_r008` (leeres XML-Element `<cbc:AdditionalStreetName/>`)
  - `09_bt_10_cii` (`BT-10` `<ram:BuyerReference>` fehlt in CII)
  - `10_zugferd_pdfa3` (`KIT-PDFA3-AFREL` fehlendes `/AFRelationship` bei byte-identischem KoSIT-`ACCEPTED` `factur-x.xml`)
- Offline-Test-Runner (`run-tests.sh` + `scripts/runner.py`) mit Adaptern für KoSIT-Daemon, KoSIT-CLI-JAR, Python-Pre-Flight und PDF/A-3 (`veraPDF` + Built-in-`pypdf`).
- Cheater-RED-Integritätstests (`scripts/tests/test_runner_integrity.py`) & Fixture-Verifizierer (`scripts/verify_fixtures.py`).
- 100 % werbefreie ERP-Support-Ticket-Vorlagen auf Deutsch & Englisch (`SUPPORT_TICKET_TEMPLATE.md`).
- Gepinnte Toolchain-Prüfsummen (`toolchain.lock.json`) und `SHA256SUMS`.
