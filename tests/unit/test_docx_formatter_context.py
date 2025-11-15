from pathlib import Path

import pytest
from docx import Document

from utils.docx_formatter import LaudoDocxFormatter


@pytest.mark.unit
def test_formatter_prefers_context_history_over_parsed_txt(tmp_path: Path):
    formatter = LaudoDocxFormatter()

    laudo_text = """1. INTRODUÇÃO\n\nTexto introdutório.\n\n3. HISTÓRICO\n\nHistórico incorreto gerado por fallback.\n\n4. EXAME FÍSICO ATUAL\n\nTexto do exame."""

    context = {
        "sections": {
            "introducao": "1. INTRODUÇÃO\n\nIntrodução corrigida.",
            "historico": "3. HISTÓRICO\n\nLinha do tempo estruturada com dados corretos.",
            "exame_fisico": "4. EXAME FÍSICO ATUAL\n\nTexto do exame.",
        }
    }

    output_path = tmp_path / "laudo.docx"
    formatter.format_laudo(laudo_text, output_path, context=context)

    doc = Document(output_path)
    full_text = "\n".join(paragraph.text for paragraph in doc.paragraphs)

    assert "Linha do tempo estruturada" in full_text
    assert "Histórico incorreto" not in full_text
