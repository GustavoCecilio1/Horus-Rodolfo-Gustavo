import pytest

from agents.claude_extractor_agent import (
    MedicalData,
    PatientIdentification,
    AccidentInfo,
    MedicalDiagnosis,
    ChronologicalEvent,
    DocumentoMedico,
)
from utils import timeline
from utils.text_sanitization import sort_key_date


@pytest.mark.unit
def test_build_event_timeline_orders_and_deduplicates_entries():
    medical_data = MedicalData(
        identificacao=PatientIdentification(nome="RICARDO", sexo="M"),
        acidente=AccidentInfo(data="data não especificada no documento"),
        diagnostico=MedicalDiagnosis(cid_principal="M54.5"),
        cronologia=[
            ChronologicalEvent(data="05/01/2024", evento="Atestado – repouso clínico", fonte="Dr. João CRM 1234"),
            ChronologicalEvent(data="22/01/2024", evento="Laudo pericial sem assinatura reconhecida", fonte="INSS"),
        ],
        documentos_medicos=[
            DocumentoMedico(
                tipo="Relatório de Fisioterapia",
                data="15/02/2024",
                profissional="Dra. Maria CRM 5678",
                conteudo_resumido="Sessões de pilates terapêutico"
            ),
            DocumentoMedico(
                tipo="Relatório de Fisioterapia",
                data="15/02/2024",
                profissional="Dra. Maria CRM 5678",
                conteudo_resumido="Sessões de pilates terapêutico"
            ),
        ],
        exames_complementares=[
            {
                "tipo": "Ressonância magnética lombar",
                "data": "28/02/2024",
                "resultado": "Protusão discal L4-L5 tocando raiz L5",
                "laudo": "Dr. Tiago Damázio CRM 4321"
            }
        ],
    )

    events = timeline.build_event_timeline(medical_data)

    assert [event["data"] for event in events] == sorted(
        (event["data"] for event in events), key=sort_key_date
    )
    pilates_events = [event for event in events if "pilates terapêutico" in event["descricao"].lower()]
    assert len(pilates_events) == 1
    first_event = events[0]
    assert first_event["data"] == "05/01/2024"
    assert "atestado" in first_event["descricao"].lower()
    rm_event = next(event for event in events if "ressonância magnética" in event["descricao"].lower())
    assert "dr. tiago" in rm_event.get("profissional", "").lower()
