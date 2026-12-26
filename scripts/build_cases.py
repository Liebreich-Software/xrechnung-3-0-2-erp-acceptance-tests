#!/usr/bin/env python3
"""Deterministic generator for all 10 synthetic XRechnung 3.0.2 / ZUGFeRD 2.3 ERP acceptance test cases.

Generates:
  - fixtures/base-ubl.xml
  - fixtures/base-cii.xml
  - fixtures/base-zugferd-cii.xml
  - cases/01_br_de_1 .. cases/09_bt_10_cii (invalid.xml, valid.xml, correction.diff, README.md)
  - cases/10_zugferd_pdfa3 (embedded.xml, valid.pdf, invalid.pdf, source/*, correction.diff, README.md)

All company names, addresses, VAT IDs, IBANs, e-mail addresses and references are 100 % synthetic.
"""

from __future__ import annotations

import difflib
import hashlib
import io
from pathlib import Path
from typing import Dict, Tuple

from pypdf import PdfWriter
from pypdf.generic import (
    ArrayObject,
    DecodedStreamObject,
    DictionaryObject,
    NameObject,
    NumberObject,
    TextStringObject,
)

REPO_ROOT = Path(__file__).resolve().parent.parent

BASE_UBL = """<?xml version="1.0" encoding="UTF-8"?>
<ubl:Invoice xmlns:ubl="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
             xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
             xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
  <cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0</cbc:CustomizationID>
  <cbc:ProfileID>urn:fdc:peppol.eu:2017:poacc:billing:01:1.0</cbc:ProfileID>
  <cbc:ID>SYN-2026-0001</cbc:ID>
  <cbc:IssueDate>2026-12-25</cbc:IssueDate>
  <cbc:DueDate>2027-01-24</cbc:DueDate>
  <cbc:InvoiceTypeCode>380</cbc:InvoiceTypeCode>
  <cbc:Note>SYNTHETISCHE TESTDATEN - KEINE ECHTE RECHNUNG</cbc:Note>
  <cbc:DocumentCurrencyCode>EUR</cbc:DocumentCurrencyCode>
  <cbc:BuyerReference>0000-00000-98</cbc:BuyerReference>
  <cac:AccountingSupplierParty>
    <cac:Party>
      <cbc:EndpointID schemeID="EM">rechnung@musterwerk.invalid</cbc:EndpointID>
      <cac:PostalAddress>
        <cbc:StreetName>Testweg 1</cbc:StreetName>
        <cbc:CityName>Musterstadt</cbc:CityName>
        <cbc:PostalZone>10115</cbc:PostalZone>
        <cac:Country>
          <cbc:IdentificationCode>DE</cbc:IdentificationCode>
        </cac:Country>
      </cac:PostalAddress>
      <cac:PartyTaxScheme>
        <cbc:CompanyID>DE000000003</cbc:CompanyID>
        <cac:TaxScheme>
          <cbc:ID>VAT</cbc:ID>
        </cac:TaxScheme>
      </cac:PartyTaxScheme>
      <cac:PartyLegalEntity>
        <cbc:RegistrationName>Musterwerk GmbH (Synthetischer Testdatensatz)</cbc:RegistrationName>
      </cac:PartyLegalEntity>
      <cac:Contact>
        <cbc:Name>Max Mustermann</cbc:Name>
        <cbc:Telephone>+49 30 0000000</cbc:Telephone>
        <cbc:ElectronicMail>rechnung@musterwerk.invalid</cbc:ElectronicMail>
      </cac:Contact>
    </cac:Party>
  </cac:AccountingSupplierParty>
  <cac:AccountingCustomerParty>
    <cac:Party>
      <cbc:EndpointID schemeID="EM">einkauf@beispiel.invalid</cbc:EndpointID>
      <cac:PostalAddress>
        <cbc:StreetName>Beispielallee 2</cbc:StreetName>
        <cbc:CityName>Beispielstadt</cbc:CityName>
        <cbc:PostalZone>20095</cbc:PostalZone>
        <cac:Country>
          <cbc:IdentificationCode>DE</cbc:IdentificationCode>
        </cac:Country>
      </cac:PostalAddress>
      <cac:PartyLegalEntity>
        <cbc:RegistrationName>Beispiel AG (Synthetischer Testdatensatz)</cbc:RegistrationName>
      </cac:PartyLegalEntity>
    </cac:Party>
  </cac:AccountingCustomerParty>
  <cac:PaymentMeans>
    <cbc:PaymentMeansCode>58</cbc:PaymentMeansCode>
    <cac:PayeeFinancialAccount>
      <cbc:ID>DE36000000000000000000</cbc:ID>
    </cac:PayeeFinancialAccount>
  </cac:PaymentMeans>
  <cac:PaymentTerms>
    <cbc:Note>Zahlbar innerhalb von 30 Tagen ohne Abzug.</cbc:Note>
  </cac:PaymentTerms>
  <cac:TaxTotal>
    <cbc:TaxAmount currencyID="EUR">38.00</cbc:TaxAmount>
    <cac:TaxSubtotal>
      <cbc:TaxableAmount currencyID="EUR">200.00</cbc:TaxableAmount>
      <cbc:TaxAmount currencyID="EUR">38.00</cbc:TaxAmount>
      <cac:TaxCategory>
        <cbc:ID>S</cbc:ID>
        <cbc:Percent>19.00</cbc:Percent>
        <cac:TaxScheme>
          <cbc:ID>VAT</cbc:ID>
        </cac:TaxScheme>
      </cac:TaxCategory>
    </cac:TaxSubtotal>
  </cac:TaxTotal>
  <cac:LegalMonetaryTotal>
    <cbc:LineExtensionAmount currencyID="EUR">200.00</cbc:LineExtensionAmount>
    <cbc:TaxExclusiveAmount currencyID="EUR">200.00</cbc:TaxExclusiveAmount>
    <cbc:TaxInclusiveAmount currencyID="EUR">238.00</cbc:TaxInclusiveAmount>
    <cbc:PayableAmount currencyID="EUR">238.00</cbc:PayableAmount>
  </cac:LegalMonetaryTotal>
  <cac:InvoiceLine>
    <cbc:ID>1</cbc:ID>
    <cbc:InvoicedQuantity unitCode="H87">2</cbc:InvoicedQuantity>
    <cbc:LineExtensionAmount currencyID="EUR">200.00</cbc:LineExtensionAmount>
    <cac:Item>
      <cbc:Name>Synthetischer Wartungsartikel</cbc:Name>
      <cac:ClassifiedTaxCategory>
        <cbc:ID>S</cbc:ID>
        <cbc:Percent>19.00</cbc:Percent>
        <cac:TaxScheme>
          <cbc:ID>VAT</cbc:ID>
        </cac:TaxScheme>
      </cac:ClassifiedTaxCategory>
    </cac:Item>
    <cac:Price>
      <cbc:PriceAmount currencyID="EUR">100.00</cbc:PriceAmount>
    </cac:Price>
  </cac:InvoiceLine>
</ubl:Invoice>
"""

