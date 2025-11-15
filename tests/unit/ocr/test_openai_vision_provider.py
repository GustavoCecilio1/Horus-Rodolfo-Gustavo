import json
from types import SimpleNamespace

import pytest

from utils.ocr.base_ocr_provider import OCRProviderError, OCRResult
from utils.ocr.openai_vision import OpenAIVisionProvider


class FakeImage:
    def save(self, buffer, format="PNG"):
        buffer.write(b"fake-image")


class FakeChatCompletions:
    def __init__(self, response_text: str):
        self._response_text = response_text

    def create(self, model, messages, temperature, max_tokens):
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=self._response_text,
                    )
                )
            ]
        )


class FakeOpenAIClient:
    def __init__(self, response_text: str):
        self.chat = SimpleNamespace(completions=FakeChatCompletions(response_text))


def fake_convert_from_path(file_path, dpi):
    assert dpi == 200
    return [FakeImage(), FakeImage()]


@pytest.fixture
def sample_pdf(tmp_path):
    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n%Fake PDF content")
    return pdf_path


def test_openai_vision_provider_process(monkeypatch, sample_pdf):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    response_payload = json.dumps(
        {
            "text": "Extracted text block",
            "confidence": 0.78,
            "notes": "ok",
        }
    )
    client = FakeOpenAIClient(response_payload)
    provider = OpenAIVisionProvider(client=client, image_converter=fake_convert_from_path, max_output_tokens=400)

    assert provider.is_available() is True

    result = provider.process_document(str(sample_pdf))

    assert isinstance(result, OCRResult)
    assert result.provider == "openai_vision"
    assert result.text == "Extracted text block"
    assert result.confidence == pytest.approx(0.78)
    assert result.cost_usd == pytest.approx(2 * provider.COST_PER_PAGE)
    provider_metadata = result.metadata["provider_metadata"]
    assert provider_metadata["pages"] == 2
    assert provider_metadata["model"] == provider.model


def test_openai_vision_provider_unavailable_without_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    provider = OpenAIVisionProvider(client=FakeOpenAIClient("{}"), image_converter=fake_convert_from_path)

    assert provider.is_available() is False


def test_openai_vision_provider_error_handling(monkeypatch, sample_pdf):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

    class RaisingCompletions(FakeChatCompletions):
        def create(self, model, messages, temperature, max_tokens):
            raise RuntimeError("invalid request")

    client = FakeOpenAIClient("{}")
    client.chat = SimpleNamespace(completions=RaisingCompletions("{}"))
    provider = OpenAIVisionProvider(client=client, image_converter=fake_convert_from_path)

    with pytest.raises(OCRProviderError):
        provider.process_document(str(sample_pdf))

