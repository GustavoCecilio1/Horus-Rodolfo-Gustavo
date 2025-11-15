from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

from utils import document_loader as loader_module


class StubLoader(loader_module.DocumentLoader):
    def __init__(self):
        super().__init__(ocr_reader=None)
        self.called = []


def test_document_loader_dispatches_pdf(monkeypatch, tmp_path):
    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_bytes(b"PDF")

    dispatched = {}

    def fake_load_pdf(self, path):
        dispatched["pdf"] = path
        return loader_module.DocumentBundle(
            text="PDF TEXT",
            sections=[loader_module.DocumentSection(source=str(path), text="PDF TEXT")],
        )

    monkeypatch.setattr(loader_module.DocumentLoader, "_load_pdf", fake_load_pdf)

    document_loader = loader_module.DocumentLoader()
    bundle = document_loader.load(pdf_path)

    assert dispatched["pdf"] == pdf_path
    assert bundle.text == "PDF TEXT"
    assert bundle.sections[0].source == str(pdf_path)


def test_document_loader_combines_multiple_documents(monkeypatch, tmp_path):
    doc1 = tmp_path / "first.txt"
    doc1.write_text("Primeiro documento", encoding="utf-8")
    doc2 = tmp_path / "second.txt"
    doc2.write_text("Segundo documento", encoding="utf-8")

    document_loader = loader_module.DocumentLoader()
    bundle = document_loader.load_many([doc1, doc2])

    assert "Primeiro documento" in bundle.text
    assert "Segundo documento" in bundle.text
    assert len(bundle.sections) == 2
    assert {Path(section.source).name for section in bundle.sections} == {"first.txt", "second.txt"}


def test_document_loader_unknown_extension_raises(tmp_path):
    strange = tmp_path / "document.xyz"
    strange.write_text("dados", encoding="utf-8")

    document_loader = loader_module.DocumentLoader()

    with pytest.raises(ValueError):
        document_loader.load(strange)


def test_pdf_without_text_triggers_ocr(monkeypatch, tmp_path):
    pdf_path = tmp_path / "blank.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n")

    class DummyPage:
        def extract_text(self):
            return ""

    class DummyReader:
        def __init__(self, fp):  # pragma: no cover - assinatura compatível
            self.pages = [DummyPage()]

    monkeypatch.setitem(sys.modules, "pypdf", SimpleNamespace(PdfReader=DummyReader))

    called = {}

    def fake_ocr_reader(path):
        called["path"] = Path(path)
        return [
            loader_module.DocumentSection(
                source=f"{path}:1",
                text="QUESTIONÁRIO SÓCIOECONÔMICO\nCPF: 123",
                metadata={"page": "1", "extraction_method": "ocr"},
            )
        ]

    document_loader = loader_module.DocumentLoader(ocr_reader=fake_ocr_reader)
    bundle = document_loader.load(pdf_path)

    assert called["path"] == pdf_path
    assert "QUESTIONÁRIO" in bundle.text
    assert bundle.sections[0].metadata["extraction_method"] == "ocr"
    assert bundle.sections[0].metadata["category"] == "questionario"


def test_document_loader_classifies_sections(tmp_path):
    questionario = tmp_path / "questao.txt"
    questionario.write_text(
        "QUESTIONÁRIO SOCIOECONÔMICO\nProfissão: Pedreiro",
        encoding="utf-8",
    )
    inss = tmp_path / "inss.txt"
    inss.write_text(
        "INSTITUTO NACIONAL DO SEGURO SOCIAL\nLaudo de Perícia Médica",
        encoding="utf-8",
    )
    exames = tmp_path / "exame.txt"
    exames.write_text(
        "LAUDO DE RESSONÂNCIA MAGNÉTICA\nAchados: protrusão discal",
        encoding="utf-8",
    )

    document_loader = loader_module.DocumentLoader()
    bundle = document_loader.load_many([questionario, inss, exames])

    categories = [section.metadata.get("category") for section in bundle.sections]
    assert categories == ["questionario", "inss", "exames"]


