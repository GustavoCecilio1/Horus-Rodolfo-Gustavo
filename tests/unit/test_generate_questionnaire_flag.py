from pathlib import Path
from types import SimpleNamespace
import sys

import pytest

import generate_laudo_v3


class DummyGenerator:
    called_with = None
    output_path: Path | None = None

    def __init__(self):
        if self.output_path is None:
            raise RuntimeError("DummyGenerator.output_path não foi configurado")

    def generate(self, medical_data, laudo_text, laudo_path):
        DummyGenerator.called_with = (medical_data, laudo_text, laudo_path)
        return self.output_path


class ErrorGenerator:
    def __init__(self, *args, **kwargs):
        raise RuntimeError("Falha ao instanciar gerador de quesitos")


def test_generate_questionnaire_if_enabled_calls_generator(tmp_path):
    helper = generate_laudo_v3.generate_questionnaire_if_enabled

    DummyGenerator.called_with = None
    DummyGenerator.output_path = tmp_path / "QUESITACAO_PACIENTE_20240101_120000.txt"

    laudo_path = tmp_path / "LAUDO_PACIENTE_20240101_120000.txt"
    laudo_path.write_text("conteúdo fictício", encoding="utf-8")

    medical_data = object()

    result = helper(
        medical_data=medical_data,
        laudo_text="texto do laudo",
        laudo_path=laudo_path,
        enable=True,
        generator_cls=DummyGenerator,
    )

    assert result["output_path"] == DummyGenerator.output_path
    assert result["metadata"] is None
    assert DummyGenerator.called_with == (medical_data, "texto do laudo", laudo_path)


def test_generate_questionnaire_if_disabled_skips_generation(tmp_path):
    helper = generate_laudo_v3.generate_questionnaire_if_enabled

    DummyGenerator.called_with = None
    DummyGenerator.output_path = tmp_path / "QUESITACAO_PACIENTE.txt"

    laudo_path = tmp_path / "LAUDO.txt"
    laudo_path.write_text("conteúdo", encoding="utf-8")

    result = helper(
        medical_data=object(),
        laudo_text="texto",
        laudo_path=laudo_path,
        enable=False,
        generator_cls=DummyGenerator,
    )

    assert result is None
    assert DummyGenerator.called_with is None


def test_generate_questionnaire_if_generator_errors_returns_none(tmp_path):
    helper = generate_laudo_v3.generate_questionnaire_if_enabled

    laudo_path = tmp_path / "LAUDO.txt"
    laudo_path.write_text("conteúdo", encoding="utf-8")

    result = helper(
        medical_data=object(),
        laudo_text="texto",
        laudo_path=laudo_path,
        enable=True,
        generator_cls=ErrorGenerator,
    )

    assert result is None


@pytest.mark.parametrize(
    "argv, expected",
    [
        (["prog"], True),
        (["prog", "--no-quesitos"], False),
        (["prog", "--quesitos"], True),
    ],
)
def test_parse_arguments_supports_auto_quesitos_flags(monkeypatch, argv, expected):
    monkeypatch.setattr(sys, "argv", list(argv))
    args = generate_laudo_v3.parse_arguments()
    assert args.quesitos is expected


