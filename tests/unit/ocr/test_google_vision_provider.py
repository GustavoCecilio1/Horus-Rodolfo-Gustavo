from types import SimpleNamespace

import pytest

from utils.document_loader import DocumentBundle, DocumentSection
from utils.ocr.base_ocr_provider import OCRResult
from utils.ocr.google_vision_provider import GoogleVisionFallbackProvider


class FakeVisionClient:
    def __call__(self, file_path):
        section = DocumentSection(
            source=f"{file_path}:1",
            text="Texto reconhecido",
            metadata={"page": "1", "confidence": 0.92},
        )
        metadata = {
            "ocr_pages": 1,
            "ocr_cost_usd": 0.015,
            "confidence": 0.9,
            "source": str(file_path),
        }
        return DocumentBundle(text="Texto reconhecido", sections=[section], metadata=metadata)


def test_google_vision_fallback_provider_process(monkeypatch, tmp_path):
    pdf_path = tmp_path / "example.pdf"
    pdf_path.write_text("dummy")

    provider = GoogleVisionFallbackProvider(vision_client=FakeVisionClient())

    assert provider.is_available() is True

    result = provider.process_document(str(pdf_path))

    assert isinstance(result, OCRResult)
    assert result.provider == "google_vision"
    assert result.text == "Texto reconhecido"
    assert result.confidence == pytest.approx(0.9)
    assert result.cost_usd == pytest.approx(0.015)
    page_info = result.page_results[0]
    assert page_info["page"] == "1"
    assert page_info["confidence"] == pytest.approx(0.92)
    assert result.metadata["provider_metadata"]["confidence_source"] == "metadata"


def test_google_vision_fallback_provider_unavailable():
    provider = GoogleVisionFallbackProvider(vision_client=None)

    assert provider.is_available() is False
    with pytest.raises(Exception):
        provider.process_document("whatever.pdf")