def test_document_loader_extracts_questionnaire_metadata(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_VISION_OCR_ENABLED", "0")
    questionario = tmp_path / "questionario.txt"
    questionario.write_text(
        "QUESTIONÁRIO SOCIOECONÔMICO\n"
        "Nome completo    Maria de Souza\n"
        "CPF: 12345678901\n"
        "Tipo de benefício    Aux acd rural\n"
        "Data de nascimento e idade atual    30/04/1987 – idade 38 anos\n"
        "Profissão: Trabalhadora rural\n",
        encoding="utf-8",
    )

    document_loader = loader_module.DocumentLoader()
    bundle = document_loader.load(questionario)

    answers = bundle.metadata.get("questionnaire_answers")
    assert answers
    assert answers["nome"] == "Maria de Souza"
    assert answers["cpf"] == "123.456.789-01"
    assert answers["tipo_beneficio"] == "Aux acd rural"
    assert answers["data_nascimento"] == "30/04/1987"
    assert answers["idade"] == "38"
    assert answers["profissao"] == "Trabalhadora rural"


def test_document_loader_does_not_flag_laudo_as_questionnaire(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_VISION_OCR_ENABLED", "0")
    laudo = tmp_path / "laudo.txt"
    laudo.write_text(
        "LAUDO MÉDICO\n"
        "CID 10: M54.5 / M51.1 / S72.3\n"
        "Dr. Igo Walesko M. de Oliveira - CRM 6429 / RQE 3287\n"
        "Solicito afastamento por 180 dias.\n",
        encoding="utf-8",
    )

    document_loader = loader_module.DocumentLoader()
    bundle = document_loader.load(laudo)

    assert "questionnaire_answers" not in bundle.metadata


def test_document_loader_extracts_medical_evidence(tmp_path, monkeypatch):
    monkeypatch.setenv("GOOGLE_VISION_OCR_ENABLED", "0")
    texto = tmp_path / "evidencias.txt"
    texto.write_text(
        "LAUDO MÉDICO PERICIAL\n"
        "CID 10: M54.5 / M51.1 / S72.3 / T93.1\n"
        "Dr. Igo Walesko M. de Oliveira - CRM 6429 / RQE 3287\n"
        "Atestado médico emitido em 09/03/2021 pelo Dr. Fernanda Ferreira CRM 10093.\n",
        encoding="utf-8",
    )

    document_loader = loader_module.DocumentLoader()
    bundle = document_loader.load(texto)
    evidence = bundle.metadata.get("medical_evidence")

    assert evidence
    assert set(evidence.get("cids", [])) >= {"M54.5", "M51.1", "S72.3", "T93.1"}
    assert any("Igo Walesko" in prof for prof in evidence.get("professionals", []))
    assert any("CRM 6429" in crm for crm in evidence.get("crms", []))
    assert "09/03/2021" in evidence.get("dates", [])
    documents = evidence.get("documents", [])
    assert any(doc.get("type") == "atestado" for doc in documents)

def test_pdf_low_text_ratio_triggers_ocr(monkeypatch, tmp_path):
    pdf_path = tmp_path / "low_text.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n")

    class DummyPage:
        def __init__(self, text: str):
            self._text = text

        def extract_text(self):
            return self._text

    class DummyReader:
        def __init__(self, fp):
            self.pages = [
                DummyPage("CPF: 000"),
                DummyPage(" "),
                DummyPage(""),
                DummyPage("  "),
            ]

    monkeypatch.setitem(sys.modules, "pypdf", SimpleNamespace(PdfReader=DummyReader))

    called = {}

    def fake_perform(self, path):
        called["path"] = Path(path)
        return loader_module.DocumentBundle(
            text="OCR RESULT",
            sections=[
                loader_module.DocumentSection(
                    source=f"{path}:1",
                    text="OCR RESULT",
                    metadata={"page": "1", "extraction_method": "ocr"},
                )
            ],
        )

    monkeypatch.setattr(loader_module.DocumentLoader, "_perform_pdf_ocr", fake_perform)

    document_loader = loader_module.DocumentLoader(ocr_reader=lambda *_: "unused")
    bundle = document_loader.load(pdf_path)

    assert called["path"] == pdf_path
    assert bundle.text == "OCR RESULT"
    assert bundle.sections[0].metadata["extraction_method"] == "ocr"


def test_pdf_with_sufficient_text_skips_ocr(monkeypatch, tmp_path):
    pdf_path = tmp_path / "rich_text.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n")

    class DummyPage:
        def __init__(self, text: str):
            self._text = text

        def extract_text(self):
            return self._text

    long_paragraph = "Lorem ipsum " * 40

    class DummyReader:
        def __init__(self, fp):
            self.pages = [
                DummyPage(long_paragraph),
                DummyPage(long_paragraph),
                DummyPage(long_paragraph),
            ]

    monkeypatch.setitem(sys.modules, "pypdf", SimpleNamespace(PdfReader=DummyReader))

    def fake_perform(self, path):  # pragma: no cover - não deve ser chamado
        raise AssertionError("OCR não deveria ser acionado")

    monkeypatch.setattr(loader_module.DocumentLoader, "_perform_pdf_ocr", fake_perform)

    monkeypatch.setenv("GOOGLE_VISION_OCR_FORCE", "0")

    document_loader = loader_module.DocumentLoader(ocr_reader=lambda *_: "unused")
    bundle = document_loader.load(pdf_path)

    assert long_paragraph.strip() in bundle.text
    assert all(section.metadata.get("extraction_method") == "text" for section in bundle.sections)


