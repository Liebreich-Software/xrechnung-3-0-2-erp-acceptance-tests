# Testfall 06 — `BR-CO-10` (Summe der Positionsbeträge `BT-106` stimmt nicht)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Terms:** `BT-106` (`LegalMonetaryTotal/LineExtensionAmount`) vs. `Σ BT-131` (`InvoiceLine/LineExtensionAmount`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-CO-10` (`199.99 ≠ 200.00`, `0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Positionen werden mit mehr als 2 Nachkommastellen summiert, vor dem Export jedoch je Zeile auf 2 Stellen gerundet (`0,01 €` Abweichung zwischen `Σ BT-131` und `BT-106`).
- **Minimaler Fix:** `BT-106` immer bottom-up als exakte Summe der bereits auf 2 Nachkommastellen gerundeten Positionsbeträge `BT-131` berechnen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-co-10-summenfehler/
