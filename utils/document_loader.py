"""Utilitário para carregar documentos multi-formato em texto estruturado."""

from __future__ import annotations

import hashlib
... existing code ...
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from utils.ocr.base_ocr_provider import OCRProviderError, OCRResult
# Importar as definições de tipo do novo arquivo
from utils.document_types import DocumentBundle, DocumentSection 


logger = logging.getLogger(__name__)

... existing code ...
    "cirurgia": ("cirurgia", "procedimento", "osteossíntese"),
}


# REMOVER AS DEFINIÇÕES ANTIGAS
# @dataclass
# class DocumentSection:
#     """Bloco textual extraído de um documento com metadados."""
# 
#     source: str
#     text: str
#     metadata: dict[str, str] = field(default_factory=dict)
# 
# 
# @dataclass
# class DocumentBundle:
#     """Documento composto por várias seções textuais."""
# 
#     text: str
#     sections: List[DocumentSection] = field(default_factory=list)
#     metadata: Dict[str, Any] = field(default_factory=dict)


class DocumentLoader:
    """Carrega documentos de vários formatos e devolve texto consolidado."""
... existing code ...