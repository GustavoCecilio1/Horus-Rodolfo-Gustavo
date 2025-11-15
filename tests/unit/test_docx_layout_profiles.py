from pathlib import Path
import random

import pytest
from docx import Document
from docx.shared import RGBColor

from utils.docx.layouts import (
    DEFAULT_LAYOUT_KEY,
    LAYOUT_PROFILES,
    METALLIC_BLUE_RGB,
)
from utils.docx_formatter import LaudoDocxFormatter


def _minimal_laudo_text() -> str:
    return (
        "1. INTRODUÇÃO\n\nResumo inicial.\n\n"
        "2. METODOLOGIA\n\nMetodologia aplicada.\n\n"
        "3. HISTÓRICO\n\nLinha do tempo do paciente.\n\n"
        "4. EXAME FÍSICO ATUAL\n\nDados objetivos.\n\n"
        "5. DISCUSSÃO\n\nDiscussão técnica.\n\n"
        "6. QUESITOS\n\nQuesitos respondidos.\n\n"
        "7. CONCLUSÃO\n\nConclusão final.\n\n"
        "8. REFERÊNCIAS\n\nReferência A."
    )


@pytest.mark.unit
def test_formatter_uses_classic_layout_by_default(tmp_path: Path):
    formatter = LaudoDocxFormatter()
    output_path = tmp_path / "laudo_classic.docx"

    formatter.format_laudo(_minimal_laudo_text(), output_path)

    assert formatter.active_layout == DEFAULT_LAYOUT_KEY

    document = Document(output_path)
    heading_color = document.styles['Heading 1'].font.color.rgb
    expected_color = RGBColor(*LAYOUT_PROFILES[DEFAULT_LAYOUT_KEY].heading_color_rgb)
    assert heading_color == expected_color


@pytest.mark.unit
def test_formatter_applies_modern_layout_with_metallic_blue(tmp_path: Path):
    formatter = LaudoDocxFormatter()
    output_path = tmp_path / "laudo_modern.docx"

    formatter.format_laudo(
        _minimal_laudo_text(),
        output_path,
        layout_variant='modern',
    )

    assert formatter.active_layout == 'modern'

    document = Document(output_path)
    heading_color = document.styles['Heading 1'].font.color.rgb
    assert heading_color == RGBColor(*METALLIC_BLUE_RGB)


@pytest.mark.unit
def test_formatter_randomizes_layout_when_requested(tmp_path: Path):
    rng = random.Random(0)
    formatter = LaudoDocxFormatter(rng=rng)
    output_path = tmp_path / "laudo_random.docx"

    formatter.format_laudo(
        _minimal_laudo_text(),
        output_path,
        randomize_layout=True,
    )

    assert formatter.active_layout in LAYOUT_PROFILES
    assert formatter.active_layout == 'modern'


@pytest.mark.unit
def test_section_headings_rendered_by_default(tmp_path: Path):
    formatter = LaudoDocxFormatter()
    output_path = tmp_path / "laudo_with_headings.docx"

    formatter.format_laudo(_minimal_laudo_text(), output_path)

    document = Document(output_path)
    heading_paragraphs = [
        p for p in document.paragraphs if getattr(p.style, 'name', '').startswith('Heading')
    ]

    assert any('INTRODUÇÃO' in p.text.upper() for p in heading_paragraphs)
    assert any('METODOLOGIA' in p.text.upper() for p in heading_paragraphs)


@pytest.mark.unit
def test_section_headings_can_be_disabled(tmp_path: Path):
    formatter = LaudoDocxFormatter()
    output_path = tmp_path / "laudo_without_headings.docx"

    formatter.format_laudo(
        _minimal_laudo_text(),
        output_path,
        show_section_headings=False,
    )

    document = Document(output_path)
    heading_texts = [p.text.strip().upper() for p in document.paragraphs if p.text.strip()]

    assert not any(text.startswith('1. INTRODUÇÃO') for text in heading_texts)

