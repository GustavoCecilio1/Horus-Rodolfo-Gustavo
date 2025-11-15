"""
Testes TDD para pipeline.reporters.OCRReporter

Valida geração correta de relatórios de extração OCR.
"""

import pytest
from pathlib import Path
from types import SimpleNamespace

from pipeline.reporters import OCRReporter


@pytest.fixture
def tmp_output_dir(tmp_path):
    """Diretório temporário para outputs."""
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    return output_dir


@pytest.fixture
def basic_medical_data():
    """Dados médicos básicos para testes."""
    return SimpleNamespace(
        identificacao=SimpleNamespace(
            nome="João da Silva",
            cpf="12345678901",
            sexo="M",
            idade_atual=45,
            idade_epoca_acidente=43,
            profissao="Motorista",
            data_nascimento="01/01/1980"
        ),
        acidente=SimpleNamespace(
            data="15/06/2023",
            tipo="Acidente de trabalho",
            local="Rodovia BR-101",
            circunstancias="Colisão traseira"
        ),
        diagnostico=SimpleNamespace(
            cid_principal="S06.0",
            cid_secundarios=["S22.0", "M54.5"],
            descricao_diagnostico="Traumatismo cranioencefálico leve"
        ),
        cronologia=[
            SimpleNamespace(data="15/06/2023", evento="Acidente de trânsito"),
            SimpleNamespace(data="16/06/2023", evento="Atendimento emergencial")
        ],
        tratamentos=["Repouso", "Analgésicos"],
        exames_complementares=[
            {"tipo": "TC crânio", "data": "16/06/2023", "resultado": "Sem alterações"}
        ],
        documentos_medicos=[
            SimpleNamespace(
                tipo="Atestado médico",
                data="20/06/2023",
                profissional="Dr. Silva CRM 12345",
                instituicao="Hospital Central"
            )
        ]
    )


def test_ocr_reporter_initializes():
    """Testa inicialização do reporter."""
    reporter = OCRReporter()
    assert reporter is not None


def test_ocr_reporter_generates_summary_file(tmp_output_dir, basic_medical_data):
    """Testa geração do arquivo de sumário."""
    reporter = OCRReporter()

    result_path = reporter.generate(
        medical_data=basic_medical_data,
        output_dir=tmp_output_dir,
        base_filename="JOAO_DA_SILVA",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata={}
    )

    assert result_path.exists()
    assert result_path.name == "OCR_SUMMARY_JOAO_DA_SILVA_20231115_140500.txt"
    assert result_path.parent == tmp_output_dir


def test_ocr_reporter_includes_header(tmp_output_dir, basic_medical_data):
    """Testa inclusão do cabeçalho no relatório."""
    reporter = OCRReporter()

    result_path = reporter.generate(
        medical_data=basic_medical_data,
        output_dir=tmp_output_dir,
        base_filename="JOAO_DA_SILVA",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata={}
    )

    content = result_path.read_text(encoding='utf-8')

    assert "RELATÓRIO DE EXTRAÇÃO OCR" in content
    assert "=" * 70 in content
    assert "Arquivo de origem: teste.pdf" in content


def test_ocr_reporter_includes_identification_data(tmp_output_dir, basic_medical_data):
    """Testa inclusão dos dados de identificação."""
    reporter = OCRReporter()

    result_path = reporter.generate(
        medical_data=basic_medical_data,
        output_dir=tmp_output_dir,
        base_filename="JOAO_DA_SILVA",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata={}
    )

    content = result_path.read_text(encoding='utf-8')

    assert "[DADOS DE IDENTIFICAÇÃO]" in content
    assert "- Nome: João da Silva" in content
    assert "- CPF: 12345678901" in content
    assert "- Sexo: M" in content
    assert "- Idade atual: 45" in content
    assert "(à época do acidente: 43 anos)" in content
    assert "- Profissão: Motorista" in content
    assert "- Data de nascimento: 01/01/1980" in content


def test_ocr_reporter_includes_event_data(tmp_output_dir, basic_medical_data):
    """Testa inclusão dos dados do evento."""
    reporter = OCRReporter()

    result_path = reporter.generate(
        medical_data=basic_medical_data,
        output_dir=tmp_output_dir,
        base_filename="JOAO_DA_SILVA",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata={}
    )

    content = result_path.read_text(encoding='utf-8')

    assert "[DADOS DO EVENTO]" in content
    assert "- Data do evento: 15/06/2023" in content
    assert "- Tipo do evento: Acidente de trabalho" in content
    assert "- Local: Rodovia BR-101" in content
    assert "- Circunstâncias: Colisão traseira" in content


def test_ocr_reporter_includes_diagnosis_data(tmp_output_dir, basic_medical_data):
    """Testa inclusão dos dados do diagnóstico."""
    reporter = OCRReporter()

    result_path = reporter.generate(
        medical_data=basic_medical_data,
        output_dir=tmp_output_dir,
        base_filename="JOAO_DA_SILVA",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata={}
    )

    content = result_path.read_text(encoding='utf-8')

    assert "[DIAGNÓSTICO]" in content
    assert "- CID principal: S06.0" in content
    assert "- CIDs secundários: S22.0, M54.5" in content
    assert "- Descrição diagnóstica: Traumatismo cranioencefálico leve" in content


def test_ocr_reporter_includes_chronology(tmp_output_dir, basic_medical_data):
    """Testa inclusão da cronologia."""
    reporter = OCRReporter()

    result_path = reporter.generate(
        medical_data=basic_medical_data,
        output_dir=tmp_output_dir,
        base_filename="JOAO_DA_SILVA",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata={}
    )

    content = result_path.read_text(encoding='utf-8')

    assert "[CRONOLOGIA (trechos principais)]" in content
    assert "- 15/06/2023: Acidente de trânsito" in content
    assert "- 16/06/2023: Atendimento emergencial" in content


