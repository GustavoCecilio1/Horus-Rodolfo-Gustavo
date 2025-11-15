from dataclasses import replace
from typing import Optional

import pytest

from utils.ocr.base_ocr_provider import (
    BaseOCRProvider,
    OCRProviderError,
    OCRQualityError,
    OCRResult,
)
from utils.ocr.ocr_router import OCRRouter


class FakeProvider(BaseOCRProvider):
    def __init__(
        self,
        *,
        name: str,
        confidence: float,
        available: bool = True,
        cost_usd: float = 0.0,
        time_ms: int = 1000,
        raise_error: bool = False,
        unexpected_error: bool = False,
    ):
        self._name = name
        self._confidence = confidence
        self._available = available
        self._cost = cost_usd
        self._time = time_ms
        self._raise_error = raise_error
        self._unexpected_error = unexpected_error
        self.calls = 0

    def process_document(self, file_path: str) -> OCRResult:
        self.calls += 1
        if self._raise_error:
            if self._unexpected_error:
                raise RuntimeError("network down")
            raise OCRProviderError("provider failure")

        return OCRResult(
            text=f"{self._name} text for {file_path}",
            confidence=self._confidence,
            provider=self._name,
            metadata={"file_path": file_path},
            page_results=[{"page": 1, "confidence": self._confidence}],
            cost_usd=self._cost,
            processing_time_ms=self._time,
        )

    def get_provider_name(self) -> str:
        return self._name

    def is_available(self) -> bool:
        return self._available


def make_router(
    primary_confidence: float,
    secondary_confidence: float,
    *,
    thresholds: Optional[dict[str, float]] = None,
) -> tuple[OCRRouter, FakeProvider, FakeProvider]:
    primary = FakeProvider(name="primary", confidence=primary_confidence, cost_usd=0.05, time_ms=1200)
    secondary = FakeProvider(name="secondary", confidence=secondary_confidence, cost_usd=0.04, time_ms=900)
    router = OCRRouter(
        providers=[primary, secondary],
        confidence_thresholds=thresholds or {"primary": 0.85, "secondary": 0.75},
    )
    return router, primary, secondary


def test_primary_provider_success(monkeypatch) -> None:
    router, primary, secondary = make_router(0.9, 0.5)

    result = router.process_with_fallback("doc.pdf")

    assert result.provider == "primary"
    assert primary.calls == 1
    assert secondary.calls == 0
    metadata = result.metadata["ocr_router"]
    assert metadata["final_provider"] == "primary"
    assert metadata["total_cost_usd"] == pytest.approx(0.05)
    assert metadata["total_processing_time_ms"] == 1200
    assert metadata["attempts"] == [
        {
            "provider": "primary",
            "confidence": pytest.approx(0.9),
            "succeeded": True,
            "cost_usd": pytest.approx(0.05),
            "processing_time_ms": 1200,
        }
    ]


def test_fallback_to_next_provider(monkeypatch) -> None:
    router, primary, secondary = make_router(0.7, 0.82)

    result = router.process_with_fallback("fallback.pdf")

    assert result.provider == "secondary"
    assert primary.calls == 1
    assert secondary.calls == 1
    metadata = result.metadata["ocr_router"]
    assert metadata["final_provider"] == "secondary"
    assert metadata["total_cost_usd"] == pytest.approx(0.09)
    assert metadata["total_processing_time_ms"] == 2100
    assert metadata["attempts"][0]["provider"] == "primary"
    assert metadata["attempts"][0]["succeeded"] is False
    assert metadata["attempts"][1]["provider"] == "secondary"
    assert metadata["attempts"][1]["succeeded"] is True


def test_all_providers_fail_raises_quality_error() -> None:
    router, primary, secondary = make_router(0.4, 0.5, thresholds={"primary": 0.85, "secondary": 0.75})

    with pytest.raises(OCRQualityError) as excinfo:
        router.process_with_fallback("unreadable.pdf")

    assert "confidence" in str(excinfo.value)
    assert primary.calls == 1
    assert secondary.calls == 1


def test_router_preserves_highest_confidence_on_failure_chain() -> None:
    router, primary, secondary = make_router(0.6, 0.59, thresholds={"primary": 0.85, "secondary": 0.75})

    with pytest.raises(OCRQualityError) as excinfo:
        router.process_with_fallback("difficult.pdf")

    error_metadata = excinfo.value.extra_metadata
    assert error_metadata["best_attempt"]["provider"] == "primary"
    assert error_metadata["best_attempt"]["confidence"] == pytest.approx(0.6)
    assert error_metadata["total_attempts"] == 2


def test_router_skips_provider_on_error() -> None:
    failing = FakeProvider(name="primary", confidence=0.0, raise_error=True)
    succeeding = FakeProvider(name="secondary", confidence=0.82)
    router = OCRRouter(
        providers=[failing, succeeding],
        confidence_thresholds={"primary": 0.85, "secondary": 0.75},
    )

    result = router.process_with_fallback("error.pdf")

    assert result.provider == "secondary"
    metadata = result.metadata["ocr_router"]
    assert metadata["attempts"][0]["provider"] == "primary"
    assert metadata["attempts"][0]["succeeded"] is False
    assert "error" in metadata["attempts"][0]
    assert metadata["attempts"][1]["provider"] == "secondary"



