"""
Provider Google Document AI para o router OCR híbrido.
"""

from __future__ import annotations

import os
import time
from types import SimpleNamespace
from typing import Any, Dict, Optional

from .base_ocr_provider import BaseOCRProvider, OCRProviderError, OCRResult

try:  # pragma: no cover - import opcional para ambientes sem dependência
    from google.cloud import documentai_v1 as documentai  # type: ignore
except ImportError:  # pragma: no cover - tratado em runtime
    documentai = None  # type: ignore


class GoogleDocumentAIProvider(BaseOCRProvider):
    """
    Provider que utiliza o Document AI para OCR de alta fidelidade.
    """

    PROVIDER_NAME = "google_document_ai"
    MIME_TYPE = "application/pdf"
    COST_PER_PAGE = 0.012  # USD aproximado

    def __init__(
        self,
        *,
        project_id: Optional[str] = None,
        location: Optional[str] = None,
        processor_id: Optional[str] = None,
        client: Any | None = None,
    ) -> None:
        self.project_id = project_id or os.getenv("GOOGLE_DOCUMENT_AI_PROJECT_ID")
        self.location = location or os.getenv("GOOGLE_DOCUMENT_AI_LOCATION", "us")
        self.processor_id = processor_id or os.getenv("GOOGLE_DOCUMENT_AI_PROCESSOR_ID")
        self._client = client or self._build_client()
        self._processor_name = None
        if self._client and self.project_id and self.processor_id:
            self._processor_name = self._client.processor_path(
                self.project_id, self.location, self.processor_id
            )

    # ------------------------------------------------------------------ #
    # Interface BaseOCRProvider
    # ------------------------------------------------------------------ #
    def get_provider_name(self) -> str:
        return self.PROVIDER_NAME

    def is_available(self) -> bool:
        return bool(self.project_id and self.processor_id and self._client)

    def process_document(self, file_path: str) -> OCRResult:
        if not self.is_available():
            raise OCRProviderError("Google Document AI indisponível: credenciais incompletas.")

        with open(file_path, "rb") as fp:
            content = fp.read()

        request = self._build_request(content)
        start = time.perf_counter()
        try:
            response = self._client.process_document(request=request)
        except Exception as exc:  # pragma: no cover - dependência externa
            raise OCRProviderError(f"Document AI error: {exc}") from exc
        duration_ms = int((time.perf_counter() - start) * 1000)

        document = getattr(response, "document", None)
        if document is None:
            raise OCRProviderError("Resposta do Document AI não contém documento.")

        text = getattr(document, "text", "") or ""
        pages = list(getattr(document, "pages", []) or [])

        confidence = self._calculate_confidence(pages)
        cost = len(pages) * self.COST_PER_PAGE

        metadata: Dict[str, Any] = {
            "provider_metadata": {
                "project_id": self.project_id,
                "processor_id": self.processor_id,
                "location": self.location,
                "total_pages": len(pages),
            }
        }

        page_results = [
            {
                "page": getattr(page, "page_number", index + 1),
                "confidence": getattr(page, "confidence", 0.0),
            }
            for index, page in enumerate(pages)
        ]

        return OCRResult(
            text=text,
            confidence=confidence,
            provider=self.PROVIDER_NAME,
            metadata=metadata,
            page_results=page_results,
            cost_usd=cost,
            processing_time_ms=duration_ms,
        )

    # ------------------------------------------------------------------ #
    # Internals
    # ------------------------------------------------------------------ #
    def _build_client(self):
        if documentai is None:
            return None
        return documentai.DocumentProcessorServiceClient()

    def _calculate_confidence(self, pages) -> float:
        confidences = [
            getattr(page, "confidence", None)
            for page in pages
            if getattr(page, "confidence", None) is not None
        ]
        if not confidences:
            return 0.0
        return float(sum(confidences) / len(confidences))

    def _build_request(self, content: bytes):
        if documentai is not None:
            raw_document = documentai.RawDocument(content=content, mime_type=self.MIME_TYPE)
            return documentai.ProcessRequest(name=self._processor_name, raw_document=raw_document)

        # Fallback para ambientes sem a lib instalada (utilizado em testes)
        raw_document = SimpleNamespace(content=content, mime_type=self.MIME_TYPE)
        return {"name": self._processor_name, "raw_document": raw_document}

