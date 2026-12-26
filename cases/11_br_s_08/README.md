# Testfall 11 — `BR-S-08` (Steuerbemessungsgrundlage `BT-116` weicht von `Σ BT-131` ab)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Terms:** `BG-23` / `BT-116` (`TaxSubtotal/TaxableAmount`) vs. `Σ BT-131` (`InvoiceLine/LineExtensionAmount`) für Steuerkategorie `S`
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` (`BT-116 = 205.00` vs. `BT-131 = 200.00`): `HTTP 406 REJECTED` mit isoliertem Fehler **`BR-S-08`** (`0` weitere Fehler).
  - *Praxis-Hinweis (gemessen gegen KoSIT `v1.6.3`):* Die EN-16931-Schematron-Prüfung lässt `< 1,00 €` Differenz durch (`199.90` → `HTTP 200`, `200.01` → `HTTP 200`), bricht jedoch exakt ab **`1,00 €`** Abweichung hart ab (`199.00` und `201.00` → `HTTP 406 BR-S-08`).
  - `valid.xml` (`BT-116 = 200.00`): `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Dokument-Rabatte/Zuschläge (`BG-20`/`BG-21`, `BT-92`/`BT-99`) oder steuerfreie Versandzeilen werden nicht konsistent in `BG-23` (`TaxSubtotal/TaxableAmount`) berücksichtigt.
- **Minimaler Fix:** `BT-116` je `(BT-118, BT-119)` exakt als `Σ BT-131 + Σ BT-99 − Σ BT-92` aggregieren. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/
