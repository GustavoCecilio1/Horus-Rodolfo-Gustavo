import pytest

from utils.portuguese_professor import PortugueseProfessor


@pytest.mark.unit
def test_portuguese_professor_flags_placeholders_and_repetitions():
    texto = (
        "3. HISTÓRICO\n\n"
        "Em data não especificada no documento ocorreu o acidente.\n\n"
        "Pilates terapêutico foi realizado semanalmente.\n"
        "Pilates terapêutico foi realizado semanalmente.\n"
    )

    professor = PortugueseProfessor()
    relatorio = professor.analyze(texto)

    warnings = relatorio.get("warnings", [])
    assert any(
        "data nao especificada" in aviso.lower() or "data não especificada" in aviso.lower()
        for aviso in warnings
    )
    assert any("pilates terapêutico" in aviso.lower() for aviso in warnings)
