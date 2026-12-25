# Testfall 08 — `PEPPOL-EN16931-R008` (Leeres XML-Element `<cbc:AdditionalStreetName/>`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2 (inkl. PEPPOL-Regelsatz)
- **Regel:** `PEPPOL-EN16931-R008` (*Document MUST not contain empty elements*)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `PEPPOL-EN16931-R008` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** XML-Serializer (Template-Engine, XSLT, JAXB/DOM-Mapper) schreiben optionale leere Datenbankfelder wie Adresszusatz (`AdditionalStreetName`), Notiz (`Note`) oder Referenz als selbstschließendes `<tag/>` oder `<tag></tag>` in die XML-Ausgabe.
- **Minimaler Fix:** Optionale Elemente mit leerem oder Whitespace-only-Wert vor der Serialisierung vollständig weglassen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/peppol-en16931-r008/