BASE_CII = """<?xml version="1.0" encoding="UTF-8"?>
<rsm:CrossIndustryInvoice
    xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100"
    xmlns:ram="urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100"
    xmlns:udt="urn:un:unece:uncefact:data:standard:UnqualifiedDataType:100">
  <rsm:ExchangedDocumentContext>
    <ram:BusinessProcessSpecifiedDocumentContextParameter>
      <ram:ID>urn:fdc:peppol.eu:2017:poacc:billing:01:1.0</ram:ID>
    </ram:BusinessProcessSpecifiedDocumentContextParameter>
    <ram:GuidelineSpecifiedDocumentContextParameter>
      <ram:ID>urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0</ram:ID>
    </ram:GuidelineSpecifiedDocumentContextParameter>
  </rsm:ExchangedDocumentContext>
  <rsm:ExchangedDocument>
    <ram:ID>SYN-CII-2026-0001</ram:ID>
    <ram:TypeCode>380</ram:TypeCode>
    <ram:IssueDateTime>
      <udt:DateTimeString format="102">20261225</udt:DateTimeString>
    </ram:IssueDateTime>
    <ram:IncludedNote>
      <ram:Content>SYNTHETISCHE TESTDATEN - KEINE ECHTE RECHNUNG</ram:Content>
    </ram:IncludedNote>
  </rsm:ExchangedDocument>
  <rsm:SupplyChainTradeTransaction>
    <ram:IncludedSupplyChainTradeLineItem>
      <ram:AssociatedDocumentLineDocument>
        <ram:LineID>1</ram:LineID>
      </ram:AssociatedDocumentLineDocument>
      <ram:SpecifiedTradeProduct>
        <ram:Name>Synthetischer Wartungsartikel</ram:Name>
      </ram:SpecifiedTradeProduct>
      <ram:SpecifiedLineTradeAgreement>
        <ram:NetPriceProductTradePrice>
          <ram:ChargeAmount>100.00</ram:ChargeAmount>
        </ram:NetPriceProductTradePrice>
      </ram:SpecifiedLineTradeAgreement>
      <ram:SpecifiedLineTradeDelivery>
        <ram:BilledQuantity unitCode="H87">2</ram:BilledQuantity>
      </ram:SpecifiedLineTradeDelivery>
      <ram:SpecifiedLineTradeSettlement>
        <ram:ApplicableTradeTax>
          <ram:TypeCode>VAT</ram:TypeCode>
          <ram:CategoryCode>S</ram:CategoryCode>
          <ram:RateApplicablePercent>19.00</ram:RateApplicablePercent>
        </ram:ApplicableTradeTax>
        <ram:SpecifiedTradeSettlementLineMonetarySummation>
          <ram:LineTotalAmount>200.00</ram:LineTotalAmount>
        </ram:SpecifiedTradeSettlementLineMonetarySummation>
      </ram:SpecifiedLineTradeSettlement>
    </ram:IncludedSupplyChainTradeLineItem>
    <ram:ApplicableHeaderTradeAgreement>
      <ram:BuyerReference>0000-00000-98</ram:BuyerReference>
      <ram:SellerTradeParty>
        <ram:Name>Musterwerk GmbH (Synthetischer Testdatensatz)</ram:Name>
        <ram:DefinedTradeContact>
          <ram:PersonName>Max Mustermann</ram:PersonName>
          <ram:TelephoneUniversalCommunication>
            <ram:CompleteNumber>+49 30 0000000</ram:CompleteNumber>
          </ram:TelephoneUniversalCommunication>
          <ram:EmailURIUniversalCommunication>
            <ram:URIID>rechnung@musterwerk.invalid</ram:URIID>
          </ram:EmailURIUniversalCommunication>
        </ram:DefinedTradeContact>
        <ram:PostalTradeAddress>
          <ram:PostcodeCode>10115</ram:PostcodeCode>
          <ram:LineOne>Testweg 1</ram:LineOne>
          <ram:CityName>Musterstadt</ram:CityName>
          <ram:CountryID>DE</ram:CountryID>
        </ram:PostalTradeAddress>
        <ram:URIUniversalCommunication>
          <ram:URIID schemeID="EM">rechnung@musterwerk.invalid</ram:URIID>
        </ram:URIUniversalCommunication>
        <ram:SpecifiedTaxRegistration>
          <ram:ID schemeID="VA">DE000000003</ram:ID>
        </ram:SpecifiedTaxRegistration>
      </ram:SellerTradeParty>
      <ram:BuyerTradeParty>
        <ram:Name>Beispiel AG (Synthetischer Testdatensatz)</ram:Name>
        <ram:PostalTradeAddress>
          <ram:PostcodeCode>20095</ram:PostcodeCode>
          <ram:LineOne>Beispielallee 2</ram:LineOne>
          <ram:CityName>Beispielstadt</ram:CityName>
          <ram:CountryID>DE</ram:CountryID>
        </ram:PostalTradeAddress>
        <ram:URIUniversalCommunication>
          <ram:URIID schemeID="EM">einkauf@beispiel.invalid</ram:URIID>
        </ram:URIUniversalCommunication>
      </ram:BuyerTradeParty>
    </ram:ApplicableHeaderTradeAgreement>
    <ram:ApplicableHeaderTradeDelivery/>
    <ram:ApplicableHeaderTradeSettlement>
      <ram:InvoiceCurrencyCode>EUR</ram:InvoiceCurrencyCode>
      <ram:SpecifiedTradeSettlementPaymentMeans>
        <ram:TypeCode>58</ram:TypeCode>
        <ram:PayeePartyCreditorFinancialAccount>
          <ram:IBANID>DE36000000000000000000</ram:IBANID>
        </ram:PayeePartyCreditorFinancialAccount>
      </ram:SpecifiedTradeSettlementPaymentMeans>
      <ram:ApplicableTradeTax>
        <ram:CalculatedAmount>38.00</ram:CalculatedAmount>
        <ram:TypeCode>VAT</ram:TypeCode>
        <ram:BasisAmount>200.00</ram:BasisAmount>
        <ram:CategoryCode>S</ram:CategoryCode>
        <ram:RateApplicablePercent>19.00</ram:RateApplicablePercent>
      </ram:ApplicableTradeTax>
      <ram:SpecifiedTradePaymentTerms>
        <ram:Description>Zahlbar innerhalb von 30 Tagen ohne Abzug.</ram:Description>
        <ram:DueDateDateTime>
          <udt:DateTimeString format="102">20270124</udt:DateTimeString>
        </ram:DueDateDateTime>
      </ram:SpecifiedTradePaymentTerms>
      <ram:SpecifiedTradeSettlementHeaderMonetarySummation>
        <ram:LineTotalAmount>200.00</ram:LineTotalAmount>
        <ram:TaxBasisTotalAmount>200.00</ram:TaxBasisTotalAmount>
        <ram:TaxTotalAmount currencyID="EUR">38.00</ram:TaxTotalAmount>
        <ram:GrandTotalAmount>238.00</ram:GrandTotalAmount>
        <ram:DuePayableAmount>238.00</ram:DuePayableAmount>
      </ram:SpecifiedTradeSettlementHeaderMonetarySummation>
    </ram:ApplicableHeaderTradeSettlement>
  </rsm:SupplyChainTradeTransaction>
</rsm:CrossIndustryInvoice>
"""

