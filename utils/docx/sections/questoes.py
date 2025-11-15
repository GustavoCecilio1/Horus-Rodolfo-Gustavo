"""
Módulo de formatação: 6. QUESTÕES PERTINENTES

Estrutura (conforme modelo Deoclecio):
- 10 questões PADRÃO numeradas
- Formato: "1. Pergunta? Resposta."

IMPORTANTE: Usa código existente de utils/docx/questoes.py
"""
from .base import SectionBase
import re


class QuestoesSection(SectionBase):
    """Formatação da seção 6. QUESTÕES PERTINENTES."""

    TITLE = '6. QUESTÕES PERTINENTES'

    @staticmethod
    def extract(laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção QUESTÕES PERTINENTES.

        Args:
            laudo_text: Texto completo do laudo TXT

        Returns:
            Conteúdo da seção (string vazia se não encontrado)
        """
        # Padrão: aceita várias variações de título
        pattern = r'6\.\s*(?:QUESTÕES\s+PERTINENTES|QUESITOS)\s*\n(.*?)(?=\n\s*7\.|$)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'(?:QUESTÕES\s+PERTINENTES|QUESITOS)\s*\n(.*?)(?=\n\s*7\.|$)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    @staticmethod
    def format(
        doc,
        questoes_text: str,
        *,
        show_heading: bool = True,
    ):
        """
        Formata seção 6. QUESTÕES PERTINENTES.

        IMPORTANTE: Delega para código existente em sections_legacy.py

        Args:
            doc: Documento DOCX
            questoes_text: Texto das questões
        """
        QuestoesSection.add_spacing(doc, 12)
        QuestoesSection.render_heading(
            doc,
            QuestoesSection.TITLE,
            show_heading=show_heading,
        )

        # Usar código existente
        from utils.docx.sections_legacy import format_quesitos_section
        format_quesitos_section(doc, questoes_text)
