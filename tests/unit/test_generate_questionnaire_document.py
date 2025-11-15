from pathlib import Path
from types import SimpleNamespace

import pytest

import generate_questionnaire_document as gqd


class DummyGenerator:
    def __init__(self, *, output_path: Path, metadata: dict | None, text: str):
        self._output_path = output_path
        self._metadata = metadata
        self._text = text
        self.calls: list[dict] = []

    def generate(self, *, medical_data, laudo_text, laudo_path):
        self.calls.append(
            {
                "medical_data": medical_data,
                "laudo_text": laudo_text,
                "laudo_path": laudo_path,
            }
        )
        self._output_path.write_text(self._text, encoding="utf-8")
        return {
            "output_path": self._output_path,
            "metadata": self._metadata,
            "text": self._text,
        }


def test_generate_questionnaire_document_delegates_to_strategic_generator(monkeypatch, tmp_path):
    laudo_path = tmp_path / "LAUDO_PACIENTE_TESTE_20250101_120000.txt"
    laudo_path.write_text("LAUDO COMPLETO", encoding="utf-8")

    fake_medical_data = SimpleNamespace(
        identificacao=SimpleNamespace(
            nome="Paciente Teste",
            cpf="12345678901",
            profissao="Advogado",
            data_nascimento="01/01/1990",
        ),
        acidente=SimpleNamespace(data="01/01/2020"),
    )
    monkeypatch.setattr(gqd, "extract_medical_data_from_laudo", lambda _: fake_medical_data)

    output_path = tmp_path / "QUESITACAO_PACIENTE_TESTE_20250101_120500.txt"
    metadata = {"palavras": 123, "tokens_total": 456}
    text = "Quesitos gerados"
    factory_calls: list[DummyGenerator] = []

    def fake_generator_factory(*args, **kwargs):
        generator = DummyGenerator(output_path=output_path, metadata=metadata, text=text)
        factory_calls.append(generator)
        return generator

    monkeypatch.setattr(gqd, "StrategicQuestionnaireGenerator", fake_generator_factory)

    result = gqd.generate_questionnaire_document(laudo_path)

    assert result["success"] is True
    assert result["output_path"] == str(output_path)
    assert result["questionnaire_text"] == text
    assert result["metadata"]["palavras"] == metadata["palavras"]
    assert result["metadata"]["tokens_total"] == metadata["tokens_total"]
    assert Path(result["output_path"]).read_text(encoding="utf-8") == text

    assert factory_calls, "StrategicQuestionnaireGenerator não foi instanciado"
    generator = factory_calls[0]
    assert generator.calls, "Método generate do gerador não foi chamado"
    call = generator.calls[0]
    assert call["medical_data"] is fake_medical_data
    assert call["laudo_text"] == "LAUDO COMPLETO"
    assert call["laudo_path"] == laudo_path


def test_generate_questionnaire_document_reporta_erro_de_generator(monkeypatch, tmp_path):
    laudo_path = tmp_path / "LAUDO_PACIENTE_TESTE.txt"
    laudo_path.write_text("Laudo", encoding="utf-8")

    fake_medical_data = SimpleNamespace(
        identificacao=SimpleNamespace(
            nome="Paciente",
            cpf="",
            profissao="",
            data_nascimento=None,
        ),
        acidente=SimpleNamespace(data=None),
    )
    monkeypatch.setattr(gqd, "extract_medical_data_from_laudo", lambda _: fake_medical_data)

    def fake_generator_factory(*args, **kwargs):
        class BrokenGenerator:
            def generate(self, **_):
                raise RuntimeError("falhou")

        return BrokenGenerator()

    monkeypatch.setattr(gqd, "StrategicQuestionnaireGenerator", fake_generator_factory)

    result = gqd.generate_questionnaire_document(laudo_path)

    assert result["success"] is False
    assert "falhou" in result["error"].lower()


