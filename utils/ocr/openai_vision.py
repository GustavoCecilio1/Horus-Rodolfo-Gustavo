"""
Provider OpenAI Vision (GPT-4o) para fallback interpretativo no OCR híbrido.
"""

from __future__ import annotations

import base64
import json
import os
import time
from io import BytesIO
from typing import Any, Callable, Dict, Iterable, List, Optional

from .base_ocr_provider import BaseOCRProvider, OCRProviderError, OCRResult

try:  # pragma: no cover - import opcional
    from openai import OpenAI  # type: ignore
except ImportError:  # pragma: no cover
    OpenAI = None  # type: ignore

try:  # pragma: no cover
    from pdf2image import convert_from_path  # type: ignore
except ImportError:  # pragma: no cover
    convert_from_path = None  # type: ignore


class OpenAIVisionProvider(BaseOCRProvider):
    """
    Provider que utiliza o GPT-4o Vision para interpretar documentos complexos.
    """

    PROVIDER_NAME = "openai_vision"
    SYSTEM_PROMPT = (
        "Você é um perito médico especializado em OCR. Transcreva fielmente TODO o "
        "conteúdo textual do documento (impresso, manuscrito, tabelas). Retorne JSON "
        "no formato {\"text\": str, \"confidence\": float, \"notes\": str}."
    )
    COST_PER_PAGE = 0.010  # USD aproximado

    def __init__(
        self,
        *,
        client: Any | None = None,
        image_converter: Callable[[str, int], Iterable[Any]] | None = None,
        model: Optional[str] = None,
        dpi: Optional[int] = None,
        max_output_tokens: Optional[int] = None,
    ) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = model or os.getenv("OPENAI_VISION_MODEL", "gpt-4o-mini")
        self.dpi = dpi or int(os.getenv("OPENAI_VISION_DPI", "200"))
        self.max_output_tokens = max_output_tokens or int(
            os.getenv("OPENAI_VISION_MAX_TOKENS", "900")
        )

        self._client = client or self._build_client()
        self._image_converter = image_converter or self._default_image_converter()

    # ------------------------------------------------------------------ #
    # Interface BaseOCRProvider
    # ------------------------------------------------------------------ #
    def get_provider_name(self) -> str:
        return self.PROVIDER_NAME

    def is_available(self) -> bool:
        return bool(self.api_key and self._client and self._image_converter)

    def process_document(self, file_path: str) -> OCRResult:
        if not self.is_available():
            raise OCRProviderError("OpenAI Vision indisponível: configure OPENAI_API_KEY e dependências.")

        images = list(self._image_converter(file_path, self.dpi))
        if not images:
            raise OCRProviderError("Conversão do PDF para imagens retornou zero páginas.")

        encoded_images = [self._encode_image(image) for image in images]

        start = time.perf_counter()
        response_text = self._call_openai(encoded_images)
        duration_ms = int((time.perf_counter() - start) * 1000)

        parsed = self._parse_response(response_text)

        metadata = {
            "provider_metadata": {
                "model": self.model,
                "pages": len(encoded_images),
                "notes": parsed.get("notes"),
            }
        }

        cost = len(encoded_images) * self.COST_PER_PAGE

        return OCRResult(
            text=parsed.get("text", "").strip(),
            confidence=float(parsed.get("confidence", 0.7)),
            provider=self.PROVIDER_NAME,
            metadata=metadata,
            page_results=[],
            cost_usd=cost,
            processing_time_ms=duration_ms,
        )

    # ------------------------------------------------------------------ #
    # Internals
    # ------------------------------------------------------------------ #
    def _build_client(self):
        if OpenAI is None:
            return None
        return OpenAI(api_key=self.api_key)

    def _default_image_converter(self):
        if convert_from_path is None:
            return None

        def _converter(file_path: str, dpi: int):
            return convert_from_path(file_path, dpi=dpi)

        return _converter

    def _encode_image(self, image) -> str:
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    def _call_openai(self, encoded_images: List[str]) -> str:
        user_content = [
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{encoded}"},
            }
            for encoded in encoded_images
        ]

        user_content.append(
            {
                "type": "text",
                "text": (
                    "Transcreva integralmente o conteúdo dessas imagens. "
                    "Retorne JSON com campos text, confidence (0-1) e notes."
                ),
            }
        )

        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.0,
                max_tokens=self.max_output_tokens,
            )
        except Exception as exc:  # pragma: no cover - dependência externa
            raise OCRProviderError(f"OpenAI Vision error: {exc}") from exc

        choice = response.choices[0]
        return choice.message.content.strip()

    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        try:
            parsed = json.loads(response_text)
            if not isinstance(parsed, dict):
                raise ValueError("Resposta não é um objeto JSON")
            return parsed
        except Exception:
            return {"text": response_text, "confidence": 0.7, "notes": None}

