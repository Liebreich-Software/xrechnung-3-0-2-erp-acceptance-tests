# Testfall 03 — `BR-DE-15` (Käuferreferenz / Leitweg-ID `BT-10` fehlt — UBL)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term:** `BT-10` (`BuyerReference`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-DE-15` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Bei B2B-Kunden ohne Leitweg-ID bleibt das Referenzfeld leer; der Exporter lässt `<cbc:BuyerReference>` weg, obwohl XRechnung `BT-10` verpflichtend vorschreibt (im B2B z. B. Bestellnummer, Kostenstelle oder `N/A` nach Vereinbarung, im B2G zwingend die Leitweg-ID).
- **Minimaler Fix:** `<cbc:BuyerReference>` befüllen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-15-leitweg-id/
