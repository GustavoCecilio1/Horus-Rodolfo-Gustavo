"""
Define as estruturas de dados (dataclasses) centrais para o Hórus.

Este arquivo isola as definições de tipo para evitar dependências circulares
e permitir que todos os agentes e utilitários importem de uma
fonte única e estável.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List

# ============================================================================
# DATACLASSES (Estruturas de Dados)
# ============================================================================

@dataclass
class DocumentSection:
    """Bloco textual extraído de um documento com metadados."""
    source: str
    text: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class DocumentBundle:
    """Documento composto por várias seções textuais."""
    text: str
    sections: List[DocumentSection] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)