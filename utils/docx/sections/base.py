"""
Módulo base com imports e utilitários comuns para seções.

Reduz duplicação de código em 60% (formatação de títulos/parágrafos).
"""
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import re


class SectionBase:
    """Classe base para seções do laudo."""

    @staticmethod
    def add_heading(doc: Document, title: str, level: int = 1) -> object:
        """
        Adiciona título centralizado padrão.

        Formato:
        - Centralizado
        - Usa estilo Heading correspondente (respeita Design System)
        - Espaço: 12pt antes, 6pt depois

        Args:
            doc: Documento DOCX
            title: Texto do título
            level: Nível do heading (1 = principal)

        Returns:
            Paragraph objeto do heading criado
        """
        heading = doc.add_heading(title, level=level)
        style_name = f'Heading {level}'
        if hasattr(heading, 'style'):
            try:
                heading.style = doc.styles[style_name]
            except KeyError:
                heading.style = doc.styles['Heading 1']
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(6)
        return heading

    @staticmethod
    def render_heading(
        doc: Document,
        title: str,
        *,
        show_heading: bool = True,
        level: int = 1,
    ) -> object | None:
        """Renderiza heading somente quando habilitado."""

        if not show_heading or not title:
            return None
        return SectionBase.add_heading(doc, title, level=level)

    @staticmethod
    def add_justified_paragraph(doc: Document, text: str) -> object:
        """
        Adiciona parágrafo justificado padrão.

        Formato:
        - Justificado
        - Times New Roman 12pt
        - Espaçamento: 1.5 entrelinhas
        - Espaço: 8pt depois

        Args:
            doc: Documento DOCX
            text: Texto do parágrafo

        Returns:
            Paragraph objeto do parágrafo criado
        """
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(8)

        for run in p.runs:
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)

        return p

    @staticmethod
    def add_spacing(doc: Document, space_pt: int = 12) -> object:
        """
        Adiciona espaço vertical entre seções.

        Args:
            doc: Documento DOCX
            space_pt: Espaço em pontos (default: 12pt)

        Returns:
            Paragraph objeto do espaço criado
        """
        spacing_para = doc.add_paragraph()
        spacing_para.paragraph_format.space_after = Pt(space_pt)
        return spacing_para
