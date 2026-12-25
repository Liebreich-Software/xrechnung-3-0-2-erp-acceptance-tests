# Testfall 09 — `BT-10` in UN/CEFACT CII (`BR-DE-15` bei fehlendem `<ram:BuyerReference>`)

- **Syntax:** UN/CEFACT CII (`rsm:CrossIndustryInvoice`) · XRechnung 3.0.2
- **Business Term:** `BT-10` (`ram:ApplicableHeaderTradeAgreement/ram:BuyerReference`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-DE-15` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Der CII-Exporter (z. B. aus ZUGFeRD-Templates abgeleitet) überträgt die Bestellnummer nur in `BuyerOrderReferencedDocument` (`BT-13`), lässt aber `<ram:BuyerReference>` (`BT-10`) leer. Für reine ZUGFeRD-EN-16931-Profile oft unauffällig, im XRechnung-3.0.2-Profil jedoch sofort ein harter `BR-DE-15`-Abbruch.
- **Minimaler Fix:** `<ram:BuyerReference>` direkt unter `<ram:ApplicableHeaderTradeAgreement>` befüllen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-15-leitweg-id/
