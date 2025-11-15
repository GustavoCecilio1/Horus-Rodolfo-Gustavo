from docx import Document
from docx.shared import Inches

from utils.docx.sections.metodologia import MetodologiaSection
from utils.docx.sections.historico import HistoricoSection


def _collect_texts(document: Document) -> list[str]:
    return [
        paragraph.text.strip()
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]


def test_metodologia_format_remove_internal_heading_and_preserve_circle_indent():
    doc = Document()

    metodologia_text = (
        "2. METODOLOGIA\n\n"
        "Para a elaboração deste parecer técnico foram utilizados os seguintes procedimentos:\n\n"
        "1. Anamnese dirigida com coleta de informações sobre o acidente e suas consequências\n"
        "○ Carta de Concessão do INSS\n"
        "○ Extrato Previdenciário (CNIS)\n"
    )

    MetodologiaSection.format(doc, metodologia_text)

    texts = _collect_texts(doc)

    assert "2. METODOLOGIA" not in [text for text in texts if text == "2. METODOLOGIA"], (
        "Título interno da metodologia não deve ser renderizado como parágrafo separado"
    )

    circle_paragraph = next(
        paragraph
        for paragraph in doc.paragraphs
        if "○" in paragraph.text
    )

    assert circle_paragraph.paragraph_format.left_indent == Inches(0.5)


def test_historico_format_italicizes_validation_paragraph_and_avoids_duplicate_heading():
    doc = Document()

    historico_text = (
        "3. HISTÓRICO\n\n"
        "O periciando exercia a função de serviços gerais e sofreu acidente em 10/02/2004.\n\n"
        "A documentação médica apresentada confirma o diagnóstico de fratura da diáfise do fêmur (CID S72.3).\n\n"
        "Atualmente, mantém limitações funcionais moderadas."
    )

    HistoricoSection.format(doc, historico_text)

    texts = _collect_texts(doc)

    assert texts.count("3. HISTÓRICO") == 1, (
        "Título de Histórico deve ser renderizado apenas uma vez"
    )

    validation_paragraph = next(
        paragraph
        for paragraph in doc.paragraphs
        if "documentação médica" in paragraph.text.lower()
    )

    assert all(
        run.font.italic for run in validation_paragraph.runs if run.text.strip()
    ), "Parágrafo de validação documental deve ser itálico"

