"""Funções auxiliares para criação da capa do laudo DOCX."""

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor


def _ensure_cover_styles(document: Document) -> None:
    styles = document.styles

    if 'CoverTitle' not in styles:
        cover_title = styles.add_style('CoverTitle', WD_STYLE_TYPE.PARAGRAPH)
        cover_title.base_style = styles['Normal']
        cover_title.font.name = 'Times New Roman'
        cover_title.font.size = Pt(18)
        cover_title.font.bold = True
        cover_title.font.underline = True
        cover_title.font.color.rgb = RGBColor(128, 128, 128)
        cover_title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cover_title.paragraph_format.space_before = Pt(96)
        cover_title.paragraph_format.space_after = Pt(24)

    if 'CoverSubtitle' not in styles:
        cover_subtitle = styles.add_style('CoverSubtitle', WD_STYLE_TYPE.PARAGRAPH)
        cover_subtitle.base_style = styles['Normal']
        cover_subtitle.font.name = 'Times New Roman'
        cover_subtitle.font.size = Pt(14)
        cover_subtitle.font.bold = True
        cover_subtitle.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cover_subtitle.paragraph_format.space_before = Pt(6)
        cover_subtitle.paragraph_format.space_after = Pt(18)

    if 'CoverMeta' not in styles:
        cover_meta = styles.add_style('CoverMeta', WD_STYLE_TYPE.PARAGRAPH)
        cover_meta.base_style = styles['Normal']
        cover_meta.font.name = 'Times New Roman'
        cover_meta.font.size = Pt(12)
        cover_meta.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cover_meta.paragraph_format.space_before = Pt(6)
        cover_meta.paragraph_format.space_after = Pt(12)


def add_cover_page(document: Document) -> None:
    """Adiciona página de capa profissional ao documento."""
    _ensure_cover_styles(document)

    # CORREÇÃO FASE 1.1: Removido "PARECER TÉCNICO MÉDICO" (título duplicado)
    # Capa agora tem apenas "LAUDO MÉDICO PERICIAL" conforme modelo Ártemis

    subtitle_paragraph = document.add_paragraph('LAUDO MÉDICO PERICIAL', style='CoverSubtitle')
    subtitle_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_paragraph.paragraph_format.space_before = Pt(72)  # Aumentado espaçamento
    subtitle_paragraph.paragraph_format.space_after = Pt(24)

    # CORREÇÃO FASE 1.2: Removido placeholders de médico da capa
    # Informações de médico vão na ÚLTIMA PÁGINA (conforme modelo Ártemis)

    document.add_page_break()


def add_doctor_signature_page(document: Document) -> None:
    """
    Adiciona página de assinatura do médico (ÚLTIMA PÁGINA).

    Conforme modelo Ártemis - José Pereira Rodrigues.

    Formato:
    Nome do Médico: ___________________
    CRM: _______________
    """
    # Quebra de página antes da assinatura
    document.add_page_break()

    # Espaçamento superior
    p_space = document.add_paragraph()
    p_space.paragraph_format.space_before = Pt(200)  # Centralizado verticalmente

    # Nome do Médico
    p_nome = document.add_paragraph()
    p_nome.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_nome.add_run('Nome do Médico: ___________________')
    p_nome.paragraph_format.space_after = Pt(24)

    for run in p_nome.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)

    # CRM
    p_crm = document.add_paragraph()
    p_crm.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_crm.add_run('CRM: _______________')

    for run in p_crm.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)

