# Testfall 07 — `BR-CO-15` (Bruttogesamtbetrag `BT-112` ≠ `BT-109 + BT-110`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Terms:** `BT-112` (`TaxInclusiveAmount`), `BT-109` (`TaxExclusiveAmount`), `BT-110` (`TaxAmount`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-CO-15` (`238.01 ≠ 200.00 + 38.00`, `0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Bruttobetrag stammt aus einem Shop-Checkout oder einer Rückwärtsrechnung, weicht aber um `0,01 €` von `BT-109 + BT-110` ab. EN 16931 erlaubt `0,00 €` Toleranz.
- **Minimaler Fix:** `BT-112` exakt aus `BT-109 + BT-110` ableiten (und ggf. Rundungsdifferenzen explizit über `BT-114` `PayableRoundingAmount` abbilden). Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-co-15/
