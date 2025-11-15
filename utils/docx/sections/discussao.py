"""
Módulo de formatação: 5. DISCUSSÃO TÉCNICA

Estrutura (conforme modelo Deoclecio):
- 3-4 parágrafos argumentativos
- SEM subtítulos internos
- Tom: pró-periciando, técnico, assertivo
- Correlação: Profissão → Sequelas → Incapacidade

Redução: 100 linhas (original) → 35 linhas (modularizado) = -65%
"""
from docx.shared import Pt
from .base import SectionBase
import re


class DiscussaoSection(SectionBase):
    """Formatação da seção 5. DISCUSSÃO TÉCNICA."""

    TITLE = '5. DISCUSSÃO TÉCNICA'

    @staticmethod
    def extract(laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção DISCUSSÃO TÉCNICA.

        Args:
            laudo_text: Texto completo do laudo TXT

        Returns:
            Conteúdo da seção (string vazia se não encontrado)
        """
        # Padrão: captura da seção 5 até seção 6
        pattern = r'\s*5\.\s*DISCUSSÃO\s+TÉCNICA\s*\n(.*?)(?=\n\s*6\.|$)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'\s*DISCUSSÃO\s+TÉCNICA\s*\n(.*?)(?=\n\s*6\.|$)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    @staticmethod
    def format(
        doc,
        discussao_text: str,
        *,
        show_heading: bool = True,
    ):
        """
        Formata seção 5. DISCUSSÃO TÉCNICA.

        Estrutura:
        - Parágrafos argumentativos (SEM subtítulos)
        - Espaçamento generoso (seção crítica)

        Args:
            doc: Documento DOCX
            discussao_text: Texto da discussão
        """
        # Espaço antes + Título
        DiscussaoSection.add_spacing(doc, 12)
        DiscussaoSection.render_heading(
            doc,
            DiscussaoSection.TITLE,
            show_heading=show_heading,
        )

        # Parágrafos argumentativos
        if discussao_text:
            paragrafos = [p.strip() for p in discussao_text.split('\n\n') if p.strip()]
            for paragrafo in paragrafos:
                p = DiscussaoSection.add_justified_paragraph(doc, paragrafo)
                p.paragraph_format.space_after = Pt(10)  # Maior espaçamento
