"""
Roteador OCR responsável por orquestrar providers em cascata.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Dict, Iterable, List, Optional, Sequence

from .base_ocr_provider import BaseOCRProvider, OCRProviderError, OCRQualityError, OCRResult


class OCRRouter:
    """
    Executa providers de OCR em ordem definida até atingir um limiar de confiança.
    """

    DEFAULT_THRESHOLD = 0.75
    DEFAULT_MIN_CONFIDENCE = 0.60

    def __init__(
        self,
        *,
        providers: Optional[Sequence[BaseOCRProvider]] = None,
        confidence_thresholds: Optional[Dict[str, float]] = None,
        min_confidence: float = DEFAULT_MIN_CONFIDENCE,
    ) -> None:
        self.providers: List[BaseOCRProvider] = list(providers or [])
        self.confidence_thresholds = dict(confidence_thresholds or {})
        self.min_confidence = float(min_confidence)

    # ------------------------------------------------------------------ #
    # API pública
    # ------------------------------------------------------------------ #
    def process_with_fallback(self, file_path: str) -> OCRResult:
        """
        Executa OCR usando providers em cascata até atingir o threshold desejado.
        """

        if not self.providers:
            raise OCRProviderError("Nenhum provider OCR configurado no router.")

        attempts: List[Dict[str, float]] = []
        best_result: Optional[OCRResult] = None

        for provider in self.providers:
            provider_name = provider.get_provider_name()

            if not provider.is_available():
                attempts.append(
                    {
                        "provider": provider_name,
                        "confidence": 0.0,
                        "succeeded": False,
                        "cost_usd": 0.0,
                        "processing_time_ms": 0,
                        "skipped": True,
                    }
                )
                continue

            try:
                result = provider.process_document(file_path)
            except OCRProviderError as exc:
                attempts.append(
                    {
                        "provider": provider_name,
                        "confidence": 0.0,
                        "succeeded": False,
                        "cost_usd": 0.0,
                        "processing_time_ms": 0,
                        "error": str(exc),
                    }
                )
                continue
            except Exception as exc:  # pragma: no cover - robustez
                attempts.append(
                    {
                        "provider": provider_name,
                        "confidence": 0.0,
                        "succeeded": False,
                        "cost_usd": 0.0,
                        "processing_time_ms": 0,
                        "error": f"unexpected: {exc}",
                    }
                )
                continue

            threshold = self.confidence_thresholds.get(result.provider, self.DEFAULT_THRESHOLD)
            succeeded = result.confidence >= threshold

            attempts.append(
                {
                    "provider": result.provider,
                    "confidence": result.confidence,
                    "succeeded": succeeded,
                    "cost_usd": result.cost_usd,
                    "processing_time_ms": result.processing_time_ms,
                }
            )

            best_result = self._pick_better_result(best_result, result)

            if succeeded:
                needs_human_review = result.confidence < self.min_confidence
                return self._attach_router_metadata(
                    result,
                    attempts,
                    final_provider=result.provider,
                    needs_human_review=needs_human_review,
                )

        if best_result is None:
            raise OCRProviderError("Todos os providers foram ignorados ou indisponíveis.")

        if best_result.confidence <= self.min_confidence:
            raise OCRQualityError(
                (
                    f"confidence/confiança máxima {best_result.confidence:.2f} "
                    f"abaixo do mínimo {self.min_confidence:.2f}"
                ),
                extra_metadata={
                    "best_attempt": {
                        "provider": best_result.provider,
                        "confidence": best_result.confidence,
                    },
                    "attempts": attempts,
                    "total_attempts": len(attempts),
                },
            )

        needs_human_review = best_result.confidence < self.min_confidence
        return self._attach_router_metadata(
            best_result,
            attempts,
            final_provider=best_result.provider,
            needs_human_review=needs_human_review,
        )

    # ------------------------------------------------------------------ #
    # Internals
    # ------------------------------------------------------------------ #
    def _pick_better_result(
        self, current: Optional[OCRResult], candidate: OCRResult
    ) -> OCRResult:
        if current is None:
            return candidate

        if candidate.confidence > current.confidence:
            return candidate

        if candidate.confidence == current.confidence and candidate.cost_usd < current.cost_usd:
            return candidate

        return current

    def _attach_router_metadata(
        self,
        result: OCRResult,
        attempts: Iterable[Dict[str, float]],
        *,
        final_provider: str,
        needs_human_review: bool,
    ) -> OCRResult:
        attempts_list = list(attempts)
        total_cost = sum(attempt.get("cost_usd", 0.0) for attempt in attempts_list)
        total_time = sum(attempt.get("processing_time_ms", 0) for attempt in attempts_list)

        metadata = result.ensure_metadata()
        metadata["ocr_router"] = {
            "attempts": attempts_list,
            "total_cost_usd": total_cost,
            "total_processing_time_ms": total_time,
            "final_provider": final_provider,
            "needs_human_review": needs_human_review,
        }

        return result


