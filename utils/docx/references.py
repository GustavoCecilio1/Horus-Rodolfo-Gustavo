"""Funções para manipulação da seção de referências bibliográficas."""

from typing import List

from docx import Document


def detect_titles_for_italics(references: List[str]) -> List[List[str]]:
    """Retorna lista de títulos que deverão receber itálico.

    Implementação completa será desenvolvida na Fase 3.
    """

    raise NotImplementedError("Implementar detecção de itálico na Fase 3")


def format_references_section(document: Document, references: List[str]) -> None:
    """Formata a seção de referências no documento.

    Implementação completa será desenvolvida na Fase 3.
    """

    raise NotImplementedError("Implementar formatação de referências na Fase 3")


