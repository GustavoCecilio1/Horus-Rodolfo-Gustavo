from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

from utils.docx.cover import add_cover_page


def test_add_cover_page_creates_centered_title():
    document = Document()

    add_cover_page(document)

    paragraphs = [p for p in document.paragraphs if p.text.strip()]
    assert paragraphs, "A capa deve possuir texto definido"

    title_paragraph = paragraphs[0]
    assert title_paragraph.text == 'PARECER TÉCNICO MÉDICO'
    assert title_paragraph.alignment == WD_ALIGN_PARAGRAPH.CENTER

    run = title_paragraph.runs[0]
    assert run.font.bold is True
    assert run.font.underline is True
    assert run.font.size == Pt(18)
    assert run.font.color.rgb == RGBColor(128, 128, 128)


def test_add_cover_page_includes_medical_placeholders():
    document = Document()

    add_cover_page(document)

    full_text = '\n'.join(p.text for p in document.paragraphs)
    assert 'Médicos Responsáveis:' in full_text
    assert '[NOME DO PERITO MÉDICO]' in full_text
    assert 'CRM: [NÚMERO]/[UF]' in full_text


def test_add_cover_page_adds_page_break():
    document = Document()

    add_cover_page(document)

    last_paragraph = document.paragraphs[-1]
    assert 'w:br' in last_paragraph._element.xml


def test_cover_page_has_no_consecutive_blank_paragraphs():
    document = Document()

    add_cover_page(document)

    texts = [p.text for p in document.paragraphs[:-1]]  # desconsidera parágrafo com quebra
    blank_sequences = [i for i, txt in enumerate(texts) if not txt.strip()]
    assert not blank_sequences, "A capa não deve depender de parágrafos vazios para espaçamento"


def test_cover_page_uses_custom_styles_for_spacing():
    document = Document()

    add_cover_page(document)

    paragraphs = [p for p in document.paragraphs if p.text.strip()]
    assert paragraphs, "Capa precisa conter elementos textuais"

    title_para = paragraphs[0]
    assert title_para.style is not None
    assert title_para.style.name == 'CoverTitle'
    space_before = title_para.paragraph_format.space_before
    space_after = title_para.paragraph_format.space_after
    assert space_before is not None and 60 <= space_before.pt <= 90
    assert space_after is not None and 18 <= space_after.pt <= 30

    placeholders_para = next((p for p in paragraphs if 'Médicos Responsáveis' in p.text), None)
    assert placeholders_para is not None
    assert placeholders_para.style is not None
    assert placeholders_para.style.name == 'CoverMeta'
    meta_space_before = placeholders_para.paragraph_format.space_before
    assert meta_space_before is not None and 10 <= meta_space_before.pt <= 18

