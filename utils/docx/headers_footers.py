"""Componentes relacionados a cabeçalhos e rodapés do DOCX."""

import logging

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


logger = logging.getLogger(__name__)


def _create_top_border(paragraph) -> None:
    pPr = paragraph._element.get_or_add_pPr()
    pBdr = pPr.find(qn('w:pBdr'))
    if pBdr is None:
        pBdr = OxmlElement('w:pBdr')
        pPr.append(pBdr)

    top = OxmlElement('w:top')
    top.set(qn('w:val'), 'single')
    top.set(qn('w:sz'), '6')
    top.set(qn('w:color'), '000000')

    # Remove borda superior existente para evitar duplicidade
    existing_top = pBdr.find(qn('w:top'))
    if existing_top is not None:
        pBdr.remove(existing_top)
    pBdr.append(top)


def _format_footer_text(paragraph) -> None:
    """Mantém rodapé vazio (sem placeholders) conforme padrão Ártemis.

    Correção Bloqueador #1 (29/10/2025):
    - Modelo Ártemis: rodapé vazio, apenas linha design
    - Removido: placeholders [PERITO 1], [PERITO 2], CRM genéricos
    - Mantém: espaçamento e alinhamento para compatibilidade
    """
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)

    # REMOVIDO: placeholders de perito (não conforme padrão Ártemis)
    # Rodapé permanece vazio, apenas com borda superior


def add_footer_all_pages(document: Document) -> None:
    """Adiciona rodapé profissional em todas as seções do documento."""

    for section in document.sections:
        footer = section.footer
        footer.is_linked_to_previous = False

        # Garante parágrafo para receber borda
        border_paragraph = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        border_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _create_top_border(border_paragraph)

        text_paragraph = footer.add_paragraph()
        _format_footer_text(text_paragraph)


def _reset_header_container(
    container,
    *,
    log_enabled: bool,
    container_label: str,
) -> None:
    """Remove conteúdo residual e cria parágrafo vazio centralizado."""

    container.is_linked_to_previous = False

    header_element = container._element
    existing_children = list(header_element)
    if log_enabled and existing_children:
        logger.info(
            "Conteúdo de %s removido (%d elementos).",
            container_label,
            len(existing_children),
        )

    for child in existing_children:
        header_element.remove(child)

    clean_paragraph = container.add_paragraph()
    clean_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clean_paragraph.paragraph_format.space_before = Pt(0)
    clean_paragraph.paragraph_format.space_after = Pt(0)


def add_header_for_remaining_pages(
    document: Document,
    *,
    enable_cleanup_logging: bool = False,
) -> None:
    """Configura cabeçalho para páginas após a capa."""

    for section in document.sections:
        section.different_first_page_header_footer = True
        _reset_header_container(
            section.header,
            log_enabled=enable_cleanup_logging,
            container_label='header',
        )
        _reset_header_container(
            section.first_page_header,
            log_enabled=enable_cleanup_logging,
            container_label='first_page_header',
        )

