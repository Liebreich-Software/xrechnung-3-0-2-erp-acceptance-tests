# Support-Ticket-Vorlagen für ERP- & Faktura-Hersteller (DE / EN)

> **100 % werbefrei & gemeinfrei (`CC0-1.0`):** Kopieren, anpassen und direkt an Ihren ERP-, Shop- oder Buchhaltungs-Support schicken. Alle beigefügten Testdateien (`invalid.*`, `valid.*`, `correction.diff`) enthalten ausschließlich synthetische Musterdaten (`Musterwerk GmbH` / `Beispiel AG`, keine produktiven Kundendaten).

---

## Deutsch — Copy-Paste-Vorlage für ERP-Support / Entwickler-Ticket

```text
Betreff: Reproduzierbarer XRechnung-3.0.2-/ZUGFeRD-Exportfehler ([FEHLERCODE, z. B. BR-CO-15 / BR-DE-21 / PEPPOL-EN16931-R008]) inkl. Minimalbeispiel & Diff

Hallo Support-Team,

beim Export unserer elektronischen Rechnungen (XRechnung 3.0.2 / ZUGFeRD 2.3) lehnen Eingangsportale und Prüfsysteme unsere Dateien mit folgender Fehlermeldung ab:

- Betroffene Regel / Meldung: [z. B. PEPPOL-EN16931-R008 / BR-CO-15 / BR-DE-21 / BR-DE-15 / PDF/A-3 AFRelationship]
- Betroffenes Feld (BT / BG): [z. B. BT-24 CustomizationID / BT-112 TaxInclusiveAmount / BT-10 BuyerReference]
- Eingesetztes Produkt & Version: [z. B. ERP-Name, Version, Export-Modul / Plugin-Version]
- Syntax / Profil: [UBL 2.1 / UN/CEFACT CII / ZUGFeRD 2.3 EN 16931]
- Verwendete Prüf-Engine: Open-Source-KoSIT-Validator v1.6.3 mit XRechnung-3.0.2-Konfiguration (2026-08-31)

Zur schnellen Nachstellung füge ich ein minimales, vollständig synthetisches Testpaket (ohne echte Kundendaten) bei:

1. `invalid.xml` (bzw. `invalid.pdf`) — reproduziert den Fehler isoliert
2. `valid.xml` (bzw. `valid.pdf`) — korrigierte Referenzdatei (besteht die Prüfung fehlerfrei)
3. `correction.diff` — zeigt die minimale notwendige Änderung im Export-Output

Beobachtetes Verhalten:
- Der Export erzeugt aktuell den Zustand aus `invalid.xml` (bzw. `invalid.pdf`).
- Der KoSIT-Validator meldet daraufhin: [EXAKTE MELDUNG / HTTP 406 REJECTED / WARNUNG HIER EINFÜGEN].

Erwartetes Verhalten:
- Der Export soll das fehlerfreie Muster aus `valid.xml` (bzw. `valid.pdf`) erzeugen, sodass die Prüfung mit 0 Fehlern und 0 Warnungen bestanden wird.

Rückfragen / Bitte um Rückmeldung:
1. Lässt sich dieses Verhalten bereits über eine Konfiguration oder Feldzuordnung im System beheben?
2. Falls es sich um einen Fehler im Export-Generator handelt: In welcher Version oder mit welchem Hotfix ist die Korrektur eingeplant?

Vielen Dank vorab für eine kurze Rückmeldung mit Ticket-Nummer.

Mit freundlichen Grüßen
[Name / Abteilung]
[Kundennummer / Mandant]
```

---

## English — Copy-Paste ERP Vendor Support Ticket Template

```text
Subject: Reproducible XRechnung 3.0.2 / ZUGFeRD 2.3 Export Failure ([RULE ID, e.g. BR-CO-15 / BR-DE-21 / PEPPOL-EN16931-R008]) with Minimal Fixture & Diff

Hello Support Team,

Our electronic invoice exports (XRechnung 3.0.2 / ZUGFeRD 2.3 / EN 16931) are currently rejected by customer portals and accounting import gateways with the following validation finding:

- Rule / Error Code: [e.g. PEPPOL-EN16931-R008 / BR-CO-15 / BR-DE-21 / BR-DE-15 / PDF/A-3 AFRelationship]
- Business Term / Group: [e.g. BT-24 CustomizationID / BT-112 TaxInclusiveAmount / BT-10 BuyerReference]
- Software & Version: [e.g. ERP / Billing System Name, Version, E-Invoicing Module Version]
- Format / Profile: [UBL 2.1 / UN/CEFACT CII / ZUGFeRD 2.3 EN 16931]
- Reference Validator: Open-source KoSIT Validator v1.6.3 with XRechnung 3.0.2 configuration (2026-08-31)

To make reproduction straightforward without sharing confidential production invoices, please find attached a minimal synthetic test case (synthetic test data only):

1. `invalid.xml` (or `invalid.pdf`) — isolates the exact defect
2. `valid.xml` (or `valid.pdf`) — minimal corrected reference passing with 0 errors and 0 warnings
3. `correction.diff` — exact diff between the rejected and accepted output

Observed behavior:
- The current export matches `invalid.xml` (or `invalid.pdf`) and triggers: [PASTE EXACT VALIDATOR MESSAGE / REJECTION HERE].

Expected behavior:
- The exporter should emit the compliant output shown in `valid.xml` (or `valid.pdf`) so validation passes cleanly.

Questions:
1. Can this be resolved immediately via system configuration or field mapping?
2. If a patch in the exporter is required, what is the target version or ETA for the fix?

Thank you in advance for sharing the ticket reference and next steps.

Best regards,
[Name / Team]
[Customer ID]
```
