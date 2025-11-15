from docx import Document

from tests.fixtures.docx_samples import SAMPLE_EXAME_RAW
from utils.docx.sections import format_physical_exam_section


def test_format_physical_exam_section_uses_simple_bullets():
    document = Document()

    format_physical_exam_section(document, SAMPLE_EXAME_RAW)

    paragraphs = document.paragraphs
    assert paragraphs, 'Seção de exame deve gerar parágrafos.'

    for para in paragraphs:
        texto = para.text.strip()
        assert texto.startswith('● '), 'Todos os itens devem usar bullet simples ●.'
        assert '◦' not in texto, 'Sub-bullets não são permitidas.'


def test_format_physical_exam_section_preserves_descriptions():
    document = Document()

    format_physical_exam_section(document, SAMPLE_EXAME_RAW)

    full_text = '\n'.join(p.text for p in document.paragraphs)
    assert 'Cicatriz hipertrófica' in full_text
    assert 'Força Muscular' in full_text


