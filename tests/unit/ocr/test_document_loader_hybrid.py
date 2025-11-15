import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest

from utils.document_loader import DocumentBundle, DocumentLoader, DocumentSection
from utils.ocr.base_ocr_provider import OCRResult


class FakePdfReader:
    def __init__(self, _fp):
        self.pages = [
            SimpleNamespace(extract_text=lambda: "Página 1"),
            SimpleNamespace(extract_text=lambda: "Página 2"),
        ]


class FakeRouter:
    def __init__(self, result: OCRResult):
        self._result = result
        self.calls = []

    def process_with_fallback(self, file_path: str) -> OCRResult:
        self.calls.append(file_path)
        return self._result


@pytest.fixture(autouse=True)
def fake_pypdf(monkeypatch):
    fake_module = types.SimpleNamespace(PdfReader=FakePdfReader)
    monkeypatch.setitem(sys.modules, "pypdf", fake_module)
    yield
    monkeypatch.delitem(sys.modules, "pypdf", raising=False)


def build_ocr_result():
    return OCRResult(
        text="Texto página 1\fTexto página 2",
        confidence=0.88,
        provider="google_document_ai",
        metadata={
            "provider_metadata": {"project_id": "demo", "processor_id": "123"},
            "ocr_router": {
                "attempts": [{"provider": "google_document_ai", "confidence": 0.88, "succeeded": True}],
                "final_provider": "google_document_ai",
                "total_cost_usd": 0.024,
                "total_processing_time_ms": 850,
                "needs_human_review": False,
            },
        },
        page_results=[
            {"page": 1, "confidence": 0.9},
            {"page": 2, "confidence": 0.86},
        ],
        cost_usd=0.024,
        processing_time_ms=850,
    )


def test_document_loader_uses_hybrid_router(monkeypatch, tmp_path):
    monkeypatch.setenv("HORUS_USE_HYBRID_OCR", "1")

    sample_pdf = tmp_path / "arquivo.pdf"
    sample_pdf.write_bytes(b"%PDF-1.4\n%fake")

    result = build_ocr_result()
    fake_router = FakeRouter(result)

    monkeypatch.setattr(DocumentLoader, "_build_default_ocr_reader", lambda self, cache_dir=None: None)
    monkeypatch.setattr(
        DocumentLoader,
        "_build_ocr_router",
        lambda self, existing_reader=None: fake_router,
    )

    loader = DocumentLoader()
    bundle = loader.load(str(sample_pdf))

    assert fake_router.calls == [str(sample_pdf)]
    assert "Texto página 1" in bundle.text
    assert "Texto página 2" in bundle.text
    assert bundle.metadata["ocr_provider"] == "google_document_ai"
    assert bundle.metadata["ocr_confidence"] == pytest.approx(0.88)
    assert bundle.metadata["ocr_router"]["final_provider"] == "google_document_ai"
    assert len(bundle.sections) == 2
    assert bundle.sections[0].metadata["extraction_method"] == "ocr"


def test_document_loader_falls_back_when_router_disabled(monkeypatch, tmp_path):
    monkeypatch.setenv("HORUS_USE_HYBRID_OCR", "0")

    sample_pdf = tmp_path / "arquivo.pdf"
    sample_pdf.write_bytes(b"%PDF-1.4\n%fake")

    fake_bundle = DocumentBundle(
        text="Texto legacy",
        sections=[
            DocumentSection(
                source="arquivo.pdf:1",
                text="Texto legacy",
                metadata={"page": "1", "extraction_method": "ocr"},
            )
        ],
        metadata={"ocr_provider": "google_vision", "ocr_cost_usd": 0.01},
    )

    class FakeVision:
        def __call__(self, path):
            return fake_bundle

    monkeypatch.setattr(DocumentLoader, "_build_default_ocr_reader", lambda self, cache_dir=None: FakeVision())

    loader = DocumentLoader()
    bundle = loader.load(str(sample_pdf))

    assert bundle.text == "Texto legacy"
    assert bundle.metadata["ocr_provider"] == "google_vision"

