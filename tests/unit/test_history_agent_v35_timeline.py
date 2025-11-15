import pytest

from agents.history_agent_v3_5 import HistoryAgentV35
from agents.claude_extractor_agent import (
    MedicalData,
    PatientIdentification,
    AccidentInfo,
    MedicalDiagnosis,
    ChronologicalEvent,
    DocumentoMedico,
)


@pytest.mark.unit
def test_history_agent_v35_mentions_timeline_documents_with_professional():
    medical_data = MedicalData(
        identificacao=PatientIdentification(
            nome="RICARDO PEREIRA",
            sexo="M",
            idade_atual=48,
            profissao="Motorista industrial"
        ),
        acidente=AccidentInfo(
            data="data não especificada no documento",
            tipo="acidente ocupacional",
            circunstancias="queda de plataforma",
        ),
        diagnostico=MedicalDiagnosis(
            cid_principal="M54.5",
            sequelas=["Radiculopatia lombar"],
            descricao_diagnostico="Radiculopatia lombar com comprometimento L5"
        ),
        cronologia=[
            ChronologicalEvent(
                data="22/01/2024",
                evento="Avaliação pericial administrativa",
                fonte="Perito do INSS"
            ),
            ChronologicalEvent(
                data="28/02/2024",
                evento="Ressonância magnética lombar",
                fonte="Laudo de imagem"
            ),
        ],
        documentos_medicos=[
            DocumentoMedico(
                tipo="Laudo Médico Pericial",
                data="22/01/2024",
                profissional="Dr. Tiago Damázio CRM 4321",
                conteudo_resumido="Laudo sem assinatura reconhecida"
            ),
            DocumentoMedico(
                tipo="Relatório Fisioterapêutico",
                data="15/03/2024",
                profissional="Dra. Maria Souza CREFITO 12345",
                conteudo_resumido="Programa de pilates com estabilização lombar"
            ),
        ],
        tratamentos=[
            "Pilates clínico supervisionado",
            "Bloqueio facetário lombar",
        ],
        exames_complementares=[
            {
                "tipo": "Ressonância magnética lombar",
                "data": "28/02/2024",
                "resultado": "Protusão discal L4-L5 tocando raiz L5",
                "laudo": "Dr. Tiago Damázio CRM 4321"
            }
        ],
        limitacoes_funcionais=[
            "Dor lombar moderada aos esforços",
            "Dificuldade para permanecer em pé",
        ],
    )

    agent = HistoryAgentV35()
    result = agent.process(medical_data)

    assert result.success is True
    texto = result.data
    assert "data não especificada" not in texto
    assert "22/01/2024" in texto
    assert "Dr. Tiago Damázio" in texto
    assert "Dra. Maria Souza" in texto
    assert "pilates" in texto.lower()