def test_generate_laudo_calls_questionnaire_helper(monkeypatch, tmp_path):
    laudo_output_dir = tmp_path / "output"
    laudo_output_dir.mkdir()

    fake_pdf = tmp_path / "fake.pdf"
    fake_pdf.write_text("conteúdo", encoding="utf-8")

    medical_data = SimpleNamespace(
        identificacao=SimpleNamespace(
            nome="Paciente Teste",
            cpf="12345678901",
            sexo="M",
            idade_atual=30,
            idade_epoca_acidente=25,
            profissao="Motorista",
            data_nascimento=None,
        ),
        acidente=SimpleNamespace(data="01/01/2020"),
        diagnostico=SimpleNamespace(cid_principal="S06"),
        cronologia=[],
    )

    monkeypatch.setattr(generate_laudo_v3, "OUTPUT_DIR", laudo_output_dir)

    class FakeLoader:
        def __init__(self):
            self.loaded = []

        def load(self, path):
            self.loaded.append(path)
            return SimpleNamespace(
                text="texto do pdf",
                sections=[
                    SimpleNamespace(text="conteúdo", metadata={"extraction_method": "text"}),
                ],
            )

    monkeypatch.setattr(generate_laudo_v3, "DocumentLoader", FakeLoader)

    def success_result(data="seção", metadata=None):
        return SimpleNamespace(success=True, data=data, metadata=metadata or {})

    class FakeExtractor:
        def __init__(self, document_loader=None):
            self.document_loader = document_loader

        def execute(self, payload):
            assert payload == {"documents": [fake_pdf]}
            return SimpleNamespace(
                success=True,
                data=medical_data,
                metadata={
                    "tokens": {"total": 0},
                    "completeness": "100%",
                    "completeness_detail": {
                        "missing_fields": [],
                    },
                    "source_documents": [
                        {"source": str(fake_pdf), "extraction_method": "text"}
                    ],
                },
            )

    class FakeIntro:
        def execute(self, data):
            return success_result("Introdução gerada", {"palavras": 10})

    class FakeMethodology:
        def execute(self, data):
            return success_result("Metodologia aplicada", {"palavras": 5})

    class FakeHistory:
        def process(self, data):
            return success_result("Histórico estruturado", {"paragrafos": 3})

    class FakeExam:
        def execute(self, data):
            return success_result("Achados objetivos do exame", {"tokens": {"input": 1, "output": 1}, "palavras": 8})

    class FakeDiscussion:
        def execute(self, data):
            return success_result(
                "Discussão técnica fundamentada",
                {"tokens": {"input": 1, "output": 1}, "palavras": 12},
            )

    class FakeQuestionnaireAgent:
        def execute(self, payload):
            return success_result(
                "Respostas aos quesitos formuladas",
                {"tokens": {"input": 1, "output": 1}, "palavras": 15, "num_quesitos": 10},
            )

    class FakeConclusion:
        def execute(self, data):
            return success_result("Conclusão consolidada")

    class FakeReferences:
        def execute(self, data):
            return success_result("Referência A; Referência B", {"num_referencias": 2})

    class FakeQC:
        def execute(self, payload):
            return SimpleNamespace(
                success=True,
                data={
                    "status": "APROVADO",
                    "score": 90,
                    "critical_issues": [],
                    "warnings": [],
                    "suggestions": [],
                    "timestamp": "2025-11-01T00:00:00Z",
                },
                metadata={"passes_quality": True},
            )

    monkeypatch.setattr(generate_laudo_v3, "ClaudeExtractorAgent", FakeExtractor)
    monkeypatch.setattr(generate_laudo_v3, "IntroductionAgent", FakeIntro)
    monkeypatch.setattr(generate_laudo_v3, "MethodologyAgent", FakeMethodology)
    monkeypatch.setattr(generate_laudo_v3, "HistoryAgentV35", FakeHistory)
    monkeypatch.setattr(generate_laudo_v3, "PhysicalExamAgent", FakeExam)
    monkeypatch.setattr(generate_laudo_v3, "TechnicalDiscussionAgentV2", FakeDiscussion)
    monkeypatch.setattr(generate_laudo_v3, "QuestionnaireAgent", FakeQuestionnaireAgent)
    monkeypatch.setattr(generate_laudo_v3, "ConclusionAgent", FakeConclusion)
    monkeypatch.setattr(generate_laudo_v3, "ReferencesAgent", FakeReferences)
    monkeypatch.setattr(generate_laudo_v3, "QualityControlAgent", FakeQC)

    calls = []

    def fake_generate_questionnaire_if_enabled(**kwargs):
        calls.append(kwargs)
        path = laudo_output_dir / "QUESITACAO_PACIENTE_TESTE.txt"
        path.write_text("quesitos", encoding="utf-8")
        return {"output_path": path, "metadata": {"palavras": 42}}

    monkeypatch.setattr(
        generate_laudo_v3,
        "generate_questionnaire_if_enabled",
        fake_generate_questionnaire_if_enabled,
    )

    result = generate_laudo_v3.generate_laudo_v3(fake_pdf, generate_docx=False, auto_quesitos=True)

    assert calls, "helper de quesitos não foi chamado"
    helper_kwargs = calls[0]
    assert helper_kwargs["medical_data"] is medical_data
    assert "laudo_text" in helper_kwargs
    assert helper_kwargs["laudo_path"].name.startswith("LAUDO_")
    assert helper_kwargs["enable"] is True
    assert result["questionnaire_path"].endswith("QUESITACAO_PACIENTE_TESTE.txt")
    assert result["questionnaire_metadata"] == {"palavras": 42}


