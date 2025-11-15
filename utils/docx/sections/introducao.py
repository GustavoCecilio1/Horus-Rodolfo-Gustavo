"""
Módulo de formatação: 1. INTRODUÇÃO

Estrutura (conforme modelo Deoclecio):
- Parágrafo único (25-45 palavras)
- Estabelece competência técnica do perito
- Cita base legal: Lei 8.213/91, Decreto 3.048/99

Redução: 98 linhas (original) → 35 linhas (modularizado) = -64%
"""
from .base import SectionBase
import re


class IntroducaoSection(SectionBase):
    """Formatação da seção 1. INTRODUÇÃO."""

    TITLE = '1. INTRODUÇÃO'

    @staticmethod
    def extract(laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção INTRODUÇÃO.

        Args:
            laudo_text: Texto completo do laudo TXT

        Returns:
            Conteúdo da seção (string vazia se não encontrado)
        """
        # Padrão: captura da seção 1 até seção 2
        pattern = r'\s*1\.\s*INTRODUÇÃO\s*\n(.*?)(?=\n\s*2\.|$)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'\s*INTRODUÇÃO\s*\n(.*?)(?=\n\s*2\.|$)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    @staticmethod
    def format(
        doc,
        intro_text: str,
        *,
        show_heading: bool = True,
    ):
        """
        Formata seção 1. INTRODUÇÃO no DOCX.

        Estrutura:
        - Título: "1. INTRODUÇÃO" (14pt negrito centralizado)
        - Conteúdo: parágrafos justificados, 1.5 espaçamento

        Args:
            doc: Documento DOCX
            intro_text: Texto da introdução
        """
        # Espaço antes + Título
        IntroducaoSection.add_spacing(doc, 12)
        IntroducaoSection.render_heading(
            doc,
            IntroducaoSection.TITLE,
            show_heading=show_heading,
        )

        # Parágrafos justificados
        if intro_text:
            paragrafos = [p.strip() for p in intro_text.split('\n\n') if p.strip()]
            for paragrafo in paragrafos:
                IntroducaoSection.add_justified_paragraph(doc, paragrafo)
