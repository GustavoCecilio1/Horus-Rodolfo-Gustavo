"""
Ferramentas OCR híbridas do projeto Hórus.

Este pacote agrupa interfaces base, implementações de providers e o roteador
responsável por orquestrar fallback inteligente entre serviços de OCR.
"""

from .base_ocr_provider import (
    BaseOCRProvider,
    OCRProviderError,
    OCRQualityError,
    OCRResult,
)
from .google_document_ai import GoogleDocumentAIProvider
from .google_vision_provider import GoogleVisionFallbackProvider
from .ocr_router import OCRRouter
from .openai_vision import OpenAIVisionProvider

__all__ = [
    "BaseOCRProvider",
    "OCRProviderError",
    "OCRQualityError",
    "OCRResult",
    "GoogleDocumentAIProvider",
    "GoogleVisionFallbackProvider",
    "OpenAIVisionProvider",
    "OCRRouter",
]

