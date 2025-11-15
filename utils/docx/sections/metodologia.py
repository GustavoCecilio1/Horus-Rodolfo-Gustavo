"""
Módulo de formatação: 2. METODOLOGIA UTILIZADA

Estrutura (conforme modelo Deoclecio):
- Parágrafo introdutório
- Lista numerada (1, 2, 3...) com subitens (○)

Redução: 138 linhas (original) → 40 linhas (modularizado) = -71%
"""
from docx.shared import Pt, Inches
from .base import SectionBase
import re


class MetodologiaSection(SectionBase):
    """Formatação da seção 2. METODOLOGIA UTILIZADA."""

    TITLE = '2. METODOLOGIA UTILIZADA'

    @staticmethod
    def _strip_internal_title(text: str) -> str:
        if not text:
            return ""

        lines = text.splitlines()

        # Remover linhas vazias iniciais
        while lines and not lines[0].strip():
            lines.pop(0)

        if lines and re.match(r'^\s*\d+\.\s*METODOLOGIA(?:\s+UTILIZADA)?\s*$', lines[0], re.IGNORECASE):
            lines.pop(0)
        elif lines and re.match(r'^\s*METODOLOGIA(?:\s+UTILIZADA)?\s*$', lines[0], re.IGNORECASE):
            lines.pop(0)

        return "\n".join(lines).strip('\n')

    @staticmethod
    def extract(laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção METODOLOGIA.

        Args:
            laudo_text: Texto completo do laudo TXT

        Returns:
            Conteúdo da seção (string vazia se não encontrado)
        """
        # Padrão: aceita "METODOLOGIA" ou "METODOLOGIA UTILIZADA"
        pattern = r'\s*2\.\s*METODOLOGIA(?:\s+UTILIZADA)?\s*\n(.*?)(?=\n\s*3\.|$)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'\s*METODOLOGIA(?:\s+UTILIZADA)?\s*\n(.*?)(?=\n\s*3\.|\Z)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    @staticmethod
    def format(
        doc,
        metodo_text: str,
        *,
        show_heading: bool = True,
    ):
        """
        Formata seção 2. METODOLOGIA UTILIZADA.

        SIMPLIFICADO: Preserva listas numeradas e bullets originais.

        Args:
            doc: Documento DOCX
            metodo_text: Texto da metodologia
        """
        # Espaço antes + Título
        MetodologiaSection.add_spacing(doc, 12)
        MetodologiaSection.render_heading(
            doc,
            MetodologiaSection.TITLE,
            show_heading=show_heading,
        )

        # Processar linhas preservando estrutura
        if metodo_text:
            metodo_text = MetodologiaSection._strip_internal_title(metodo_text)
            linhas = metodo_text.split('\n')

            for linha in linhas:
                linha_strip = linha.strip()

                if not linha_strip:
                    continue

                # Item numerado (1. 2. 3...)
                if re.match(r'^\d+\.', linha_strip):
                    p = doc.add_paragraph(linha_strip)
                    p.paragraph_format.line_spacing = 1.5
                    p.paragraph_format.space_after = Pt(6)

                # Sub-bullet (○)
                elif linha_strip.startswith('○'):
                    p = doc.add_paragraph(linha_strip)
                    p.paragraph_format.left_indent = Inches(0.5)
                    p.paragraph_format.space_after = Pt(3)

                # Parágrafo normal
                else:
                    MetodologiaSection.add_justified_paragraph(doc, linha_strip)
