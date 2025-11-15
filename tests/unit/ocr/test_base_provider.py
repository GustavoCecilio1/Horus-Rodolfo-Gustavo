from dataclasses import asdict
from typing import Dict, List

import pytest

from utils.ocr.base_ocr_provider import (
    BaseOCRProvider,
    OCRProviderError,
    OCRQualityError,
    OCRResult,
)


class DummyProvider(BaseOCRProvider):
    def __init__(self, *, name: str = "dummy", available: bool = True):
        self._name = name
        self._available = available

    def process_document(self, file_path: str) -> OCRResult:
        return OCRResult(
            text="example text",
            confidence=0.9,
            provider=self._name,
            metadata={"file_path": file_path},
            page_results=[{"page": 1, "confidence": 0.9}],
            cost_usd=0.01,
            processing_time_ms=1234,
        )

    def get_provider_name(self) -> str:
        return self._name

    def is_available(self) -> bool:
        return self._available


def test_ocr_result_dataclass_roundtrip() -> None:
    result = OCRResult(
        text="full text",
        confidence=0.82,
        provider="test-provider",
        metadata={"foo": "bar"},
        page_results=[{"page": 1, "confidence": 0.9}, {"page": 2, "confidence": 0.74}],
        cost_usd=0.12,
        processing_time_ms=3210,
    )

    serialized = asdict(result)

    assert serialized["text"] == "full text"
    assert serialized["confidence"] == pytest.approx(0.82)
    assert serialized["provider"] == "test-provider"
    assert isinstance(serialized["metadata"], Dict)
    assert isinstance(serialized["page_results"], List)
    assert serialized["cost_usd"] == pytest.approx(0.12)
    assert serialized["processing_time_ms"] == 3210


def test_base_provider_contract() -> None:
    provider = DummyProvider()
    result = provider.process_document("sample.pdf")

    assert isinstance(result, OCRResult)
    assert result.provider == "dummy"
    assert result.confidence == pytest.approx(0.9)
    assert result.metadata["file_path"] == "sample.pdf"
    assert provider.get_provider_name() == "dummy"
    assert provider.is_available() is True


def test_provider_error_hierarchy() -> None:
    with pytest.raises(OCRProviderError):
        raise OCRProviderError("provider failure")

    with pytest.raises(OCRQualityError):
        raise OCRQualityError("confidence below minimum")


