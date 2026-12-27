# Herstellerneutrale ERP-Abnahmevorlage: XRechnung 3.0.2 mit `BR-CO-10` 1-Cent-Negativkontrolle

> **Zweck:** Diese Checkliste dient Kanzleien, Finanzabteilungen und Auftraggebern als **freiwilliger, werkzeugneutraler Abnahmetest** für ERP-, Warenwirtschafts- und Shop-Exporter vor dem **01.01.2027** (`> 800.000 €` Vorjahresgesamtumsatz für grundsätzlich betroffene inländische B2B-Umsätze, [§ 27 Abs. 38 UStG](https://www.gesetze-im-internet.de/ustg_1980/__27.html); Empfangspflicht bereits seit 2025). Sie enthält keine Rechts- oder Steuerberatung und setzt keinen bestimmten Hersteller oder Dienstleister voraus.

## Warum eine 1-Cent-Negativkontrolle?

Ein Validator-Lauf, der „grün“ meldet, beweist allein nicht, dass die Prüfkette wirklich aktiv ist (falscher Dateipfad, übersprungenes Schritt-Skript, zu lasches Profil). Erst wenn eine gezielt um **0,01 €** manipulierte Testkopie **zuverlässig rot (`BR-CO-10`)** abgewiesen wird und die korrigierte Datei **zuverlässig grün (`0` Fehler, `0` Warnungen)** durchläuft, ist die Prüfkette selbst belegt.

---

## Ablauf in 5 Schritten (100 % synthetische Daten — niemals echte Kundenrechnungen!)

| Schritt | Aktion durch ERP-Integrationspartner | Erwartetes Ergebnis | Status |
|---|---|---|---|
| **1. Synthetischer Musterbeleg** | Repräsentativen Ausgangsbeleg (B2B/B2G, mindestens 2 Positionen mit `19 %` / ggf. `7 %`, Skonto falls genutzt) mit **100 % synthetischen Daten** (`Musterwerk GmbH`, `DE000000003`, `DE36000000000000000000`, `*.invalid`) exportieren. | Vollständiges XML (UBL 2.1 oder CII) bzw. ZUGFeRD 2.3 PDF/A-3b. | ☐ |
| **2. Negativkontrolle (`BR-CO-10` — 1 Cent)** | Eine **Kopie** der Testdatei erzeugen und `Σ BT-131` (Summe der Positions-Nettobeträge) um exakt **0,01 €** von `BT-106` (`LineExtensionAmount`) abweichen lassen — z. B. [`cases/06_br_co_10/invalid.xml`](cases/06_br_co_10/invalid.xml) (`199.99` statt `200.00`). | **MUSS ROT SCHLAGEN:** `REJECTED` / Exit-Code `≠ 0`, Regel **`BR-CO-10`** gemeldet (`0` weitere Fehler bei der Referenzdatei). | ☐ |
| **3. Positivkontrolle nach Korrektur** | Korrigierten ERP-Export (bottom-up aus den auf 2 Nachkommastellen gerundeten Zeilen `BT-131` summiert) bzw. [`cases/06_br_co_10/valid.xml`](cases/06_br_co_10/valid.xml) prüfen. | **MUSS GRÜN SEIN:** `ACCEPTED` / Exit-Code `0`, **`0` Fehler, `0` Warnungen**. | ☐ |
| **4. Erweiterte Standard-Stichprobe (empfohlen)** | Ergänzend je 1 Export testen für: `BR-DE-15` (fehlende `BT-10`), `BR-DE-21` (`...xrechnung_3.0` statt `...xrechnung_3.0.2`), `BR-S-08` / `BR-CO-17` (bei `BG-23`-Differenz ab `1,00 €`), `BR-DE-18` (`#SKONTO#` mit Punkt + `\n`), sowie bei ZUGFeRD `KIT-PDFA3-AFREL` (`/AFRelationship /Alternative`). | Jede absichtliche Negativdatei schlägt fehl, jede Referenzdatei besteht mit `0` Fehlern. | ☐ |
| **5. Nachweis & Freigabe dokumentieren** | Prüfergebnis-Protokoll (Validator-Name, Version, Regelwerks-Stand, Datum, SHA-256-Hash der Testdateien, verantwortliche Person) intern ablegen. | Reproduzierbare technische Abnahme (bei Bedarf als CI-Regressionstest vor jedem ERP-Update). | ☐ |

---

## Reproduzierbarer 1-Zeilen-Test mit dieser Suite (0 Upload, offline)

```bash
git clone https://github.com/Liebreich-Software/xrechnung-3-0-2-erp-acceptance-tests.git
cd xrechnung-3-0-2-erp-acceptance-tests

# Gegen lokalen KoSIT-Validator v1.6.3 (Standalone-JAR, XRechnung 3.0.2, Konfiguration 2026-08-31):
./run-tests.sh --engine kosit \
  --kosit-jar /pfad/zu/validator-1.6.3-standalone.jar \
  --kosit-scenarios /pfad/zu/config/scenarios.xml

# Oder ohne Java (Python-3-Pre-Flight + PDF/A-3-Strukturprüfung):
./run-tests.sh --engine preflight --pdf-engine builtin
```

Referenzwerte für `cases/06_br_co_10`:
- `invalid.xml`: `HTTP 406 REJECTED` · `errors=["BR-CO-10"]` · `warnings=[]`
- `valid.xml`: `HTTP 200 ACCEPTED` · `errors=[]` · `warnings=[]`

Offizielle Regeldefinition: [Peppol BIS Billing 3.0 — `BR-CO-10`](https://docs.peppol.eu/poacc/billing/3.0/rules/ubl-tc434/BR-CO-10/)

---

## Freigabevermerk (Kopie für interne Dokumentation / E-Mail an Integrator)

```text
ERP-System / Export-Version:   _______________________________
Geprüftes Format / Profil:     [ ] XRechnung 3.0.2 UBL  [ ] CII  [ ] ZUGFeRD 2.3
Validator & Regelwerks-Stand:  _______________________________ (z. B. KoSIT v1.6.3 / 2026-08-31)
Datum / Prüfer:                _______________________________
SHA-256 Negativdatei (rot):    _______________________________ -> Befund: ____________
SHA-256 Positivdatei (grün):   _______________________________ -> 0 Fehler / 0 Warnungen
Ergebnis:                      [ ] Technisch freigegeben   [ ] Nachbesserung erforderlich
```

## Lizenz

Diese Checkliste steht wie alle Testfälle unter [`CC0-1.0`](LICENSES/CC0-1.0.txt) (gemeinfrei — frei nutzbar, kopierbar und anpassbar in Kanzlei-Leitfäden, Lastenheften und internen ERP-Abnahmen).

---

## Optional: XRechnung abgelehnt? (1-Befehl-Gegenprobe & Einzelfehler-Diagnose)

```text
# Ausgeführter Lauf gegen Open-Source-KoSIT v1.6.3 (XRechnung 3.0.2):
cases/06_br_co_10/invalid.xml  (BT-131 = 199.99 vs. BT-106 = 200.00) -> HTTP 406 REJECTED ['BR-CO-10']
cases/06_br_co_10/valid.xml    (BT-131 = 200.00 == BT-106 = 200.00) -> HTTP 200 ACCEPTED (0 err, 0 warn)
```

- **Kein Upload der Originalrechnung nötig:** [19 € Einzelfehler-Diagnose starten (`BR-CO-10` vorausgefüllt · Endpreis nach § 19 UStG)](https://liebreichsoftware.com/tools/de/xrechnung-zugferd-pruefen/?code=BR-CO-10&src=oss-br-co-10#diagnose-ohne-rechnung) *(freiwillige Zusatzleistung — die Checkliste selbst bleibt 100 % herstellerneutral).*
