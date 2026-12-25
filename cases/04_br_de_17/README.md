# Testfall 04 — `BR-DE-17` (Unzulässiger Rechnungstyp-Code `BT-3`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term:** `BT-3` (`InvoiceTypeCode`)
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` (`InvoiceTypeCode = 82`, zulässig in EN 16931 UNTDID 1001, aber außerhalb der XRechnung-Teilmenge `326, 380, 384, 389, 381, 875, 876, 877`): KoSIT meldet isoliert **`BR-DE-17` als `flag="warning"`** (`HTTP 200`, `errors: []`, `warnings: ["BR-DE-17"]`). Strenge Portale und CI-Gates mit `--fail-on-warning` (sowie `xrechnung-cli` / Browser-Pre-Flight) lehnen diesen Beleg mit `BR-DE-17` ab!
  - `valid.xml` (`InvoiceTypeCode = 380`): `HTTP 200 ACCEPTED` mit **`0` Fehlern und `0` Warnungen**.
- **Warum `82` statt `999`?** Ein Fantasie-Code wie `999` löst zuerst `BR-CL-01` (EN 16931 Codeliste) aus und verdeckt `BR-DE-17`. Mit `82` wird `BR-DE-17` sauber isoliert reproduziert.
- **Minimaler Fix:** `<cbc:InvoiceTypeCode>` auf einen in XRechnung 3.0.2 zulässigen Code (`380` Handelsrechnung, `381` Gutschrift, `384` Korrekturrechnung, `326` Teilrechnung, `389` Selbstabrechnung) mappen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-1-zahlungsbedingungen/