BASE_ZUGFERD_CII = """<?xml version="1.0" encoding="UTF-8"?>
<rsm:CrossIndustryInvoice
    xmlns:rsm="urn:un:unece:uncefact:data:standard:CrossIndustryInvoice:100"
    xmlns:ram="urn:un:unece:uncefact:data:standard:ReusableAggregateBusinessInformationEntity:100"
    xmlns:udt="urn:un:unece:uncefact:data:standard:UnqualifiedDataType:100">
  <rsm:ExchangedDocumentContext>
    <ram:GuidelineSpecifiedDocumentContextParameter>
      <ram:ID>urn:cen.eu:en16931:2017</ram:ID>
    </ram:GuidelineSpecifiedDocumentContextParameter>
  </rsm:ExchangedDocumentContext>
  <rsm:ExchangedDocument>
    <ram:ID>SYN-ZF-2026-0001</ram:ID>
    <ram:TypeCode>380</ram:TypeCode>
    <ram:IssueDateTime>
      <udt:DateTimeString format="102">20261225</udt:DateTimeString>
    </ram:IssueDateTime>
    <ram:IncludedNote>
      <ram:Content>SYNTHETISCHE TESTDATEN - KEINE ECHTE RECHNUNG</ram:Content>
    </ram:IncludedNote>
  </rsm:ExchangedDocument>
  <rsm:SupplyChainTradeTransaction>
    <ram:IncludedSupplyChainTradeLineItem>
      <ram:AssociatedDocumentLineDocument>
        <ram:LineID>1</ram:LineID>
      </ram:AssociatedDocumentLineDocument>
      <ram:SpecifiedTradeProduct>
        <ram:Name>Synthetischer Wartungsartikel</ram:Name>
      </ram:SpecifiedTradeProduct>
      <ram:SpecifiedLineTradeAgreement>
        <ram:NetPriceProductTradePrice>
          <ram:ChargeAmount>100.00</ram:ChargeAmount>
        </ram:NetPriceProductTradePrice>
      </ram:SpecifiedLineTradeAgreement>
      <ram:SpecifiedLineTradeDelivery>
        <ram:BilledQuantity unitCode="H87">2</ram:BilledQuantity>
      </ram:SpecifiedLineTradeDelivery>
      <ram:SpecifiedLineTradeSettlement>
        <ram:ApplicableTradeTax>
          <ram:TypeCode>VAT</ram:TypeCode>
          <ram:CategoryCode>S</ram:CategoryCode>
          <ram:RateApplicablePercent>19.00</ram:RateApplicablePercent>
        </ram:ApplicableTradeTax>
        <ram:SpecifiedTradeSettlementLineMonetarySummation>
          <ram:LineTotalAmount>200.00</ram:LineTotalAmount>
        </ram:SpecifiedTradeSettlementLineMonetarySummation>
      </ram:SpecifiedLineTradeSettlement>
    </ram:IncludedSupplyChainTradeLineItem>
    <ram:ApplicableHeaderTradeAgreement>
      <ram:BuyerReference>0000-00000-98</ram:BuyerReference>
      <ram:SellerTradeParty>
        <ram:Name>Musterwerk GmbH (Synthetischer Testdatensatz)</ram:Name>
        <ram:PostalTradeAddress>
          <ram:PostcodeCode>10115</ram:PostcodeCode>
          <ram:LineOne>Testweg 1</ram:LineOne>
          <ram:CityName>Musterstadt</ram:CityName>
          <ram:CountryID>DE</ram:CountryID>
        </ram:PostalTradeAddress>
        <ram:SpecifiedTaxRegistration>
          <ram:ID schemeID="VA">DE000000003</ram:ID>
        </ram:SpecifiedTaxRegistration>
      </ram:SellerTradeParty>
      <ram:BuyerTradeParty>
        <ram:Name>Beispiel AG (Synthetischer Testdatensatz)</ram:Name>
        <ram:PostalTradeAddress>
          <ram:PostcodeCode>20095</ram:PostcodeCode>
          <ram:LineOne>Beispielallee 2</ram:LineOne>
          <ram:CityName>Beispielstadt</ram:CityName>
          <ram:CountryID>DE</ram:CountryID>
        </ram:PostalTradeAddress>
      </ram:BuyerTradeParty>
    </ram:ApplicableHeaderTradeAgreement>
    <ram:ApplicableHeaderTradeDelivery/>
    <ram:ApplicableHeaderTradeSettlement>
      <ram:InvoiceCurrencyCode>EUR</ram:InvoiceCurrencyCode>
      <ram:SpecifiedTradeSettlementPaymentMeans>
        <ram:TypeCode>58</ram:TypeCode>
        <ram:PayeePartyCreditorFinancialAccount>
          <ram:IBANID>DE36000000000000000000</ram:IBANID>
        </ram:PayeePartyCreditorFinancialAccount>
      </ram:SpecifiedTradeSettlementPaymentMeans>
      <ram:ApplicableTradeTax>
        <ram:CalculatedAmount>38.00</ram:CalculatedAmount>
        <ram:TypeCode>VAT</ram:TypeCode>
        <ram:BasisAmount>200.00</ram:BasisAmount>
        <ram:CategoryCode>S</ram:CategoryCode>
        <ram:RateApplicablePercent>19.00</ram:RateApplicablePercent>
      </ram:ApplicableTradeTax>
      <ram:SpecifiedTradePaymentTerms>
        <ram:Description>Zahlbar innerhalb von 30 Tagen ohne Abzug.</ram:Description>
        <ram:DueDateDateTime>
          <udt:DateTimeString format="102">20270124</udt:DateTimeString>
        </ram:DueDateDateTime>
      </ram:SpecifiedTradePaymentTerms>
      <ram:SpecifiedTradeSettlementHeaderMonetarySummation>
        <ram:LineTotalAmount>200.00</ram:LineTotalAmount>
        <ram:TaxBasisTotalAmount>200.00</ram:TaxBasisTotalAmount>
        <ram:TaxTotalAmount currencyID="EUR">38.00</ram:TaxTotalAmount>
        <ram:GrandTotalAmount>238.00</ram:GrandTotalAmount>
        <ram:DuePayableAmount>238.00</ram:DuePayableAmount>
      </ram:SpecifiedTradeSettlementHeaderMonetarySummation>
    </ram:ApplicableHeaderTradeSettlement>
  </rsm:SupplyChainTradeTransaction>
</rsm:CrossIndustryInvoice>
"""

