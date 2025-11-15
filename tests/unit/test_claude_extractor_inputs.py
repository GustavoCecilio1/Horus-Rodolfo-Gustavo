from pathlib import Path
from types import SimpleNamespace

import pytest

from agents.claude_extractor_agent import ClaudeExtractorAgent
from utils.document_loader import DocumentBundle, DocumentSection


class DummyClient:
    def __init__(self, response_text: str):
        self._response_text = response_text
        self.recorded = []
        self.messages = DummyClient._Messages(self)

    class _Messages:
        def __init__(self, outer):
            self._outer = outer

        def create(self, **kwargs):
            self._outer.recorded.append(kwargs)
            return SimpleNamespace(
                content=[SimpleNamespace(text=self._outer._response_text)],
                usage=SimpleNamespace(input_tokens=120, output_tokens=80),
                stop_reason="end_turn",
            )

    def __getattr__(self, item):  # pragma: no cover - fallback
        raise AttributeError(item)


class SequencedClient:
    def __init__(self, responses):
        self._responses = list(responses)
        self.recorded = []
        self.messages = SequencedClient._Messages(self)

    class _Messages:
        def __init__(self, outer):
            self._outer = outer

        def create(self, **kwargs):
            if not self._outer._responses:
                raise AssertionError("No simulated responses left")

            response_text = self._outer._responses.pop(0)
            self._outer.recorded.append(kwargs)

            return SimpleNamespace(
                content=[SimpleNamespace(text=response_text)],
                usage=SimpleNamespace(input_tokens=90, output_tokens=70),
                stop_reason="end_turn",
            )

    def __getattr__(self, item):  # pragma: no cover - fallback
        raise AttributeError(item)


class StubDocumentLoader:
    def __init__(self, mapping):
        self.mapping = mapping
        self.calls = []

    def load(self, path):
        self.calls.append(Path(path))
        data = self.mapping[Path(path)]
        if isinstance(data, DocumentBundle):
            return data

        return DocumentBundle(
            text=data,
            sections=[DocumentSection(source=str(path), text=data)],
        )

    def load_many(self, paths):
        sections = [self.load(path) for path in paths]
        text = "\n\n".join(section.text for section in sections)
        combined_sections = []
        for section in sections:
            combined_sections.extend(section.sections)
        return DocumentBundle(text=text, sections=combined_sections)


@pytest.fixture
def dummy_response_text():
    return (
        '{"identificacao": {"nome": "Paciente Teste"}, "acidente": {}, "diagnostico": {}, '
        '"cronologia": [], "tratamentos": [], "exames_complementares": [], '
        '"limitacoes_funcionais": [], "documentos_medicos": []}'
    )


def test_claude_extractor_combines_documents(monkeypatch, tmp_path, dummy_response_text):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    doc1 = tmp_path / "um.txt"
    doc2 = tmp_path / "dois.txt"
    doc1.write_text("texto 1", encoding="utf-8")
    doc2.write_text("texto 2", encoding="utf-8")

    loader = StubDocumentLoader({doc1: "texto 1", doc2: "texto 2"})

    agent = ClaudeExtractorAgent(config={})
    monkeypatch.setattr(agent, "document_loader", loader)

    captured_prompt = {}

    def fake_build_prompt(self, document_text):
        captured_prompt["text"] = document_text
        return "PROMPT"

    monkeypatch.setattr(ClaudeExtractorAgent, "_build_extraction_prompt", fake_build_prompt)

    dummy_client = DummyClient(dummy_response_text)
    monkeypatch.setattr(agent, "client", dummy_client)

    result = agent.process({"documents": [doc1, doc2]})

    assert loader.calls == [doc1, doc2]
    assert "texto 1" in captured_prompt["text"]
    assert "texto 2" in captured_prompt["text"]
    assert result.success is True
    assert result.data.identificacao.nome == "Paciente Teste"


def test_claude_extractor_uses_default_max_tokens(monkeypatch, dummy_response_text):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.delenv("CLAUDE_MAX_TOKENS_EXTRACTION", raising=False)

    agent = ClaudeExtractorAgent(config={})

    assert agent.max_tokens >= 16000


def test_resolve_input_text_with_raw_string(monkeypatch):
    """Garantir que texto bruto não é interpretado como caminho."""

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    agent = ClaudeExtractorAgent(config={})

    def fail_load(_path):  # pragma: no cover - proteção adicional
        raise AssertionError("DocumentLoader.load não deve ser chamado para texto bruto")

    monkeypatch.setattr(agent.document_loader, "load", fail_load)

    raw_text = "INSS - Documento\nLinha 2\nLinha 3"

    text, sections = agent._resolve_input_text(raw_text)

    assert text == raw_text
    assert sections == []


