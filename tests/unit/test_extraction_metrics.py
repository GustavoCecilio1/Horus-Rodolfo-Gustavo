import pytest

from agents.claude_extractor_agent import (
    AccidentInfo,
    ChronologicalEvent,
    MedicalData,
    MedicalDiagnosis,
    PatientIdentification,
)
from utils import document_loader  # noqa: F401 - garante registros compatíveis
from utils.extraction_metrics import calculate_completeness_detail


def build_sample_data(**overrides):
    base = {
        "identificacao": PatientIdentification(
            nome="JOSE PEREIRA",
            cpf=None,
            idade_atual=None,
            idade_epoca_acidente=None,
            profissao=None,
            sexo=None,
            data_nascimento=None,
        ),
        "acidente": AccidentInfo(
            data=None,
            tipo=None,
            local=None,
            circunstancias=None,
            boletim_ocorrencia=None,
        ),
        "diagnostico": MedicalDiagnosis(
            cid_principal=None,
            cid_secundarios=[],
            descricao_diagnostico=None,
            diagnosticos_texto=[],
            sequelas=[],
        ),
        "cronologia": [],
        "tratamentos": [],
        "exames_complementares": [],
        "limitacoes_funcionais": [],
        "contexto_profissional": None,
        "documentos_medicos": [],
        "metadata": {},
    }

    base.update(overrides)

    return MedicalData(**base)


def test_completeness_detail_marks_present_and_missing_fields():
    data = build_sample_data(
        identificacao=PatientIdentification(
            nome="JOSE PEREIRA",
            cpf="390.409.681-87",
            idade_atual=None,
            idade_epoca_acidente=None,
            profissao="Pedreiro",
            sexo="M",
            data_nascimento="14/08/1965",
        ),
        acidente=AccidentInfo(
            data="12/03/2024",
            tipo=None,
            local=None,
            circunstancias=None,
            boletim_ocorrencia=None,
        ),
        diagnostico=MedicalDiagnosis(
            cid_principal=None,
            cid_secundarios=[],
            descricao_diagnostico="Hérnia de disco lombar",
            diagnosticos_texto=["Hérnia de disco lombar"],
            sequelas=["Dor crônica"],
        ),
        cronologia=[
            ChronologicalEvent(
                data="12/03/2024",
                evento="Acidente de trabalho",
                fonte="questionario.pdf:1",
            )
        ],
        tratamentos=["Fisioterapia"],
        limitacoes_funcionais=[],
    )

    detail = calculate_completeness_detail(data)

    critical = detail["critical_fields"]

    assert critical["identificacao.nome"] is True
    assert critical["identificacao.cpf"] is True
    assert critical["identificacao.profissao"] is True
    assert critical["identificacao.sexo"] is True
    assert critical["acidente.data"] is True
    assert critical["acidente.tipo"] is False
    assert critical["diagnostico.cid_principal"] is False
    assert critical["cronologia"] is True
    assert critical["tratamentos"] is True
    assert critical["limitacoes_funcionais"] is False

    assert detail["present_count"] == 7
    assert detail["required_count"] == 11
    assert detail["missing_fields"] == [
        "acidente.tipo",
        "diagnostico.cid_principal",
        "limitacoes_funcionais",
        "identificacao.idade_atual",
    ]
    assert detail["percentage"] == pytest.approx(63.64, rel=1e-3)


def test_completeness_detail_reports_hundred_percent():
    data = build_sample_data(
        identificacao=PatientIdentification(
            nome="MARIA DA SILVA",
            cpf="123.456.789-00",
            idade_atual=48,
            idade_epoca_acidente=45,
            profissao="Costureira",
            sexo="F",
            data_nascimento="10/05/1977",
        ),
        acidente=AccidentInfo(
            data="02/04/2022",
            tipo="Acidente de trabalho",
            local="Construção civil",
            circunstancias="Queda de andaime",
            boletim_ocorrencia=None,
        ),
        diagnostico=MedicalDiagnosis(
            cid_principal="S72",
            cid_secundarios=["M51"],
            descricao_diagnostico="Fratura do fêmur",
            diagnosticos_texto=["Fratura do fêmur"],
            sequelas=["Redução da mobilidade"],
        ),
        cronologia=[
            ChronologicalEvent(
                data="02/04/2022",
                evento="Acidente laboral",
                fonte="questionario.pdf:1",
            )
        ],
        tratamentos=["Cirurgia", "Fisioterapia"],
        limitacoes_funcionais=["Dificuldade para caminhar"],
    )

    detail = calculate_completeness_detail(data)

    assert detail["present_count"] == detail["required_count"] == 11
    assert detail["missing_fields"] == []
    assert detail["percentage"] == pytest.approx(100.0, rel=1e-3)

