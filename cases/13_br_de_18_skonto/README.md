# Testfall 13 — `BR-DE-18` (Ungültige `#SKONTO#`-Syntax in `BT-20`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term:** `BT-20` (`cac:PaymentTerms/cbc:Note`)
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` (`#SKONTO#TAGE=14#PROZENT=2.00#` **ohne abschließenden Zeilenumbruch `\n`**): `HTTP 406 REJECTED` mit isoliertem Fehler **`BR-DE-18`** (`0` weitere Fehler).
  - *Zweite typische Falle (ebenfalls gemessen):* Deutsches Dezimalkomma (`#SKONTO#TAGE=14#PROZENT=2,00#\n`) → ebenfalls `HTTP 406 REJECTED` (`BR-DE-18`).
  - `valid.xml` (`#SKONTO#TAGE=14#PROZENT=2.00#\n` mit Punkt und abschließendem Zeilenumbruch): `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** XML-Formatter/Trim-Logik entfernt den abschließenden Zeilenumbruch in `PaymentTerms/Note` oder gibt den Skonto-Prozentsatz im deutschen Locale mit Komma statt Punkt aus.
- **Minimaler Fix:** `#SKONTO#`-Zeile exakt mit Dezimalpunkt und abschließendem Zeilenumbruch (`\n`) schreiben; bei mehreren `PaymentTerms`-Zeilen keine unerlaubten zusätzlichen `cbc:Note`-Knoten erzeugen (`UBL-SR-05`). Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/