def test_generate_laudo_skips_questionnaire_when_disabled(monkeypatch, tmp_path):
    laudo_output_dir = tmp_path / "output"
    laudo_output_dir.mkdir()

    fake_pdf = tmp_path / "fake.pdf"
    fake_pdf.write_text("conteúdo", encoding="utf-8")

    medical_data = SimpleNamespace(
        identificacao=SimpleNamespace(
            nome="Paciente Teste",
            cpf="12345678901",
            sexo="M",
            idade_atual=30,
            idade_epoca_acidente=25,
            profissao="Motorista",
            data_nascimento=None,
        ),
        acidente=SimpleNamespace(data="01/01/2020"),
        diagnostico=SimpleNamespace(cid_principal="S06"),
        cronologia=[],
    )

    monkeypatch.setattr(generate_laudo_v3, "OUTPUT_DIR", laudo_output_dir)

    class FakeLoader:
        def __init__(self):
            self.loaded = []

        def load(self, path):
            self.loaded.append(path)
            return SimpleNamespace(
                text="texto do pdf",
                sections=[
                    SimpleNamespace(text="conteúdo", metadata={"extraction_method": "text"}),
                ],
            )

    monkeypatch.setattr(generate_laudo_v3, "DocumentLoader", FakeLoader)

    def success_result(data="seção", metadata=None):
        return SimpleNamespace(success=True, data=data, metadata=metadata or {})

    class FakeExtractor:
        def __init__(self, document_loader=None):
            self.document_loader = document_loader

        def execute(self, payload):
            assert payload == {"documents": [fake_pdf]}
            return SimpleNamespace(
                success=True,
                data=medical_data,
                metadata={
                    "tokens": {"total": 0},
                    "completeness": "100%",
                    "completeness_detail": {
                        "missing_fields": [],
                    },
                    "source_documents": [
                        {"source": str(fake_pdf), "extraction_method": "text"}
                    ],
                },
            )

    class FakeIntro:
        def execute(self, data):
            return success_result("Introdução gerada", {"palavras": 10})

    class FakeMethodology:
        def execute(self, data):
            return success_result("Metodologia aplicada", {"palavras": 5})

    class FakeHistory:
        def process(self, data):
            return success_result("Histórico estruturado", {"paragrafos": 3})

    class FakeExam:
        def execute(self, data):
            return success_result("Achados objetivos do exame", {"tokens": {"input": 1, "output": 1}, "palavras": 8})

    class FakeDiscussion:
        def execute(self, data):
            return success_result(
                "Discussão técnica fundamentada",
                {"tokens": {"input": 1, "output": 1}, "palavras": 12},
            )

    class FakeQuestionnaireAgent:
        def execute(self, payload):
            return success_result(
                "Respostas aos quesitos formuladas",
                {"tokens": {"input": 1, "output": 1}, "palavras": 15, "num_quesitos": 10},
            )

    class FakeConclusion:
        def execute(self, data):
            return success_result("Conclusão consolidada")

    class FakeReferences:
        def execute(self, data):
            return success_result("Referência A; Referência B", {"num_referencias": 2})

    class FakeQC:
        def execute(self, payload):
            return SimpleNamespace(
                success=True,
                data={
                    "status": "APROVADO",
                    "score": 90,
                    "critical_issues": [],
                    "warnings": [],
                    "suggestions": [],
                    "timestamp": "2025-11-01T00:00:00Z",
                },
                metadata={"passes_quality": True},
            )

    monkeypatch.setattr(generate_laudo_v3, "ClaudeExtractorAgent", FakeExtractor)
    monkeypatch.setattr(generate_laudo_v3, "IntroductionAgent", FakeIntro)
    monkeypatch.setattr(generate_laudo_v3, "MethodologyAgent", FakeMethodology)
    monkeypatch.setattr(generate_laudo_v3, "HistoryAgentV35", FakeHistory)
    monkeypatch.setattr(generate_laudo_v3, "PhysicalExamAgent", FakeExam)
    monkeypatch.setattr(generate_laudo_v3, "TechnicalDiscussionAgentV2", FakeDiscussion)
    monkeypatch.setattr(generate_laudo_v3, "QuestionnaireAgent", FakeQuestionnaireAgent)
    monkeypatch.setattr(generate_laudo_v3, "ConclusionAgent", FakeConclusion)
    monkeypatch.setattr(generate_laudo_v3, "ReferencesAgent", FakeReferences)
    monkeypatch.setattr(generate_laudo_v3, "QualityControlAgent", FakeQC)

    calls = []

    def fake_generate_questionnaire_if_enabled(**kwargs):
        calls.append(kwargs)
        return None

    monkeypatch.setattr(
        generate_laudo_v3,
        "generate_questionnaire_if_enabled",
        fake_generate_questionnaire_if_enabled,
    )

    result = generate_laudo_v3.generate_laudo_v3(fake_pdf, generate_docx=False, auto_quesitos=False)

    assert not calls, "helper de quesitos não deveria ser chamado"
    assert result["questionnaire_path"] is None
    assert result["questionnaire_metadata"] is None

