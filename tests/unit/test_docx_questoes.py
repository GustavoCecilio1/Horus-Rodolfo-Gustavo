from docx import Document
from docx.enum.style import WD_STYLE_TYPE

from tests.fixtures.docx_samples import SAMPLE_QUESITOS_RAW
from utils.docx.sections import format_quesitos_section


def _get_heading_style(paragraph):
    style = paragraph.style
    while style and style.type != WD_STYLE_TYPE.PARAGRAPH:
        style = style.base_style
    return style.name if style else ''


def test_format_quesitos_section_renames_heading():
    document = Document()

    format_quesitos_section(document, SAMPLE_QUESITOS_RAW)

    assert document.paragraphs, 'Documento deve conter parágrafos após a formatação.'
    heading = document.paragraphs[0]
    assert heading.text == '6. QUESTÕES PERTINENTES'
    assert _get_heading_style(heading).startswith('Heading'), 'Parágrafo inicial deve ser heading.'


def test_format_quesitos_section_formats_question_and_answer_inline():
    document = Document()

    format_quesitos_section(document, SAMPLE_QUESITOS_RAW)

    body_paragraphs = [p for p in document.paragraphs if not p.text.startswith('6.')]
    assert body_paragraphs, 'Deve haver parágrafos com conteúdo de quesitos.'

    first_para = body_paragraphs[0]
    assert first_para.text.startswith('1. '), 'Pergunta deve iniciar com numeração simples.'
    assert 'QUESITO' not in first_para.text
    assert 'R:' not in first_para.text

    # Pergunta em negrito, resposta em formato normal
    question_bold = any(run.font.bold and '?' in run.text for run in first_para.runs)
    assert question_bold, 'Pergunta deve estar em negrito.'

    assert '? ' in first_para.text, 'Pergunta deve terminar com ponto de interrogação seguido de espaço.'
    resposta = first_para.text.split('? ', 1)[1].strip()
    assert resposta.startswith('Sim'), 'Resposta deve seguir imediatamente após a pergunta.'