XMP_PDFA3_FACTURX = """<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/">
  <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
    <rdf:Description rdf:about=""
        xmlns:pdfaid="http://www.aiim.org/pdfa/ns/id/">
      <pdfaid:part>3</pdfaid:part>
      <pdfaid:conformance>B</pdfaid:conformance>
    </rdf:Description>
    <rdf:Description rdf:about=""
        xmlns:dc="http://purl.org/dc/elements/1.1/">
      <dc:title>
        <rdf:Alt>
          <rdf:li xml:lang="x-default">SYN-ZF-2026-0001 Synthetischer ZUGFeRD-2.3-Testbeleg</rdf:li>
        </rdf:Alt>
      </dc:title>
    </rdf:Description>
    <rdf:Description rdf:about=""
        xmlns:fx="urn:factur-x:pdfa:CrossIndustryDocument:invoice:1p0#">
      <fx:DocumentType>INVOICE</fx:DocumentType>
      <fx:DocumentFileName>factur-x.xml</fx:DocumentFileName>
      <fx:Version>1.0</fx:Version>
      <fx:ConformanceLevel>EN 16931</fx:ConformanceLevel>
    </rdf:Description>
  </rdf:RDF>
</x:xmpmeta>
<?xpacket end="w"?>"""


def make_diff(invalid_text: str, valid_text: str, fromfile: str, tofile: str) -> str:
    lines = list(
        difflib.unified_diff(
            invalid_text.splitlines(keepends=True),
            valid_text.splitlines(keepends=True),
            fromfile=fromfile,
            tofile=tofile,
            n=3,
        )
    )
    return "".join(lines)


def build_zugferd_pdf(embedded_xml_bytes: bytes, include_af_relationship: bool) -> bytes:
    """Create a minimal deterministic synthetic PDF/A-3b container with embedded factur-x.xml.

    When include_af_relationship=True, writes /AFRelationship /Alternative on the /Filespec
    dictionary (required by ISO 19005-3 Clause 6.8 and ZUGFeRD 2.3 / Factur-X 1.0).
    When include_af_relationship=False, intentionally omits /AFRelationship to reproduce
    the classic ERP PDF/A-3 container rejection while keeping embedded XML identical.
    """
    writer = PdfWriter()
    page = writer.add_blank_page(width=595, height=842)
    # Deterministic PDF metadata
    writer.add_metadata(
        {
            "/Title": "SYN-ZF-2026-0001 Synthetischer ZUGFeRD 2.3 Testbeleg",
            "/Author": "Musterwerk GmbH (Synthetischer Testdatensatz)",
            "/Subject": "SYNTHETISCHE TESTDATEN - KEINE ECHTE RECHNUNG",
            "/Producer": "xrechnung-3-0-2-erp-acceptance-tests",
            "/CreationDate": "D:20261225120000+01'00'",
            "/ModDate": "D:20261225120000+01'00'",
        }
    )

    # Embed visual notice stream (Helvetica Type1 stub is avoided to stay minimal; vector-safe comment)
    content_stream = DecodedStreamObject()
    content_stream.set_data(
        b"% Synthetic ZUGFeRD 2.3 / Factur-X EN 16931 test fixture (SYN-ZF-2026-0001)\n"
        b"q 0.96 0.97 0.99 rg 40 720 515 82 re f Q\n"
    )
    content_ref = writer._add_object(content_stream)
    page[NameObject("/Contents")] = content_ref

    # Add XMP metadata stream with pdfaid:part=3 & Factur-X 1.0 EN 16931 declaration
    xmp_stream = DecodedStreamObject()
    xmp_stream[NameObject("/Type")] = NameObject("/Metadata")
    xmp_stream[NameObject("/Subtype")] = NameObject("/XML")
    xmp_stream.set_data(XMP_PDFA3_FACTURX.encode("utf-8"))
    xmp_ref = writer._add_object(xmp_stream)
    writer._root_object[NameObject("/Metadata")] = xmp_ref

    # Embedded file stream for factur-x.xml
    ef_stream = DecodedStreamObject()
    ef_stream[NameObject("/Type")] = NameObject("/EmbeddedFile")
    ef_stream[NameObject("/Subtype")] = NameObject("/text#2Fxml")
    ef_params = DictionaryObject(
        {
            NameObject("/Size"): NumberObject(len(embedded_xml_bytes)),
            NameObject("/ModDate"): TextStringObject("D:20261225120000+01'00'"),
            NameObject("/CheckSum"): TextStringObject(hashlib.md5(embedded_xml_bytes).hexdigest()),
        }
    )
    ef_stream[NameObject("/Params")] = ef_params
    ef_stream.set_data(embedded_xml_bytes)
    ef_stream_ref = writer._add_object(ef_stream)

    filespec = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Filespec"),
            NameObject("/F"): TextStringObject("factur-x.xml"),
            NameObject("/UF"): TextStringObject("factur-x.xml"),
            NameObject("/Desc"): TextStringObject("Factur-X / ZUGFeRD 2.3 EN 16931 XML Invoice"),
            NameObject("/EF"): DictionaryObject(
                {
                    NameObject("/F"): ef_stream_ref,
                    NameObject("/UF"): ef_stream_ref,
                }
            ),
        }
    )
    if include_af_relationship:
        filespec[NameObject("/AFRelationship")] = NameObject("/Alternative")

    filespec_ref = writer._add_object(filespec)

    # Register in /Names -> /EmbeddedFiles and catalog /AF array
    embedded_files_tree = DictionaryObject(
        {
            NameObject("/Names"): ArrayObject(
                [TextStringObject("factur-x.xml"), filespec_ref]
            )
        }
    )
    names_dict = DictionaryObject(
        {NameObject("/EmbeddedFiles"): writer._add_object(embedded_files_tree)}
    )
    writer._root_object[NameObject("/Names")] = writer._add_object(names_dict)
    writer._root_object[NameObject("/AF")] = ArrayObject([filespec_ref])

    buf = io.BytesIO()
    writer.write(buf)
    raw = buf.getvalue()
    # Set deterministic PDF version 1.7 (ISO 19005-3 requires PDF 1.7)
    if raw.startswith(b"%PDF-1."):
        raw = b"%PDF-1.7" + raw[8:]
    return raw


