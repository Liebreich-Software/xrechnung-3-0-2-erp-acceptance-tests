# Validierungs-Vertrag (`expected-results.json`)

Jeder Testfall in diesem Repository folgt dem strikten **RED/GREEN-Isolationsprinzip**:

1. **`invalid.*` muss scheitern** — exakt auf der dokumentierten Zielregel (ohne fremde Folgefehler).
2. **`valid.*` muss bestehen** — mit **`0` Fehlern und `0` Warnungen** (`HTTP 200 ACCEPTED`).
3. **Minimaler Diff:** `correction.diff` überführt `invalid.*` deterministisch in `valid.*` ohne kosmetische Änderungen.
4. **Cheater-RED-Schutz:** `scripts/tests/test_runner_integrity.py` beweist per Unit-Test, dass ein Fake-Validator (alles akzeptieren, alles ablehnen, falscher Code, Zusatzfehler, Warnung auf `valid.xml`) sofort `FAIL` auslöst.

## Dokumentierte Sonderfälle im KoSIT-Validator v1.6.3 (`2026-08-31`)

- **`04_br_de_17` (`InvoiceTypeCode = 82`):** In `XRechnung-UBL-validation.xsl` trägt `BR-DE-17` das Attribut `flag="warning"`. KoSIT liefert daher `HTTP 200` mit isoliertem `warnings: ["BR-DE-17"]` und `errors: []`. Strenge Portale und CI-Gates (`--fail-on-warning`) lehnen diesen Beleg ab. `valid.xml` (`380`) liefert `0` Fehler und `0` Warnungen.
- **`05_br_de_21` (`CustomizationID = ...xrechnung_3.0.2`):** KoSIT `scenarios.xml` matcht exakt `...xrechnung_3.0`. Die fehlerhafte Patch-URN führt bereits im Szenario-Router zu **`HTTP 406 REJECTED` (`noScenarioMatched`)**, noch bevor `BR-DE-21` im Schematron läuft. Direkte Schematron- und Pre-Flight-Prüfer melden `BR-DE-21`.
- **`10_zugferd_pdfa3` (`KIT-PDFA3-AFREL`):** Beide PDFs betten das **byte-identische** `factur-x.xml` ein (`SHA-256 == embedded.xml`), das im KoSIT-Validator (`EN16931 (CII)`) fehlerfrei besteht (`HTTP 200 ACCEPTED`). Isoliert fehlerhaft in `invalid.pdf` ist ausschließlich das fehlende `/AFRelationship` im `/Filespec`-Dictionary.
