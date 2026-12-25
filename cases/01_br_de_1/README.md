# Testfall 01 — `BR-DE-1` (Zahlungsanweisungen `BG-16` fehlen)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term / Group:** `BG-16` (`PAYMENT INSTRUCTIONS`), `BT-81` (`PaymentMeansCode`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-DE-1` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Im Debitorenstamm oder Export-Template wurde keine Zahlungsart (`58` SEPA-Überweisung, `30` Überweisung, `59` SEPA-Lastschrift) gepflegt; der Exporter lässt `<cac:PaymentMeans>` komplett weg.
- **Minimaler Fix:** `<cac:PaymentMeans>` mit gültigem UNTDID-4461-Code (z. B. `58`) und Empfänger-IBAN (`BT-84`) ergänzen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-1-zahlungsbedingungen/
