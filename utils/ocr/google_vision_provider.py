"""
Provider de fallback que encapsula o Google Vision OCR legado.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from .base_ocr_provider import BaseOCRProvider, OCRProviderError, OCRResult


class GoogleVisionFallbackProvider(BaseOCRProvider):
    """
    Adapta o `GoogleVisionOCR` legado (classe callable) para a interface nova.
    """

    PROVIDER_NAME = "google_vision"
    COST_PER_PAGE = 0.003  # USD aproximado com base em 1.50 / 1000 páginas

    def __init__(self, vision_client: Optional[Any] = None) -> None:
        self._vision_client = vision_client

    def get_provider_name(self) -> str:
        return self.PROVIDER_NAME

    def is_available(self) -> bool:
        return callable(self._vision_client)

    def process_document(self, file_path: str) -> OCRResult:
        if not self.is_available():
            raise OCRProviderError("Google Vision OCR indisponível ou não configurado.")

        bundle = self._vision_client(file_path)
        if bundle is None:
            raise OCRProviderError("Google Vision OCR retornou resultado vazio.")

        text = getattr(bundle, "text", "") or ""
        sections = list(getattr(bundle, "sections", []) or [])
        metadata = dict(getattr(bundle, "metadata", {}) or {})

        ocr_pages = metadata.get("ocr_pages", len(sections))
        cost = float(metadata.get("ocr_cost_usd", ocr_pages * self.COST_PER_PAGE))
        confidence = float(metadata.get("confidence", self._estimate_confidence(text, ocr_pages)))

        page_results = []
        for index, section in enumerate(sections):
            section_meta = getattr(section, "metadata", {}) or {}
            page_results.append(
                {
                    "page": section_meta.get("page", index + 1),
                    "confidence": section_meta.get("confidence"),
                }
            )

        provider_metadata = {
            "ocr_pages": ocr_pages,
            "source": metadata.get("source"),
            "confidence_source": "metadata" if "confidence" in metadata else "heuristic",
        }

        merged_metadata: Dict[str, Any] = dict(metadata)
        merged_metadata["provider_metadata"] = provider_metadata

        return OCRResult(
            text=text,
            confidence=confidence,
            provider=self.PROVIDER_NAME,
            metadata=merged_metadata,
            page_results=page_results,
            cost_usd=cost,
            processing_time_ms=int(metadata.get("processing_time_ms", 0)),
        )

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _estimate_confidence(self, text: str, pages: int) -> float:
        pages = max(pages, 1)
        avg_chars = len(text.strip()) / pages

        baseline = 0.55
        if avg_chars >= 1200:
            baseline += 0.25
        elif avg_chars >= 600:
            baseline += 0.18
        elif avg_chars >= 250:
            baseline += 0.12
        elif avg_chars >= 100:
            baseline += 0.07

        baseline += min(0.1, (pages - 1) * 0.02)
        return round(min(baseline, 0.95), 3)

