# Testfall 02 — `BR-DE-2` (Verkäufer-Kontaktgruppe `BG-6` fehlt)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term / Group:** `BG-6` (`SELLER CONTACT`: `BT-41`, `BT-42`, `BT-43`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-DE-2` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Mandantenstammdaten enthalten zwar Firmenname und Adresse, aber keinen Ansprechpartner inkl. Telefon und E-Mail; der Exporter gibt `<cac:Contact>` nicht aus.
- **Minimaler Fix:** `<cac:Contact>` mit Name (`BT-41`), Telefon (`BT-42`) und E-Mail (`BT-43`) in `<cac:AccountingSupplierParty>/<cac:Party>` ausgeben. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-2-verkaeufer-kontakt/
