# Testfall 12 — `BR-CO-17` / `BR-S-09` (Steuerbetrag `BT-117` ≠ `BT-116 × Steuersatz`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Terms:** `BG-23` / `BT-117` (`TaxSubtotal/TaxAmount`), `BT-116` (`TaxableAmount`), `BT-119` (`Percent`)
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` (`BT-117 = 39.00` bei `200.00 × 19 % = 38.00`, inkl. angepasstem `BT-110`/`BT-112`/`BT-115`): `HTTP 406 REJECTED` mit exakt **`BR-CO-17` + `BR-S-09`** (`0` weitere Fehler).
  - *Praxis-Hinweis (gemessen gegen KoSIT `v1.6.3`):* Abweichungen unter `1,00 €` (`38.01`..`38.50`) passieren `HTTP 200`; ab **`1,00 €`** (`39.00`) schlagen `BR-CO-17` und `BR-S-09` gemeinsam an.
  - `valid.xml` (`BT-117 = 38.00`): `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Summe zeilenweise gerundeter Einzelsteuern oder falscher Misch-Steuersatz wird unkorrigiert als `BT-117` exportiert.
- **Minimaler Fix:** `BT-117` auf Basis des Kategorie-Nettobetrags `round(BT-116 × BT-119 / 100, 2)` berechnen und `BT-110`/`BT-112`/`BT-115` konsistent nachziehen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/
