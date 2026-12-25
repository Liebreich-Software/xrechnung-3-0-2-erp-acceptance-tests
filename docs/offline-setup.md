# Offline-Setup & Reproduzierbare Ausführung

Alle 10 Akzeptanz-Testfälle laufen **zu 100 % offline** ohne Cloud-API, ohne Upload und ohne externe Netzwerkzugriffe.

## Voraussetzungen

- **Python 3.10+** + `pypdf` (`pip install pypdf`) für den PDF/A-3-Container-Prüfer (`10_zugferd_pdfa3`)
- **Optional (empfohlen für vollständige Schematron-Prüfung):**
  - Java 17+ / OpenJDK 25
  - Open-Source-KoSIT-Validator `validator-1.6.3-standalone.jar` (SHA-256 in [`../toolchain.lock.json`](../toolchain.lock.json))
  - XRechnung-3.0.2-Prüfkonfiguration `xrechnung-3.0.2-validator-configuration-2026-08-31.zip`
- **Optional (vollständige ISO-19005-3-PDF/A-3b-Tiefe):** `veraPDF` CLI (`verapdf --flavour 3b`)

## 1. Lauf gegen lokalen KoSIT-HTTP-Daemon (schnellste Variante, < 3 Sekunden)

```bash
java -jar validator-1.6.3-standalone.jar -D -s config/scenarios.xml -H 127.0.0.1 -P 8796
./run-tests.sh --engine kosit --kosit-url http://127.0.0.1:8796/
```

## 2. Lauf gegen KoSIT Standalone-JAR (ohne Daemon)

```bash
./run-tests.sh --engine kosit \
  --kosit-jar /opt/kosit/validator-1.6.3-standalone.jar \
  --kosit-scenarios /opt/kosit/config/scenarios.xml
```

## 3. Schneller Python-Pre-Flight ohne Java (z. B. in leichten CI-Jobs)

```bash
./run-tests.sh --engine preflight
```

> Hinweis: Der `preflight`-Modus kennzeichnet seine Ausgabe explizit als `engine="builtin-xml-preflight"` und ersetzt keinen vollständigen KoSIT-Schematron-Lauf.
