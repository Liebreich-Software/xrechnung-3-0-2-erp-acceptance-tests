# ERP-Fehlermuster-Mapping (Typische Ursachen nach System)

Die 13 Testfälle bilden die häufigsten technischen Ursachen ab, wegen derer XRechnung-3.0.2- und ZUGFeRD-2.3-Exporte in deutschen B2B-/B2G-Portalen und Buchhaltungssystemen (u. a. DATEV Unternehmen online, ZRE, OZG-RE, Lexware, sevDesk, Odoo, Shopware, JTL, SAP) abgewiesen werden:

| Fehler-ID | Typischer Auslöser im ERP / Shop-Exporter | Zugehöriger Testfall |
|---|---|---|
| `BR-DE-1` | Zahlungsart im Debitorenstamm leer → `<cac:PaymentMeans>` fehlt | [`cases/01_br_de_1`](../cases/01_br_de_1/) |
| `BR-DE-2` | Mandanten-Ansprechpartner nicht gepflegt → `<cac:Contact>` fehlt | [`cases/02_br_de_2`](../cases/02_br_de_2/) |
| `BR-DE-15` (UBL) | Leitweg-ID / Bestellreferenz bei B2B-Kunden leer → `<cbc:BuyerReference>` fehlt | [`cases/03_br_de_15`](../cases/03_br_de_15/) |
| `BR-DE-17` | Sonderbelegart (z. B. `82` / `386` / `388`) nicht auf `380`/`381`/`384` gemappt | [`cases/04_br_de_17`](../cases/04_br_de_17/) |
| `BR-DE-21` / `noScenarioMatched` | Patch-Version `.2` an `BT-24` angehängt (`...xrechnung_3.0.2` statt `...xrechnung_3.0`) | [`cases/05_br_de_21`](../cases/05_br_de_21/) |
| `BR-CO-10` | Positionszeilen auf 4 Stellen addiert, aber auf 2 Stellen exportiert (`0,01 €` Drift) | [`cases/06_br_co_10`](../cases/06_br_co_10/) |
| `BR-CO-15` | Brutto aus Shop-Checkout übernommen statt `BT-109 + BT-110` berechnet | [`cases/07_br_co_15`](../cases/07_br_co_15/) |
| `PEPPOL-EN16931-R008` | Serializer schreibt optionale leere DB-Spalten als `<tag/>` ins XML | [`cases/08_peppol_en16931_r008`](../cases/08_peppol_en16931_r008/) |
| `BR-DE-15` (CII) | CII-Export füllt nur `BuyerOrderReferencedDocument`, nicht `ram:BuyerReference` | [`cases/09_bt_10_cii`](../cases/09_bt_10_cii/) |
| `KIT-PDFA3-AFREL` | PDF-Bibliothek hängt `factur-x.xml` an, vergisst aber `/AFRelationship /Alternative` | [`cases/10_zugferd_pdfa3`](../cases/10_zugferd_pdfa3/) |
| `BR-S-08` | Rabatt/Zuschlag oder Versandzeile fehlt in `BG-23` (`BT-116 ≠ Σ BT-131`, ab `1,00 €` Abweichung) | [`cases/11_br_s_08`](../cases/11_br_s_08/) |
| `BR-CO-17` / `BR-S-09` | Zeilenweise gerundete Steuer weicht um `≥ 1,00 €` von `BT-116 × Steuersatz` ab | [`cases/12_br_co_17`](../cases/12_br_co_17/) |
| `BR-DE-18` | `#SKONTO#`-Zeile in `BT-20` ohne abschließendes `\n` oder mit Dezimalkomma statt Punkt | [`cases/13_br_de_18_skonto`](../cases/13_br_de_18_skonto/) |
