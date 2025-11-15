import pytest

from agents.introduction_agent import IntroductionAgent
from agents.claude_extractor_agent import (
    MedicalData,
    PatientIdentification,
    AccidentInfo,
    MedicalDiagnosis,
    ChronologicalEvent,
)


@pytest.mark.unit
def test_introduction_uses_first_valid_timeline_date_when_accident_placeholder():
    medical_data = MedicalData(
        identificacao=PatientIdentification(
            nome="RICARDO PEREIRA",
            sexo="M",
            idade_atual=48,
            idade_epoca_acidente=47,
            profissao="Motorista"
        ),
        acidente=AccidentInfo(
            data="data não especificada no documento",
            tipo="acidente ocupacional",
            local="Oficina da empresa"
        ),
        diagnostico=MedicalDiagnosis(
            cid_principal="M54.5",
            sequelas=["Lombalgia crônica"]
        ),
        cronologia=[
            ChronologicalEvent(
                data="22/01/2024",
                evento="Atendimento inicial com registro policial",
                fonte="Laudo pericial do INSS"
            ),
            ChronologicalEvent(
                data="30/01/2024",
                evento="Início de fisioterapia",
                fonte="Ficha de evolução"
            ),
        ],
    )

    agent = IntroductionAgent()
    result = agent.process(medical_data)

    assert result.success is True
    assert "ocorrido em 22/01/2024" in result.data
    assert "data não especificada" not in result.data
    assert not result.data.lstrip().startswith("1.")
    assert "1. INTRODUÇÃO" not in result.data
