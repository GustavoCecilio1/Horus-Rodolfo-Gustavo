from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor, Inches

from utils.docx.headers_footers import (
    add_footer_all_pages,
    add_header_for_remaining_pages,
)


def test_add_header_keeps_remaining_pages_header_empty():
    document = Document()

    add_header_for_remaining_pages(document)

    section = document.sections[0]
    assert section.different_first_page_header_footer is True

    header_paragraphs = section.header.paragraphs
    assert header_paragraphs
    header = header_paragraphs[0]
    assert header.alignment == WD_ALIGN_PARAGRAPH.CENTER
    assert header.text.strip() == ''
    assert len(header.runs) == 0


def test_add_header_removes_title_from_remaining_pages():
    document = Document()

    add_header_for_remaining_pages(document)

    header = document.sections[0].header
    combined_text = '\n'.join(p.text for p in header.paragraphs)
    assert 'LAUDO MÉDICO PERICIAL' not in combined_text.upper()


def test_add_header_cleans_all_paragraphs_in_header():
    document = Document()

    header = document.sections[0].header
    first_paragraph = header.paragraphs[0]
    first_paragraph.text = 'LAUDO MÉDICO PERICIAL'
    second_paragraph = header.add_paragraph('LAUDO MÉDICO PERICIAL')

    add_header_for_remaining_pages(document)

    header_after = document.sections[0].header
    texts = [p.text.strip() for p in header_after.paragraphs]

    assert all(text == '' for text in texts), f"Cabeçalho deve ficar vazio, mas obteve: {texts!r}"
    assert all(len(p.runs) == 0 for p in header_after.paragraphs), "Parágrafos do cabeçalho não devem conter runs após limpeza"


def test_add_header_cleans_multiple_sections():
    document = Document()

    # Criar segunda seção simulando documentos com quebra de sessão
    document.add_section()

    for section in document.sections:
        header = section.header
        header.paragraphs[0].text = 'LAUDO MÉDICO PERICIAL'
        header.add_paragraph('LAUDO MÉDICO PERICIAL')

    add_header_for_remaining_pages(document)

    for index, section in enumerate(document.sections):
        header = section.header
        combined_text = '\n'.join(p.text for p in header.paragraphs)
        assert 'LAUDO MÉDICO PERICIAL' not in combined_text.upper(), f"Texto residual encontrado na seção {index + 1}: {combined_text!r}"
        assert all(len(p.runs) == 0 for p in header.paragraphs), f"Runs residuais encontrados na seção {index + 1}"


def test_add_header_logs_cleanup_when_enabled(caplog):
    document = Document()
    header = document.sections[0].header
    header.paragraphs[0].text = 'LAUDO MÉDICO PERICIAL'

    with caplog.at_level('INFO', logger='utils.docx.headers_footers'):
        add_header_for_remaining_pages(document, enable_cleanup_logging=True)

    assert any('Conteúdo de header removido' in message for message in caplog.messages), caplog.messages


def test_add_header_removes_tables_and_text_from_header():
    document = Document()

    header = document.sections[0].header
    table = header.add_table(rows=1, cols=1, width=Inches(6))
    table.rows[0].cells[0].text = 'LAUDO MÉDICO PERICIAL'

    add_header_for_remaining_pages(document)

    header_after = document.sections[0].header
    combined_text = '\n'.join(p.text for p in header_after.paragraphs)

    assert not header_after.tables, 'Cabeçalho não deve manter tabelas após limpeza'
    assert 'LAUDO MÉDICO PERICIAL' not in combined_text.upper(), f"Texto residual encontrado após limpeza: {combined_text!r}"


def test_add_header_also_clears_first_page_header():
    document = Document()

    first_header = document.sections[0].first_page_header
    first_header.paragraphs[0].text = 'LAUDO MÉDICO PERICIAL'

    add_header_for_remaining_pages(document)

    cleaned_texts = [p.text.strip() for p in document.sections[0].first_page_header.paragraphs]

    assert all(text == '' for text in cleaned_texts), f"Primeira página deve permanecer sem texto após limpeza: {cleaned_texts!r}"


def test_add_footer_creates_empty_footer_with_border():
    """Rodapé deve estar vazio (sem placeholders) mas com borda superior.

    Atualizado 29/10/2025 - Correção Bloqueador #1:
    - Comportamento antigo (INCORRETO): placeholders [PERITO 1], [PERITO 2]
    - Comportamento novo (CORRETO): rodapé vazio, apenas linha design (padrão Ártemis)
    """
    document = Document()

    add_footer_all_pages(document)

    section = document.sections[0]
    footer_paragraphs = section.footer.paragraphs
    assert len(footer_paragraphs) >= 1, "Rodapé deve ter pelo menos 1 parágrafo (para borda)"

    # Validar que rodapé está vazio (sem placeholders)
    text = '\n'.join(p.text for p in footer_paragraphs).strip()
    assert len(text) < 10, f"Rodapé deve estar vazio, mas contém: '{text}'"
    assert '[PERITO' not in text, "Rodapé não deve conter placeholders"

    # Validar que borda superior existe (linha design)
    border_paragraph = footer_paragraphs[0]
    pPr = border_paragraph._element.get_or_add_pPr()
    pBdr = pPr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pBdr')
    assert pBdr is not None, "Rodapé deve ter elemento de borda"


