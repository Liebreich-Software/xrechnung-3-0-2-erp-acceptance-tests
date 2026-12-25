# Testfall 10 — `KIT-PDFA3-AFREL` (ZUGFeRD 2.3 / PDF/A-3 fehlendes `/AFRelationship`)

- **Format:** ZUGFeRD 2.3 / Factur-X 1.0 (`EN 16931`) hybrides PDF/A-3b + eingebettetes `factur-x.xml`
- **Kernprinzip (Isolierter Container-Fehler):** Beide PDF-Dateien (`invalid.pdf` und `valid.pdf`) betten **byte-identisches** `factur-x.xml` ein (`SHA-256 == embedded.xml`), das im KoSIT-Validator v1.6.3 (`EN16931 (CII)`) sauber **`HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen)** besteht.
- **Defekt in `invalid.pdf`:** Im `/Filespec`-Dictionary von `factur-x.xml` fehlt der nach ISO 19005-3 (PDF/A-3, Abschnitt 6.8) und Factur-X/ZUGFeRD zwingend vorgeschriebene Eintrag `/AFRelationship /Alternative` (oder `/Data`).
- **Typische ERP-Ursache:** PDF-Bibliotheken (z. B. iText/PDFBox/WeasyPrint/Report-Generatoren) hängen `factur-x.xml` zwar als regulären Anhang (`/EmbeddedFiles`) an, setzen aber `/AFRelationship` im `/Filespec` nicht — DATEV Unternehmen online, Mustang/veraPDF und strenge Eingangsportale lehnen die Datei trotz gültigem XML ab.
- **Minimaler Fix:** `/AFRelationship /Alternative` (für ZUGFeRD `EN 16931`) im `/Filespec`-Dictionary ergänzen und im Katalog-Array `/AF` referenzieren. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/zugferd-pdfa3-fehler/
