"""
Interfaces e estruturas de dados compartilhadas pelos provedores de OCR.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, MutableMapping


@dataclass(slots=True)
class OCRResult:
    """
    Resultado padronizado de uma execução de OCR.

    Attributes:
        text: texto completo extraído após concatenação das páginas.
        confidence: confiança global (0-1) atribuída pelo provider.
        provider: identificador legível do provider responsável.
        metadata: informações adicionais específicas do provider.
        page_results: lista de dicts com métricas por página.
        cost_usd: custo estimado (USD) da execução.
        processing_time_ms: tempo total da requisição (ms).
    """

    text: str
    confidence: float
    provider: str
    metadata: MutableMapping[str, Any] = field(default_factory=dict)
    page_results: List[Mapping[str, Any]] = field(default_factory=list)
    cost_usd: float = 0.0
    processing_time_ms: int = 0

    def ensure_metadata(self) -> MutableMapping[str, Any]:
        """
        Garante que metadata seja mutável e retorna a referência.
        """
        if not isinstance(self.metadata, dict):
            self.metadata = dict(self.metadata or {})
        return self.metadata


class OCRProviderError(RuntimeError):
    """
    Erros relacionados à execução de um provider individual.
    """


class OCRQualityError(OCRProviderError):
    """
    Erro disparado quando nenhum provider alcança a confiança mínima.
    """

    def __init__(self, message: str, *, extra_metadata: Dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.extra_metadata: Dict[str, Any] = extra_metadata or {}


class BaseOCRProvider(ABC):
    """
    Interface mínima que todo provider de OCR deve implementar.
    """

    @abstractmethod
    def process_document(self, file_path: str) -> OCRResult:
        """
        Executa OCR no arquivo e devolve um OCRResult padronizado.
        """

    @abstractmethod
    def get_provider_name(self) -> str:
        """
        Nome legível do provider (ex.: 'google_document_ai').
        """

    @abstractmethod
    def is_available(self) -> bool:
        """
        Verifica se o provider pode ser utilizado (credenciais prontas, limites, etc.).
        """