def test_resolve_input_text_handles_oserror(monkeypatch):
    """Tratar OSError de Path.exists (ex.: caminho longo)."""

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    agent = ClaudeExtractorAgent(config={})

    long_text = "X" * 4096

    original_exists = Path.exists

    def fake_exists(self):
        if len(str(self)) > 1024:
            raise OSError("File name too long")
        return original_exists(self)

    monkeypatch.setattr(Path, "exists", fake_exists)

    text, sections = agent._resolve_input_text(long_text)

    assert text == long_text
    assert sections == []


def test_process_returns_completeness_detail(monkeypatch, tmp_path):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    doc_path = tmp_path / "laudo.pdf"
    doc_path.write_text("conteudo", encoding="utf-8")

    loader = StubDocumentLoader({doc_path: "conteudo"})

    agent = ClaudeExtractorAgent(config={})
    monkeypatch.setattr(agent, "document_loader", loader)

    response = (
        '{"identificacao": {"nome": "Maria da Silva", "cpf": "123.456.789-00", '
        '"idade_atual": 48, "profissao": "Costureira", "sexo": "F"}, '
        '"acidente": {"data": "02/04/2022", "tipo": "Acidente de trabalho"}, '
        '"diagnostico": {"cid_principal": "S72", "cid_secundarios": [], '
        '"descricao_diagnostico": "Fratura do fêmur"}, '
        '"cronologia": [{"data": "02/04/2022", "evento": "Acidente", "fonte": "inss.pdf:2"}], '
        '"tratamentos": ["Cirurgia"], '
        '"exames_complementares": [], '
        '"limitacoes_funcionais": ["Dificuldade para caminhar"], '
        '"documentos_medicos": []}'
    )

    dummy_client = DummyClient(response)
    monkeypatch.setattr(agent, "client", dummy_client)

    result = agent.process({"documents": [doc_path]})

    assert result.success is True

    detail = result.metadata["completeness_detail"]
    assert detail["present_count"] == detail["required_count"] == 11
    assert detail["missing_fields"] == []
    assert detail["percentage"] == pytest.approx(100.0, rel=1e-3)


def test_multi_pass_extraction_merges_sections(monkeypatch, tmp_path):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    doc_path = tmp_path / "case.pdf"
    doc_path.write_text("conteudo", encoding="utf-8")

    sections = [
        DocumentSection(
            source=f"{doc_path}:1",
            text="QUESTIONÁRIO SOCIOECONÔMICO\nNome: José",
            metadata={"page": "1", "category": "questionario", "extraction_method": "text"},
        ),
        DocumentSection(
            source=f"{doc_path}:2",
            text="INSTITUTO NACIONAL DO SEGURO SOCIAL\nCID: M51",
            metadata={"page": "2", "category": "inss", "extraction_method": "text"},
        ),
        DocumentSection(
            source=f"{doc_path}:3",
            text="LAUDO DE RESSONÂNCIA MAGNÉTICA\nAchados: protrusão discal",
            metadata={"page": "3", "category": "exames", "extraction_method": "text"},
        ),
    ]

    bundle = DocumentBundle(text="\n\n".join(section.text for section in sections), sections=sections)

    loader = StubDocumentLoader({doc_path: bundle})

    agent = ClaudeExtractorAgent(config={})
    monkeypatch.setattr(agent, "document_loader", loader)

    responses = [
        '{"identificacao": {"nome": "José", "cpf": "390.409.681-87", "profissao": "Pedreiro", "sexo": "M"}, "acidente": {"data": "12/03/2024"}}',
        '{"diagnostico": {"cid_principal": "M51", "descricao_diagnostico": "Hérnia de disco"}, "cronologia": [{"data": "12/03/2024", "evento": "Acidente laboral", "fonte": "case.pdf:2"}]}',
        '{"exames_complementares": [{"tipo": "Ressonância magnética", "data": "05/05/2024", "resultado": "Protrusão discal"}]}'
    ]

    sequenced_client = SequencedClient(responses)
    monkeypatch.setattr(agent, "client", sequenced_client)

    categories_seen = []

    def fake_build_category_prompt(self, category, text, section_refs):
        categories_seen.append(category)
        return f"PROMPT::{category}"

    monkeypatch.setattr(ClaudeExtractorAgent, "_build_category_prompt", fake_build_category_prompt)

    result = agent.process({"documents": [doc_path]})

    assert categories_seen[:3] == ["questionario", "inss", "exames"]
    assert len(sequenced_client.recorded) >= 3

    data = result.data
    assert data.identificacao.nome == "José"
    assert data.identificacao.cpf == "390.409.681-87"
    assert data.diagnostico.cid_principal == "M51"
    assert data.exames_complementares[0]["tipo"] == "Ressonância magnética"
    assert result.metadata["completeness_detail"]["present_count"] >= 6