def test_ocr_reporter_handles_empty_chronology(tmp_output_dir):
    """Testa tratamento de cronologia vazia."""
    medical_data = SimpleNamespace(
        identificacao=SimpleNamespace(nome="Teste", cpf=None, sexo=None, idade_atual=None,
                                      idade_epoca_acidente=None, profissao=None, data_nascimento=None),
        acidente=SimpleNamespace(data=None, tipo=None, local=None, circunstancias=None),
        diagnostico=SimpleNamespace(cid_principal=None, cid_secundarios=[], descricao_diagnostico=None),
        cronologia=[],
        tratamentos=[],
        exames_complementares=[],
        documentos_medicos=[]
    )

    reporter = OCRReporter()

    result_path = reporter.generate(
        medical_data=medical_data,
        output_dir=tmp_output_dir,
        base_filename="TESTE",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata={}
    )

    content = result_path.read_text(encoding='utf-8')

    assert "- ⚠️ Cronologia não identificada" in content
    assert "[ALERTAS]" in content
    assert "Estrutura de cronologia vazia" in content


def test_ocr_reporter_includes_ocr_metadata(tmp_output_dir, basic_medical_data):
    """Testa inclusão de metadados do OCR."""
    reporter = OCRReporter()

    ocr_metadata = {
        "ocr_provider": "Google Vision",
        "ocr_pages": 5,
        "confidence": 0.95,
        "ocr_cost_usd": 0.0075,
        "languages": ["pt", "en"]
    }

    result_path = reporter.generate(
        medical_data=basic_medical_data,
        output_dir=tmp_output_dir,
        base_filename="JOAO_DA_SILVA",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata=ocr_metadata,
        source_documents=None,
        extraction_metadata={}
    )

    content = result_path.read_text(encoding='utf-8')

    assert "[DETALHES DO OCR]" in content
    assert "- Provedor: Google Vision" in content
    assert "- Páginas OCR: 5" in content
    assert "- Confiança média informada: 0.950" in content
    assert "- Custo estimado: $0.0075" in content
    assert "- Idiomas detectados: pt, en" in content


def test_ocr_reporter_includes_extraction_tokens(tmp_output_dir, basic_medical_data):
    """Testa inclusão de tokens da extração."""
    reporter = OCRReporter()

    extraction_metadata = {
        "tokens": {
            "input": 1500,
            "output": 500,
            "total": 2000
        }
    }

    result_path = reporter.generate(
        medical_data=basic_medical_data,
        output_dir=tmp_output_dir,
        base_filename="JOAO_DA_SILVA",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata=extraction_metadata
    )

    content = result_path.read_text(encoding='utf-8')

    assert "- Tokens Claude (total): 2,000" in content


def test_ocr_reporter_handles_missing_fields(tmp_output_dir):
    """Testa tratamento de campos ausentes."""
    medical_data = SimpleNamespace(
        identificacao=SimpleNamespace(
            nome=None,
            cpf=None,
            sexo=None,
            idade_atual=None,
            idade_epoca_acidente=None,
            profissao=None,
            data_nascimento=None
        ),
        acidente=SimpleNamespace(data=None, tipo=None, local=None, circunstancias=None),
        diagnostico=SimpleNamespace(cid_principal=None, cid_secundarios=[], descricao_diagnostico=None),
        cronologia=[],
        tratamentos=[],
        exames_complementares=[],
        documentos_medicos=[]
    )

    reporter = OCRReporter()

    result_path = reporter.generate(
        medical_data=medical_data,
        output_dir=tmp_output_dir,
        base_filename="TESTE",
        timestamp="20231115_140500",
        pdf_name="teste.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata={}
    )

    content = result_path.read_text(encoding='utf-8')

    assert "[ALERTAS]" in content
    assert "Nome ausente" in content
    assert "CPF não reconhecido pelo OCR" in content
    assert "Sexo ausente" in content


def test_ocr_reporter_works_with_legacy_mocks(tmp_output_dir):
    """Testa compatibilidade com mocks legados (sem documentos_medicos)."""
    # SimpleNamespace sem documentos_medicos (mock legado)
    medical_data = SimpleNamespace(
        identificacao=SimpleNamespace(
            nome="Teste Legacy",
            cpf="11111111111",
            sexo="F",
            idade_atual=30,
            idade_epoca_acidente=28,
            profissao="Enfermeira",
            data_nascimento="10/05/1993"
        ),
        acidente=SimpleNamespace(
            data="01/01/2021",
            tipo="Queda",
            local="Hospital",
            circunstancias="Escorregou"
        ),
        diagnostico=SimpleNamespace(
            cid_principal="S80.0",
            cid_secundarios=[],
            descricao_diagnostico="Contusão joelho"
        ),
        cronologia=[],
        tratamentos=[],
        exames_complementares=[]
        # NOTA: sem documentos_medicos (campo adicionado em V3.8)
    )

    reporter = OCRReporter()

    # Deve funcionar sem AttributeError (defensive programming)
    result_path = reporter.generate(
        medical_data=medical_data,
        output_dir=tmp_output_dir,
        base_filename="TESTE_LEGACY",
        timestamp="20231115_140500",
        pdf_name="teste_legacy.pdf",
        ocr_metadata={},
        source_documents=None,
        extraction_metadata={}
    )

    assert result_path.exists()
    content = result_path.read_text(encoding='utf-8')
    assert "- Nome: Teste Legacy" in content
    assert "[DOCUMENTOS MÉDICOS REGISTRADOS]" in content
    assert "- ⚠️ Nenhum documento médico estruturado" in content
