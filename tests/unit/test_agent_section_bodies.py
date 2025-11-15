import pytest

from agents.introduction_agent import IntroductionAgent
from agents.methodology_agent import MethodologyAgent
from agents.history_agent_v3_5 import HistoryAgentV35
from agents.physical_exam_agent import PhysicalExamAgent
from agents.technical_discussion_agent_v2 import TechnicalDiscussionAgentV2
from agents.references_agent import ReferencesAgent
from agents.conclusion_agent import ConclusionAgent
from agents.questionnaire_agent import QuestionnaireAgent
from agents.claude_extractor_agent import (
    MedicalData,
    PatientIdentification,
    AccidentInfo,
    MedicalDiagnosis,
)


class _DummyAnthropicMessage:
    def __init__(self, text: str) -> None:
        self.content = [type("Block", (), {"text": text})()]
        self.usage = type("Usage", (), {"input_tokens": 0, "output_tokens": 0})()


@pytest.fixture(autouse=True)
def _ensure_api_key(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("CLAUDE_MODEL", "claude-3-5-sonnet-latest")


@pytest.fixture
def minimal_medical_data():
    data = MedicalData()
    data.identificacao = PatientIdentification(
        nome="FULANO TESTE",
        sexo="M",
        idade_atual=40,
        idade_epoca_acidente=38,
        profissao="Pedreiro",
    )
    data.acidente = AccidentInfo(
        data="10/02/2022",
        tipo="acidente de trabalho",
        local="canteiro de obras",
    )
    data.diagnostico = MedicalDiagnosis(
        cid_principal="S82.2",
        descricao_diagnostico="Fratura de tíbia consolidada",
        sequelas=["Limitação de movimento do joelho direito"],
    )
    data.tratamentos = ["Cirurgia com fixação interna"]
    data.limitacoes_funcionais = ["Dor aos esforços prolongados"]
    return data


def _stub_llm(monkeypatch, agent, text: str):
    monkeypatch.setattr(
        agent.client.messages,
        "create",
        lambda *args, **kwargs: _DummyAnthropicMessage(text),
    )


class TestAgentesNaoDevemGerarTitulos:
    def test_introduction_agent_body_without_heading(self, minimal_medical_data):
        agent = IntroductionAgent()
        result = agent.process(minimal_medical_data)
        assert result.success
        assert not result.data.lstrip().startswith("1.")

    def test_history_agent_body_without_heading(self, minimal_medical_data):
        agent = HistoryAgentV35()
        result = agent.process(minimal_medical_data)
        assert result.success
        assert not result.data.lstrip().startswith("3.")

    def test_methodology_agent_body_without_heading(self, monkeypatch, minimal_medical_data):
        agent = MethodologyAgent()
        _stub_llm(monkeypatch, agent, "Para a elaboração deste parecer foram utilizados procedimentos estruturados.")
        result = agent.process(minimal_medical_data)
        assert result.success
        text = result.data.strip()
        assert not text.startswith("2.")
        assert "2. METODOLOGIA" not in text

    def test_physical_exam_agent_body_without_heading(self, monkeypatch, minimal_medical_data):
        agent = PhysicalExamAgent()
        _stub_llm(monkeypatch, agent, "● Estado Geral: Paciente em bom estado geral.")
        result = agent.process(minimal_medical_data)
        assert result.success
        assert not result.data.lstrip().startswith("4.")

    def test_discussion_agent_body_without_heading(self, monkeypatch, minimal_medical_data):
        agent = TechnicalDiscussionAgentV2()
        _stub_llm(monkeypatch, agent, "Discussão técnica estruturada.")
        result = agent.process(minimal_medical_data)
        assert result.success
        assert not result.data.lstrip().startswith("5.")

    def test_references_agent_body_without_heading(self):
        agent = ReferencesAgent()
        result = agent.process(None)
        assert result.success
        assert not result.data.lstrip().startswith("8.")

    def test_conclusion_agent_requires_external_heading(self, minimal_medical_data):
        agent = ConclusionAgent()
        result = agent.process({"medical_data": minimal_medical_data, "exame_text": "Exame", "discussao_text": "Discussão"})
        assert result.success
        text = result.data.strip()
        assert not text.startswith("7.")
        assert "7. CONCLUSÃO" not in text

    def test_questionnaire_agent_body_without_heading(self, monkeypatch, minimal_medical_data):
        agent = QuestionnaireAgent()
        _stub_llm(monkeypatch, agent, "1. Pergunta? Sim. Fundamentação." )
        result = agent.process({
            "medical_data": minimal_medical_data,
            "laudo_sections": {
                "historico": "Narrativa histórica.",
                "exame_fisico": "Exame físico descrito.",
                "discussao": "Discussão técnica consolidada.",
            },
        })
        assert result.success
        text = result.data.strip()
        assert not text.startswith("6.")
        assert "6. QUESTÕES PERTINENTES" not in text


def test_assemble_sections_adds_titles_once():
    from generate_laudo_v3 import assemble_section_block

    headings = [
        ("introducao", "1. INTRODUÇÃO"),
        ("metodologia", "2. METODOLOGIA"),
        ("historico", "3. HISTÓRICO"),
    ]
    sections = {
        "introducao": "Texto de introdução.",
        "metodologia": "Texto de metodologia.",
        "historico": "Texto de histórico.",
    }

    laudo = assemble_section_block(headings, sections)

    for _, title in headings:
        assert laudo.count(title) == 1, f"Título {title} deve aparecer apenas uma vez"
    assert laudo.strip().startswith("1. INTRODUÇÃO")
    assert "2. METODOLOGIA" in laudo
    assert "3. HISTÓRICO" in laudo


class TestIntroducaoContexto:
    def test_introduction_agent_respects_context(self, minimal_medical_data):
        minimal_medical_data.identificacao.sexo = "F"
        agent = IntroductionAgent()
        context = {
            "pronome_tratamento": "Sra.",
            "artigo_definido": "A",
            "artigo_definido_lower": "a",
            "profissao_resolvida": "professora"
        }
        result = agent.process({"medical_data": minimal_medical_data, "context": context})
        assert result.success
        corpo = result.data
        assert "A Sra." in corpo
        assert "O Sra." not in corpo