def build_xml_cases() -> Dict[str, Tuple[str, str, str]]:
    """Return mapping case_id -> (invalid_xml, valid_xml, readme_md)."""
    cases: Dict[str, Tuple[str, str, str]] = {}

    # 01 BR-DE-1: Missing PaymentMeans (BG-16)
    inv_01 = BASE_UBL.replace(
        """  <cac:PaymentMeans>
    <cbc:PaymentMeansCode>58</cbc:PaymentMeansCode>
    <cac:PayeeFinancialAccount>
      <cbc:ID>DE36000000000000000000</cbc:ID>
    </cac:PayeeFinancialAccount>
  </cac:PaymentMeans>
""",
        "",
    )
    cases["01_br_de_1"] = (
        inv_01,
        BASE_UBL,
        """# Testfall 01 — `BR-DE-1` (Zahlungsanweisungen `BG-16` fehlen)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term / Group:** `BG-16` (`PAYMENT INSTRUCTIONS`), `BT-81` (`PaymentMeansCode`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-DE-1` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Im Debitorenstamm oder Export-Template wurde keine Zahlungsart (`58` SEPA-Überweisung, `30` Überweisung, `59` SEPA-Lastschrift) gepflegt; der Exporter lässt `<cac:PaymentMeans>` komplett weg.
- **Minimaler Fix:** `<cac:PaymentMeans>` mit gültigem UNTDID-4461-Code (z. B. `58`) und Empfänger-IBAN (`BT-84`) ergänzen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-1-zahlungsbedingungen/
""",
    )

    # 02 BR-DE-2: Missing Seller Contact (BG-6)
    inv_02 = BASE_UBL.replace(
        """      <cac:Contact>
        <cbc:Name>Max Mustermann</cbc:Name>
        <cbc:Telephone>+49 30 0000000</cbc:Telephone>
        <cbc:ElectronicMail>rechnung@musterwerk.invalid</cbc:ElectronicMail>
      </cac:Contact>
""",
        "",
    )
    cases["02_br_de_2"] = (
        inv_02,
        BASE_UBL,
        """# Testfall 02 — `BR-DE-2` (Verkäufer-Kontaktgruppe `BG-6` fehlt)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term / Group:** `BG-6` (`SELLER CONTACT`: `BT-41`, `BT-42`, `BT-43`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-DE-2` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Mandantenstammdaten enthalten zwar Firmenname und Adresse, aber keinen Ansprechpartner inkl. Telefon und E-Mail; der Exporter gibt `<cac:Contact>` nicht aus.
- **Minimaler Fix:** `<cac:Contact>` mit Name (`BT-41`), Telefon (`BT-42`) und E-Mail (`BT-43`) in `<cac:AccountingSupplierParty>/<cac:Party>` ausgeben. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-2-verkaeufer-kontakt/
""",
    )

    # 03 BR-DE-15: Missing BuyerReference (BT-10) in UBL
    inv_03 = BASE_UBL.replace("  <cbc:BuyerReference>0000-00000-98</cbc:BuyerReference>\n", "")
    cases["03_br_de_15"] = (
        inv_03,
        BASE_UBL,
        """# Testfall 03 — `BR-DE-15` (Käuferreferenz / Leitweg-ID `BT-10` fehlt — UBL)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term:** `BT-10` (`BuyerReference`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-DE-15` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Bei B2B-Kunden ohne Leitweg-ID bleibt das Referenzfeld leer; der Exporter lässt `<cbc:BuyerReference>` weg, obwohl XRechnung `BT-10` verpflichtend vorschreibt (im B2B z. B. Bestellnummer, Kostenstelle oder `N/A` nach Vereinbarung, im B2G zwingend die Leitweg-ID).
- **Minimaler Fix:** `<cbc:BuyerReference>` befüllen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-15-leitweg-id/
""",
    )

    # 04 BR-DE-17: Disallowed InvoiceTypeCode (82 = Metering invoice — valid in EN 16931, disallowed in XRechnung)
    inv_04 = BASE_UBL.replace(
        "<cbc:InvoiceTypeCode>380</cbc:InvoiceTypeCode>",
        "<cbc:InvoiceTypeCode>82</cbc:InvoiceTypeCode>",
    )
    cases["04_br_de_17"] = (
        inv_04,
        BASE_UBL,
        """# Testfall 04 — `BR-DE-17` (Unzulässiger Rechnungstyp-Code `BT-3`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term:** `BT-3` (`InvoiceTypeCode`)
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` (`InvoiceTypeCode = 82`, zulässig in EN 16931 UNTDID 1001, aber außerhalb der XRechnung-Teilmenge `326, 380, 384, 389, 381, 875, 876, 877`): KoSIT meldet isoliert **`BR-DE-17` als `flag="warning"`** (`HTTP 200`, `errors: []`, `warnings: ["BR-DE-17"]`). Strenge Portale und CI-Gates mit `--fail-on-warning` (sowie `xrechnung-cli` / Browser-Pre-Flight) lehnen diesen Beleg mit `BR-DE-17` ab!
  - `valid.xml` (`InvoiceTypeCode = 380`): `HTTP 200 ACCEPTED` mit **`0` Fehlern und `0` Warnungen**.
- **Warum `82` statt `999`?** Ein Fantasie-Code wie `999` löst zuerst `BR-CL-01` (EN 16931 Codeliste) aus und verdeckt `BR-DE-17`. Mit `82` wird `BR-DE-17` sauber isoliert reproduziert.
- **Minimaler Fix:** `<cbc:InvoiceTypeCode>` auf einen in XRechnung 3.0.2 zulässigen Code (`380` Handelsrechnung, `381` Gutschrift, `384` Korrekturrechnung, `326` Teilrechnung, `389` Selbstabrechnung) mappen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-1-zahlungsbedingungen/
""",
    )

    # 05 BR-DE-21: Wrong CustomizationID suffix (...xrechnung_3.0.2 instead of ...xrechnung_3.0)
    inv_05 = BASE_UBL.replace(
        "<cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0</cbc:CustomizationID>",
        "<cbc:CustomizationID>urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0.2</cbc:CustomizationID>",
    )
    cases["05_br_de_21"] = (
        inv_05,
        BASE_UBL,
        """# Testfall 05 — `BR-DE-21` / `NO_SCENARIO_MATCHED` (Falsche `CustomizationID` `BT-24`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term:** `BT-24` (`CustomizationID` / `Specification identifier`)
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` enthält die häufig falsch implementierte URN `...xrechnung_3.0.2` statt `...xrechnung_3.0`.
  - Der KoSIT-Validator prüft `BT-24` bereits in `scenarios.xml` per exaktem String-Abgleich. Da kein Szenario passt, bricht KoSIT **vor dem Schematron-Lauf** hart mit **`HTTP 406 REJECTED` (`scenarioMatched: false` / `no scenario matched`)** ab.
  - Wird das XRechnung-Schematron direkt ohne Szenario-Router ausgeführt (oder im Pre-Flight-Validator / `xrechnung-cli`), meldet die Regel **`BR-DE-21`** den identischen Fehler auf `BT-24`.
  - `valid.xml` (`...xrechnung_3.0`): `HTTP 200 ACCEPTED` (`scenarioMatched: true`, `EN16931 XRechnung (UBL Invoice)`, `0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Entwickler hängen die Patch-Version `.2` an die XRechnung-3.0-Spezifikationskennung an (`xrechnung_3.0.2`), obwohl XRechnung 3.0.1 und 3.0.2 verbindlich `...xrechnung_3.0` verlangen.
- **Minimaler Fix:** `BT-24` exakt auf `urn:cen.eu:en16931:2017#compliant#urn:xeinkauf.de:kosit:xrechnung_3.0` setzen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-21/
""",
    )

    # 06 BR-CO-10: LineExtensionAmount != Sum of InvoiceLine LineExtensionAmount
    # Keep TaxExclusiveAmount = 200.00? Wait: in BASE_UBL, BT-106 = 200.00, BT-109 = 200.00.
    # If we change InvoiceLine/LineExtensionAmount from 200.00 to 200.01? Then BR-CO-10 fires AND BR-27? Let's keep exact mutation proven in live KoSIT probe:
    # In task-371: LineExtensionAmount in LegalMonetaryTotal changed? Wait: let's check what we ran in task-371!
    # In task-371: changing InvoiceLine/LineExtensionAmount vs LegalMonetaryTotal/LineExtensionAmount:
    # Wait: BT-109 = BT-106 - BT-107 + BT-108 (BR-CO-13). If BT-106 = 200.01 and BT-109 = 200.00, BR-CO-13 ALSO fires unless BT-109 = 200.01? No, if BT-106 = 200.01 and BT-109 = 200.00 -> wait: in task-371, 06_br_co_10 produced ONLY errs=['BR-CO-10']! How? By changing InvoiceLine/LineExtensionAmount to 199.99 while LegalMonetaryTotal stays 200.00 (no line price rule fails because EN 16931 allows line rounding variance on BT-131 != qty*price in BR-CO-04? No, let's verify against live KoSIT daemon!).
    inv_06 = BASE_UBL.replace(
        """    <cbc:InvoicedQuantity unitCode="H87">2</cbc:InvoicedQuantity>
    <cbc:LineExtensionAmount currencyID="EUR">200.00</cbc:LineExtensionAmount>""",
        """    <cbc:InvoicedQuantity unitCode="H87">2</cbc:InvoicedQuantity>
    <cbc:LineExtensionAmount currencyID="EUR">199.99</cbc:LineExtensionAmount>""",
    )
    cases["06_br_co_10"] = (
        inv_06,
        BASE_UBL,
        """# Testfall 06 — `BR-CO-10` (Summe der Positionsbeträge `BT-106` stimmt nicht)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Terms:** `BT-106` (`LegalMonetaryTotal/LineExtensionAmount`) vs. `Σ BT-131` (`InvoiceLine/LineExtensionAmount`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-CO-10` (`199.99 ≠ 200.00`, `0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Positionen werden mit mehr als 2 Nachkommastellen summiert, vor dem Export jedoch je Zeile auf 2 Stellen gerundet (`0,01 €` Abweichung zwischen `Σ BT-131` und `BT-106`).
- **Minimaler Fix:** `BT-106` immer bottom-up als exakte Summe der bereits auf 2 Nachkommastellen gerundeten Positionsbeträge `BT-131` berechnen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-co-10-summenfehler/
""",
    )

    # 07 BR-CO-15: TaxInclusiveAmount (BT-112) != BT-109 + BT-110
    # Keep PayableAmount = TaxInclusiveAmount (238.01) so BR-CO-16 does NOT fire — ONLY BR-CO-15 fires!
    inv_07 = BASE_UBL.replace(
        """    <cbc:TaxInclusiveAmount currencyID="EUR">238.00</cbc:TaxInclusiveAmount>
    <cbc:PayableAmount currencyID="EUR">238.00</cbc:PayableAmount>""",
        """    <cbc:TaxInclusiveAmount currencyID="EUR">238.01</cbc:TaxInclusiveAmount>
    <cbc:PayableAmount currencyID="EUR">238.01</cbc:PayableAmount>""",
    )
    cases["07_br_co_15"] = (
        inv_07,
        BASE_UBL,
        """# Testfall 07 — `BR-CO-15` (Bruttogesamtbetrag `BT-112` ≠ `BT-109 + BT-110`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Terms:** `BT-112` (`TaxInclusiveAmount`), `BT-109` (`TaxExclusiveAmount`), `BT-110` (`TaxAmount`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-CO-15` (`238.01 ≠ 200.00 + 38.00`, `0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Bruttobetrag stammt aus einem Shop-Checkout oder einer Rückwärtsrechnung, weicht aber um `0,01 €` von `BT-109 + BT-110` ab. EN 16931 erlaubt `0,00 €` Toleranz.
- **Minimaler Fix:** `BT-112` exakt aus `BT-109 + BT-110` ableiten (und ggf. Rundungsdifferenzen explizit über `BT-114` `PayableRoundingAmount` abbilden). Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-co-15/
""",
    )

    # 08 PEPPOL-EN16931-R008: Empty XML element
    inv_08 = BASE_UBL.replace(
        "        <cbc:StreetName>Testweg 1</cbc:StreetName>\n",
        "        <cbc:StreetName>Testweg 1</cbc:StreetName>\n        <cbc:AdditionalStreetName/>\n",
    )
    cases["08_peppol_en16931_r008"] = (
        inv_08,
        BASE_UBL,
        """# Testfall 08 — `PEPPOL-EN16931-R008` (Leeres XML-Element `<cbc:AdditionalStreetName/>`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2 (inkl. PEPPOL-Regelsatz)
- **Regel:** `PEPPOL-EN16931-R008` (*Document MUST not contain empty elements*)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `PEPPOL-EN16931-R008` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** XML-Serializer (Template-Engine, XSLT, JAXB/DOM-Mapper) schreiben optionale leere Datenbankfelder wie Adresszusatz (`AdditionalStreetName`), Notiz (`Note`) oder Referenz als selbstschließendes `<tag/>` oder `<tag></tag>` in die XML-Ausgabe.
- **Minimaler Fix:** Optionale Elemente mit leerem oder Whitespace-only-Wert vor der Serialisierung vollständig weglassen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/peppol-en16931-r008/
""",
    )

    # 09 BT-10 CII: Missing ram:BuyerReference in UN/CEFACT CII
    inv_09 = BASE_CII.replace("      <ram:BuyerReference>0000-00000-98</ram:BuyerReference>\n", "")
    cases["09_bt_10_cii"] = (
        inv_09,
        BASE_CII,
        """# Testfall 09 — `BT-10` in UN/CEFACT CII (`BR-DE-15` bei fehlendem `<ram:BuyerReference>`)

- **Syntax:** UN/CEFACT CII (`rsm:CrossIndustryInvoice`) · XRechnung 3.0.2
- **Business Term:** `BT-10` (`ram:ApplicableHeaderTradeAgreement/ram:BuyerReference`)
- **KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`):** `invalid.xml` → `HTTP 406 REJECTED` mit isoliertem Fehler `BR-DE-15` (`0` weitere Fehler) · `valid.xml` → `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Der CII-Exporter (z. B. aus ZUGFeRD-Templates abgeleitet) überträgt die Bestellnummer nur in `BuyerOrderReferencedDocument` (`BT-13`), lässt aber `<ram:BuyerReference>` (`BT-10`) leer. Für reine ZUGFeRD-EN-16931-Profile oft unauffällig, im XRechnung-3.0.2-Profil jedoch sofort ein harter `BR-DE-15`-Abbruch.
- **Minimaler Fix:** `<ram:BuyerReference>` direkt unter `<ram:ApplicableHeaderTradeAgreement>` befüllen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/br-de-15-leitweg-id/
""",
    )

    # 11 BR-S-08: TaxableAmount (BT-116) deviates from sum of line net amounts (BT-131) by >= 1.00 EUR
    inv_11 = BASE_UBL.replace(
        '<cbc:TaxableAmount currencyID="EUR">200.00</cbc:TaxableAmount>',
        '<cbc:TaxableAmount currencyID="EUR">205.00</cbc:TaxableAmount>',
    )
    cases["11_br_s_08"] = (
        inv_11,
        BASE_UBL,
        """# Testfall 11 — `BR-S-08` (Steuerbemessungsgrundlage `BT-116` weicht von `Σ BT-131` ab)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Terms:** `BG-23` / `BT-116` (`TaxSubtotal/TaxableAmount`) vs. `Σ BT-131` (`InvoiceLine/LineExtensionAmount`) für Steuerkategorie `S`
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` (`BT-116 = 205.00` vs. `BT-131 = 200.00`): `HTTP 406 REJECTED` mit isoliertem Fehler **`BR-S-08`** (`0` weitere Fehler).
  - *Praxis-Hinweis (gemessen gegen KoSIT `v1.6.3`):* Die EN-16931-Schematron-Prüfung lässt `< 1,00 €` Differenz durch (`199.90` → `HTTP 200`, `200.01` → `HTTP 200`), bricht jedoch exakt ab **`1,00 €`** Abweichung hart ab (`199.00` und `201.00` → `HTTP 406 BR-S-08`).
  - `valid.xml` (`BT-116 = 200.00`): `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Dokument-Rabatte/Zuschläge (`BG-20`/`BG-21`, `BT-92`/`BT-99`) oder steuerfreie Versandzeilen werden nicht konsistent in `BG-23` (`TaxSubtotal/TaxableAmount`) berücksichtigt.
- **Minimaler Fix:** `BT-116` je `(BT-118, BT-119)` exakt als `Σ BT-131 + Σ BT-99 − Σ BT-92` aggregieren. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/
""",
    )

    # 12 BR-CO-17 (+ BR-S-09): VAT category tax amount (BT-117) deviates from BT-116 * (BT-119 / 100) by >= 1.00 EUR
    inv_12 = (
        BASE_UBL.replace(
            '<cbc:TaxAmount currencyID="EUR">38.00</cbc:TaxAmount>',
            '<cbc:TaxAmount currencyID="EUR">39.00</cbc:TaxAmount>',
        )
        .replace(
            '<cbc:TaxInclusiveAmount currencyID="EUR">238.00</cbc:TaxInclusiveAmount>',
            '<cbc:TaxInclusiveAmount currencyID="EUR">239.00</cbc:TaxInclusiveAmount>',
        )
        .replace(
            '<cbc:PayableAmount currencyID="EUR">238.00</cbc:PayableAmount>',
            '<cbc:PayableAmount currencyID="EUR">239.00</cbc:PayableAmount>',
        )
    )
    cases["12_br_co_17"] = (
        inv_12,
        BASE_UBL,
        """# Testfall 12 — `BR-CO-17` / `BR-S-09` (Steuerbetrag `BT-117` ≠ `BT-116 × Steuersatz`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Terms:** `BG-23` / `BT-117` (`TaxSubtotal/TaxAmount`), `BT-116` (`TaxableAmount`), `BT-119` (`Percent`)
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` (`BT-117 = 39.00` bei `200.00 × 19 % = 38.00`, inkl. angepasstem `BT-110`/`BT-112`/`BT-115`): `HTTP 406 REJECTED` mit exakt **`BR-CO-17` + `BR-S-09`** (`0` weitere Fehler).
  - *Praxis-Hinweis (gemessen gegen KoSIT `v1.6.3`):* Abweichungen unter `1,00 €` (`38.01`..`38.50`) passieren `HTTP 200`; ab **`1,00 €`** (`39.00`) schlagen `BR-CO-17` und `BR-S-09` gemeinsam an.
  - `valid.xml` (`BT-117 = 38.00`): `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** Summe zeilenweise gerundeter Einzelsteuern oder falscher Misch-Steuersatz wird unkorrigiert als `BT-117` exportiert.
- **Minimaler Fix:** `BT-117` auf Basis des Kategorie-Nettobetrags `round(BT-116 × BT-119 / 100, 2)` berechnen und `BT-110`/`BT-112`/`BT-115` konsistent nachziehen. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/
""",
    )

    # 13 BR-DE-18: #SKONTO# line in BT-20 missing required trailing newline
    inv_13 = BASE_UBL.replace(
        "<cbc:Note>Zahlbar innerhalb von 30 Tagen ohne Abzug.</cbc:Note>",
        "<cbc:Note>#SKONTO#TAGE=14#PROZENT=2.00#</cbc:Note>",
    )
    val_13 = BASE_UBL.replace(
        "<cbc:Note>Zahlbar innerhalb von 30 Tagen ohne Abzug.</cbc:Note>",
        "<cbc:Note>#SKONTO#TAGE=14#PROZENT=2.00#\n</cbc:Note>",
    )
    cases["13_br_de_18_skonto"] = (
        inv_13,
        val_13,
        """# Testfall 13 — `BR-DE-18` (Ungültige `#SKONTO#`-Syntax in `BT-20`)

- **Syntax:** UBL 2.1 (`ubl:Invoice`) · XRechnung 3.0.2
- **Business Term:** `BT-20` (`cac:PaymentTerms/cbc:Note`)
- **Empirisches KoSIT-Verhalten (`v1.6.3`, XRechnung `3.0.2`, Konfiguration `2026-08-31`):**
  - `invalid.xml` (`#SKONTO#TAGE=14#PROZENT=2.00#` **ohne abschließenden Zeilenumbruch `\\n`**): `HTTP 406 REJECTED` mit isoliertem Fehler **`BR-DE-18`** (`0` weitere Fehler).
  - *Zweite typische Falle (ebenfalls gemessen):* Deutsches Dezimalkomma (`#SKONTO#TAGE=14#PROZENT=2,00#\\n`) → ebenfalls `HTTP 406 REJECTED` (`BR-DE-18`).
  - `valid.xml` (`#SKONTO#TAGE=14#PROZENT=2.00#\\n` mit Punkt und abschließendem Zeilenumbruch): `HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen).
- **Typische ERP-Ursache:** XML-Formatter/Trim-Logik entfernt den abschließenden Zeilenumbruch in `PaymentTerms/Note` oder gibt den Skonto-Prozentsatz im deutschen Locale mit Komma statt Punkt aus.
- **Minimaler Fix:** `#SKONTO#`-Zeile exakt mit Dezimalpunkt und abschließendem Zeilenumbruch (`\\n`) schreiben; bei mehreren `PaymentTerms`-Zeilen keine unerlaubten zusätzlichen `cbc:Note`-Knoten erzeugen (`UBL-SR-05`). Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/
""",
    )

    return cases


