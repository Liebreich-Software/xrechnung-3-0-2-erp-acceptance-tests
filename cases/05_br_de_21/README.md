# Testfall 05 — `BR-DE-21` / `NO_SCENARIO_MATCHED` (Falsche `CustomizationID` `BT-24`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term:** `BT-24` (`CustomizationID` / `Specification identifier`)
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` enthält die häufig falsch implementierte URN `...xrechnung_3.0.2` statt `...xrechnung_3.0`.
  - Der KoSIT-Validator prüft `BT-24` bereits in `scenarios.xml` per exaktem String-Abgleich. Da kein Szenario passt, bricht KoSIT **vor dem Schematron-Lauf** hart mit **`HTTP 406 REJECTED` (`scenarioMatched: false` / `no scenario matched`)** ab.
  - Wird das XRechnung-Schematron direkt ohne Szenario-Router ausgeführt (oder im Pre-Flight-Validator / `xrechnung-cli`), meldet die Regel **`BR-DE-21`** den identischen Fehler auf `BT-24`.
  - `valid.xml` (`...xrechnung_3.0`): `HTTP 200 ACCEPTED` (`scenarioMatched: true`, `EN16931 XRechnung (UBL Invoice)`, `0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Entwickler hängen die Patch-Version `.2` an die XRechnung-3.0-Spezifikationskennung an (`xrechnung_3.0.2`), obwohl XRechnung 3.0.1 und 3.0.2 verbindlich `...xrechnung_3.0` verlangen.
- **Minimaler Fix:** `BT-24` exakt auf `urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0` setzen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-21/