def test_pdf_force_ocr_even_with_text(monkeypatch, tmp_path):
    pdf_path = tmp_path / "rich_text_force.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n")

    class DummyPage:
        def __init__(self, text: str):
            self._text = text

        def extract_text(self):
            return self._text

    long_paragraph = "Lorem ipsum " * 80

    class DummyReader:
        def __init__(self, fp):
            self.pages = [
                DummyPage(long_paragraph),
                DummyPage(long_paragraph),
                DummyPage(long_paragraph),
            ]

    monkeypatch.setitem(sys.modules, "pypdf", SimpleNamespace(PdfReader=DummyReader))

    called = {}

    def fake_perform(self, path):
        called["path"] = Path(path)
        return loader_module.DocumentBundle(
            text="OCR RESULT",
            sections=[
                loader_module.DocumentSection(
                    source=f"{path}:1",
                    text="OCR RESULT",
                    metadata={"page": "1", "extraction_method": "ocr"},
                )
            ],
            metadata={
                "source": str(Path(path).resolve()),
                "ocr_pages": 1,
                "ocr_cost_usd": 0.0,
                "ocr_provider": "google_vision",
            },
        )

    monkeypatch.setenv("GOOGLE_VISION_OCR_FORCE", "1")
    monkeypatch.setattr(loader_module.DocumentLoader, "_perform_pdf_ocr", fake_perform)

    document_loader = loader_module.DocumentLoader(ocr_reader=object())
    bundle = document_loader.load(pdf_path)

    assert called["path"] == pdf_path
    assert bundle.text == "OCR RESULT"
    assert bundle.sections[0].metadata["extraction_method"] == "ocr"


def test_pdf_force_ocr_can_be_disabled(monkeypatch, tmp_path):
    pdf_path = tmp_path / "rich_text_no_force.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n")

    class DummyPage:
        def __init__(self, text: str):
            self._text = text

        def extract_text(self):
            return self._text

    long_paragraph = "Lorem ipsum " * 80

    class DummyReader:
        def __init__(self, fp):
            self.pages = [
                DummyPage(long_paragraph),
                DummyPage(long_paragraph),
                DummyPage(long_paragraph),
            ]

    monkeypatch.setitem(sys.modules, "pypdf", SimpleNamespace(PdfReader=DummyReader))

    def fake_perform(self, path):  # pragma: no cover - não deve ser chamado
        raise AssertionError("OCR não deveria ser forçado quando desativado")

    monkeypatch.setenv("GOOGLE_VISION_OCR_FORCE", "0")
    monkeypatch.setattr(loader_module.DocumentLoader, "_perform_pdf_ocr", fake_perform)

    document_loader = loader_module.DocumentLoader(ocr_reader=object())
    bundle = document_loader.load(pdf_path)

    assert long_paragraph.strip() in bundle.text
    assert all(section.metadata.get("extraction_method") == "text" for section in bundle.sections)


def test_document_loader_uses_google_vision_when_enabled(monkeypatch, tmp_path):
    pdf_path = tmp_path / "blank.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n")

    class DummyPage:
        def extract_text(self):
            return ""

    class DummyReader:
        def __init__(self, fp):
            self.pages = [DummyPage()]

    monkeypatch.setitem(sys.modules, "pypdf", SimpleNamespace(PdfReader=DummyReader))

    calls = {}

    class StubVisionOCR:
        def __init__(self):
            self.calls = 0

        def __call__(self, path):
            self.calls += 1
            calls.setdefault("paths", []).append(Path(path))
            section = loader_module.DocumentSection(
                source=f"{path}:1",
                text="Texto via OCR",
                metadata={
                    "page": "1",
                    "extraction_method": "ocr",
                    "confidence": 0.91,
                    "language": "pt",
                },
            )
            return [section]

    stub_instance = StubVisionOCR()
    stub_instance.provider_name = "google_vision"

    class StubFactory:
        @staticmethod
        def from_env(cache_dir=None):  # pylint: disable=unused-argument
            return stub_instance

    monkeypatch.setattr(loader_module, "GoogleVisionOCR", StubFactory)
    monkeypatch.setenv("GOOGLE_VISION_OCR_ENABLED", "1")

    document_loader = loader_module.DocumentLoader()
    bundle = document_loader.load(pdf_path)

    assert calls["paths"] == [pdf_path]
    assert stub_instance.calls == 1
    assert bundle.sections[0].metadata["extraction_method"] == "ocr"
    assert bundle.sections[0].metadata["confidence"] == 0.91
    assert bundle.sections[0].metadata["language"] == "pt"


def test_google_vision_ocr_caches_results(monkeypatch, tmp_path):
    pdf_path = tmp_path / "blank.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n")

    class DummyPage:
        def extract_text(self):
            return ""

    class DummyReader:
        def __init__(self, fp):
            self.pages = [DummyPage()]

    monkeypatch.setitem(sys.modules, "pypdf", SimpleNamespace(PdfReader=DummyReader))

    class StubVisionOCR:
        def __init__(self):
            self.calls = 0
            self.provider_name = "google_vision"

        def __call__(self, path):
            self.calls += 1
            section = loader_module.DocumentSection(
                source=f"{path}:1",
                text="Texto OCR",
                metadata={"page": "1", "extraction_method": "ocr"},
            )
            return [section]

    stub_instance = StubVisionOCR()

    class StubFactory:
        @staticmethod
        def from_env(cache_dir=None):  # pylint: disable=unused-argument
            return stub_instance

    monkeypatch.setenv("GOOGLE_VISION_OCR_ENABLED", "1")
    monkeypatch.setattr(loader_module, "GoogleVisionOCR", StubFactory)

    document_loader = loader_module.DocumentLoader()
    document_loader.load(pdf_path)
    document_loader.load(pdf_path)

    assert stub_instance.calls == 1

