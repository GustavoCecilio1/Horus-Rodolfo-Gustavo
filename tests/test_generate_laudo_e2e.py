import pytest
from pathlib import Path
import os
from generate_laudo_v3 import generate_laudo_v3

@pytest.fixture
def golden_file_path():
    return Path("/Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/tests/fixtures/golden_laudo_deoclecio.txt")

@pytest.fixture
def input_pdf_path():
    return Path("/Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/data/input/_doc_cases/Deoclecio.pdf")

def test_generate_laudo_end_to_end(input_pdf_path, golden_file_path):
    # Generate the report and get the result dictionary
    result = generate_laudo_v3(pdf_path=input_pdf_path, generate_docx=False, auto_quesitos=False, minimal_output=True)

    # Check if the generation was successful and get the content
    assert result['success'] is True
    generated_content = result['laudo_text']

    # Compare the generated report with the golden file
    with open(golden_file_path, 'r', encoding='utf-8') as f:
        golden_content = f.read()

    # Normalize line endings and strip whitespace to avoid minor diffs
    assert generated_content.replace('\r\n', '\n').strip() == golden_content.replace('\r\n', '\n').strip()
