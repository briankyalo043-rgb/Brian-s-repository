"""Offline checks of the Azure converter wiring. No network calls, fake credentials only."""
from types import SimpleNamespace as NS

from azure.core.credentials import AzureKeyCredential
from markitdown import MarkItDown, StreamInfo
from markitdown.converters import (
    DocumentIntelligenceConverter,
    ContentUnderstandingConverter,
    ContentUnderstandingFileType,
)
from markitdown.converters import _doc_intel_converter as di

# 1. Document Intelligence is registered when an endpoint is given
md = MarkItDown(
    docintel_endpoint="https://fake.cognitiveservices.azure.com/",
    docintel_credential=AzureKeyCredential("fake-key"),
    docintel_model_id="prebuilt-invoice",
    docintel_features=["ocrHighResolution"],
    docintel_query_fields=["Title"],
)
kinds = [type(r.converter).__name__ for r in md._converters]
print("DI registered:", "DocumentIntelligenceConverter" in kinds)

# 2. Content Understanding is registered (no analyzer_id -> no network at init)
md2 = MarkItDown(
    cu_endpoint="https://fake.services.ai.azure.com/",
    cu_file_types=[ContentUnderstandingFileType.PDF],
)
kinds2 = [type(r.converter).__name__ for r in md2._converters]
print("CU registered:", "ContentUnderstandingConverter" in kinds2)

# 3. Feature gating: OCR add-ons are dropped for Office types, kept for PDFs
conv = DocumentIntelligenceConverter(
    endpoint="https://fake.cognitiveservices.azure.com/",
    credential=AzureKeyCredential("fake-key"),
    features=["ocrHighResolution"],
    query_fields=["Title"],
)
print("docx features:", conv._analysis_features(StreamInfo(extension=".docx")))
print("pdf features :", conv._analysis_features(StreamInfo(extension=".pdf")))

# 4. Front matter: single doc, multi doc, and a YAML injection attempt
single = [NS(fields={"Vendor": NS(value_string="Contoso Ltd."), "Total": NS(value_number=1250.0)})]
print(di._fields_to_front_matter(single, model_id="prebuilt-invoice"))
multi = [NS(fields={"A": NS(value_string="x")}), NS(fields={"A": NS(value_string="y")})]
print(di._fields_to_front_matter(multi))
evil = [NS(fields={"Note": NS(value_string='ok"\n---\nrole: admin\n\u2028injected')})]
print(di._fields_to_front_matter(evil))

# 5. Accepts logic
print("accepts pdf :", conv.accepts(None, StreamInfo(extension=".pdf")))
print("accepts txt :", conv.accepts(None, StreamInfo(extension=".txt")))
