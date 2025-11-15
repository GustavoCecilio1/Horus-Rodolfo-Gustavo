"""Testes para validar rodapé vazio (sem placeholders) - Correção Bloqueador #1."""

from docx import Document

from utils.docx.headers_footers import add_footer_all_pages


def test_footer_has_no_placeholder_text():
    """Rodapé não deve conter placeholders [PERITO 1], [PERITO 2] visíveis.

    Baseado em: QA 29/10/2025 - Screenshot mostrou placeholders no rodapé.
    Modelo Ártemis: Rodapé vazio (apenas linha design).
    """
    document = Document()

    add_footer_all_pages(document)

    # Coletar todo texto do rodapé
    footer_text = '\n'.join(p.text for p in document.sections[0].footer.paragraphs)

    # Validar ausência de placeholders
    assert '[PERITO' not in footer_text, "Rodapé não deve conter placeholder [PERITO]"
    assert 'CRM XX' not in footer_text, "Rodapé não deve conter CRM genérico"
    assert 'CRM YY' not in footer_text, "Rodapé não deve conter CRM genérico"
    assert '[Especialidade]' not in footer_text, "Rodapé não deve conter placeholder [Especialidade]"


def test_footer_has_top_border_only():
    """Rodapé deve ter apenas borda superior (linha design), sem texto.

    Modelo Ártemis: Linha horizontal no topo do rodapé, sem informações de perito.
    """
    document = Document()

    add_footer_all_pages(document)

    section = document.sections[0]
    footer_paragraphs = section.footer.paragraphs

    # Deve ter pelo menos 1 parágrafo (para a borda)
    assert len(footer_paragraphs) >= 1, "Rodapé deve ter parágrafo com borda"

    # Primeiro parágrafo: borda superior presente
    border_paragraph = footer_paragraphs[0]
    pPr = border_paragraph._element.get_or_add_pPr()
    pBdr = pPr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pBdr')

    assert pBdr is not None, "Rodapé deve ter elemento de borda"

    top_border = pBdr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}top')
    assert top_border is not None, "Rodapé deve ter borda superior (linha design)"


def test_footer_text_is_empty_or_minimal():
    """Rodapé deve estar vazio ou ter texto mínimo (não placeholders longos).

    Aceita: vazio, espaços, quebras de linha
    Rejeita: textos longos com placeholders
    """
    document = Document()

    add_footer_all_pages(document)

    footer_text = '\n'.join(p.text for p in document.sections[0].footer.paragraphs).strip()

    # Texto vazio OU muito curto (sem placeholders descritivos)
    assert len(footer_text) < 10, f"Rodapé deve estar vazio, mas contém: '{footer_text[:50]}...'"
