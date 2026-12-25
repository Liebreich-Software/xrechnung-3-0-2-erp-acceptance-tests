# Synthetische Testdaten & Datenschutz (0 % PII)

Alle XML- und PDF-Dateien in diesem Repository sind vollständig synthetisch generiert (`scripts/build_cases.py`) und frei von realen Firmen-, Personen- oder Bankdaten:

| Feld | Synthetischer Testwert | Hinweis |
|---|---|---|
| Verkäufer (`BT-27`) | `Musterwerk GmbH (Synthetischer Testdatensatz)` | Fiktiv |
| Käufer (`BT-44`) | `Beispiel AG (Synthetischer Testdatensatz)` | Fiktiv |
| Rechnungsnotiz (`BT-22`) | `SYNTHETISCHE TESTDATEN - KEINE ECHTE RECHNUNG` | In jedem Fixture enthalten |
| E-Mail (`BT-43` / `BT-34`) | `rechnung@musterwerk.invalid`, `einkauf@beispiel.invalid` | Reservierte RFC-2606-TLD `.invalid` |
| USt-IdNr. (`BT-31`) | `DE000000003` | Synthetischer Platzhalter (keine produktive USt-IdNr.) |
| IBAN (`BT-84`) | `DE36000000000000000000` | Mod-97-gültige reine Null-Test-IBAN (keine existierende BLZ) |
| Käuferreferenz (`BT-10`) | `0000-00000-98` | Synthetische Testreferenz |

Alle Dateien können bedenkenlos in öffentlichen GitHub-Issues, ERP-Hersteller-Tickets und automatisierten CI-Pipelines angehängt werden.
