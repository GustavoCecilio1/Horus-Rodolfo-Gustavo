from types import SimpleNamespace

import pytest

from utils.ocr.base_ocr_provider import OCRProviderError, OCRResult
from utils.ocr.google_document_ai import GoogleDocumentAIProvider


class FakeDocumentAIClient:
    def __init__(self):
        self._processor_path = "projects/demo/locations/us/processors/123"
        self.last_request = None

    def processor_path(self, project_id, location, processor_id):
        return f"projects/{project_id}/locations/{location}/processors/{processor_id}"

    def process_document(self, request):
        self.last_request = request
        fake_document = SimpleNamespace(
            text="Line 1\nLine 2",
            pages=[
                SimpleNamespace(confidence=0.9),
                SimpleNamespace(confidence=0.82),
            ],
        )
        return SimpleNamespace(document=fake_document)


@pytest.fixture
def sample_pdf(tmp_path):
    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n%Fake PDF content")
    return pdf_path


def test_google_document_ai_provider_process(monkeypatch, sample_pdf):
    monkeypatch.setenv("GOOGLE_DOCUMENT_AI_PROJECT_ID", "demo-project")
    monkeypatch.setenv("GOOGLE_DOCUMENT_AI_LOCATION", "us")
    monkeypatch.setenv("GOOGLE_DOCUMENT_AI_PROCESSOR_ID", "processor-123")
    provider = GoogleDocumentAIProvider(client=FakeDocumentAIClient())

    assert provider.is_available() is True

    result = provider.process_document(str(sample_pdf))

    assert isinstance(result, OCRResult)
    assert result.provider == "google_document_ai"
    assert result.confidence == pytest.approx(0.86, abs=0.01)
    assert result.text.strip().splitlines() == ["Line 1", "Line 2"]
    router_metadata = result.metadata["provider_metadata"]
    assert router_metadata["project_id"] == "demo-project"
    assert router_metadata["processor_id"] == "processor-123"
    assert router_metadata["total_pages"] == 2
    assert result.cost_usd == pytest.approx(2 * provider.COST_PER_PAGE)


def test_google_document_ai_provider_unavailable_without_env(monkeypatch):
    monkeypatch.delenv("GOOGLE_DOCUMENT_AI_PROJECT_ID", raising=False)
    monkeypatch.delenv("GOOGLE_DOCUMENT_AI_PROCESSOR_ID", raising=False)

    provider = GoogleDocumentAIProvider(client=FakeDocumentAIClient())

    assert provider.is_available() is False


def test_google_document_ai_provider_error_handling(monkeypatch, sample_pdf):
    class ErrorClient(FakeDocumentAIClient):
        def process_document(self, request):
            raise RuntimeError("PAGE_LIMIT_EXCEEDED")

    monkeypatch.setenv("GOOGLE_DOCUMENT_AI_PROJECT_ID", "demo-project")
    monkeypatch.setenv("GOOGLE_DOCUMENT_AI_LOCATION", "us")
    monkeypatch.setenv("GOOGLE_DOCUMENT_AI_PROCESSOR_ID", "processor-123")

    provider = GoogleDocumentAIProvider(client=ErrorClient())

    with pytest.raises(OCRProviderError):
        provider.process_document(str(sample_pdf))