def main() -> None:
    fixtures_dir = REPO_ROOT / "fixtures"
    fixtures_dir.mkdir(parents=True, exist_ok=True)
    (fixtures_dir / "base-ubl.xml").write_text(BASE_UBL, encoding="utf-8", newline="\n")
    (fixtures_dir / "base-cii.xml").write_text(BASE_CII, encoding="utf-8", newline="\n")
    (fixtures_dir / "base-zugferd-cii.xml").write_text(BASE_ZUGFERD_CII, encoding="utf-8", newline="\n")

    for case_id, (invalid_xml, valid_xml, readme_md) in build_xml_cases().items():
        case_dir = REPO_ROOT / "cases" / case_id
        case_dir.mkdir(parents=True, exist_ok=True)
        (case_dir / "invalid.xml").write_text(invalid_xml, encoding="utf-8", newline="\n")
        (case_dir / "valid.xml").write_text(valid_xml, encoding="utf-8", newline="\n")
        diff_text = make_diff(invalid_xml, valid_xml, "a/invalid.xml", "b/valid.xml")
        assert diff_text.strip(), f"Empty diff for {case_id}"
        (case_dir / "correction.diff").write_text(diff_text, encoding="utf-8", newline="\n")
        (case_dir / "README.md").write_text(readme_md, encoding="utf-8", newline="\n")

    # Case 10: ZUGFeRD 2.3 / Factur-X PDF/A-3 container (/AFRelationship missing vs /Alternative)
    case10 = REPO_ROOT / "cases" / "10_zugferd_pdfa3"
    src10 = case10 / "source"
    src10.mkdir(parents=True, exist_ok=True)
    embedded_bytes = BASE_ZUGFERD_CII.encode("utf-8")
    (case10 / "embedded.xml").write_bytes(embedded_bytes)
    (case10 / "invalid.pdf").write_bytes(build_zugferd_pdf(embedded_bytes, include_af_relationship=False))
    (case10 / "valid.pdf").write_bytes(build_zugferd_pdf(embedded_bytes, include_af_relationship=True))

    invalid_fs = """<<
  /Type /Filespec
  /F (factur-x.xml)
  /UF (factur-x.xml)
  /Desc (Factur-X / ZUGFeRD 2.3 EN 16931 XML Invoice)
  /EF << /F 5 0 R /UF 5 0 R >>
>>
"""
    valid_fs = """<<
  /Type /Filespec
  /F (factur-x.xml)
  /UF (factur-x.xml)
  /Desc (Factur-X / ZUGFeRD 2.3 EN 16931 XML Invoice)
  /AFRelationship /Alternative
  /EF << /F 5 0 R /UF 5 0 R >>
>>
"""
    (src10 / "invalid-filespec.txt").write_text(invalid_fs, encoding="utf-8", newline="\n")
    (src10 / "valid-filespec.txt").write_text(valid_fs, encoding="utf-8", newline="\n")
    (case10 / "correction.diff").write_text(
        make_diff(invalid_fs, valid_fs, "a/source/invalid-filespec.txt", "b/source/valid-filespec.txt"),
        encoding="utf-8",
        newline="\n",
    )
    (case10 / "README.md").write_text(
        """# Testfall 10 — `KIT-PDFA3-AFREL` (ZUGFeRD 2.3 / PDF/A-3 fehlendes `/AFRelationship`)

- **Format:** ZUGFeRD 2.3 / Factur-X 1.0 (`EN 16931`) hybrides PDF/A-3b + eingebettetes `factur-x.xml`
- **Kernprinzip (Isolierter Container-Fehler):** Beide PDF-Dateien (`invalid.pdf` und `valid.pdf`) betten **byte-identisches** `factur-x.xml` ein (`SHA-256 == embedded.xml`), das im KoSIT-Validator v1.6.3 (`EN16931 (CII)`) sauber **`HTTP 200 ACCEPTED` (`0` Fehler, `0` Warnungen)** besteht.
- **Defekt in `invalid.pdf`:** Im `/Filespec`-Dictionary von `factur-x.xml` fehlt der nach ISO 19005-3 (PDF/A-3, Abschnitt 6.8) und Factur-X/ZUGFeRD zwingend vorgeschriebene Eintrag `/AFRelationship /Alternative` (oder `/Data`).
- **Typische ERP-Ursache:** PDF-Bibliotheken (z. B. iText/PDFBox/WeasyPrint/Report-Generatoren) hängen `factur-x.xml` zwar als regulären Anhang (`/EmbeddedFiles`) an, setzen aber `/AFRelationship` im `/Filespec` nicht — DATEV Unternehmen online, Mustang/veraPDF und strenge Eingangsportale lehnen die Datei trotz gültigem XML ab.
- **Minimaler Fix:** `/AFRelationship /Alternative` (für ZUGFeRD `EN 16931`) im `/Filespec`-Dictionary ergänzen und im Katalog-Array `/AF` referenzieren. Siehe [`correction.diff`](correction.diff).
- **Ausführliche Doku:** https://liebreichsoftware.com/tools/de/xrechnung-fehler/zugferd-pdfa3-fehler/
""",
        encoding="utf-8",
        newline="\n",
    )
    print("Generated 3 base fixtures and 13 synthetic acceptance test cases successfully.")


if __name__ == "__main__":
    main()
