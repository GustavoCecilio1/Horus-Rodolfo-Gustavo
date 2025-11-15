"""Teste de integração offline para geração de DOCX com stubs determinísticos."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from docx import Document

import generate_laudo_v3 as gl
from agents.base_agent import AgentResult
from agents.claude_extractor_agent import (
    AccidentInfo,
    ChronologicalEvent,
    DocumentoMedico,
    MedicalData,
    MedicalDiagnosis,
    PatientIdentification,
)


def _build_medical_data(case_name: str) -> MedicalData:
    """Cria dados médicos estáveis para os stubs dos agentes."""

    identificacao = PatientIdentification(
        nome=case_name.replace("_", " ").title(),
        cpf="12345678900",
        idade_atual=47,
        idade_epoca_acidente=43,
        profissao="operador de máquinas",
        sexo="Masculino",
        data_nascimento="10/02/1978",
    )

    acidente = AccidentInfo(
        data="12/03/2022",
        tipo="Acidente de trabalho",
        local="Planta industrial",
        circunstancias="Queda de altura durante manutenção preventiva",
    )

    diagnostico = MedicalDiagnosis(
        cid_principal="S82.2",
        cid_secundarios=["M25.5"],
        descricao_diagnostico="Fratura da diáfise da tíbia com sequelas funcionais",
        sequelas=[
            "Limitação de movimento do joelho direito",
            "Redução de força muscular em membros inferiores",
        ],
    )

    cronologia = [
        ChronologicalEvent(data="12/03/2022", evento="Acidente com queda da plataforma"),
        ChronologicalEvent(data="13/03/2022", evento="Atendimento emergencial e imobilização"),
        ChronologicalEvent(data="22/03/2022", evento="Cirurgia ortopédica"),
        ChronologicalEvent(data="05/04/2022", evento="Início de fisioterapia supervisionada"),
    ]

    documentos = [
        DocumentoMedico(
            tipo="Laudo ortopédico",
            data="22/03/2022",
            profissional="Dr. Marcelo Silva",
            instituicao="Hospital São Lucas",
        )
    ]

    medical_data = MedicalData(
        identificacao=identificacao,
        acidente=acidente,
        diagnostico=diagnostico,
        cronologia=cronologia,
        tratamentos=["Imobilização gessada", "Fisioterapia intensiva"],
        exames_complementares=[
            {
                "tipo": "Radiografia de membro inferior direito",
                "data": "13/03/2022",
                "resultado": "Fratura com desalinhamento em 12º",
            }
        ],
        limitacoes_funcionais=[
            "Marcha claudicante",
            "Intolerância a ortostatismo prolongado",
        ],
        contexto_profissional="Atuava como operador de máquinas em linha de produção contínua.",
        documentos_medicos=documentos,
    )
    medical_data.metadata["source_case"] = case_name
    return medical_data


class _StubClaudeExtractorAgent:
    def __init__(self, *args, **kwargs):
        pass

    def execute(self, input_data: dict) -> AgentResult:
        documents = input_data.get("documents", [])
        pdf_path = documents[0] if documents else Path("caso_stub.pdf")
        medical_data = _build_medical_data(pdf_path.stem)
        metadata = {
            "tokens": {"total": 1024},
            "completeness": "alta",
            "completeness_detail": {"missing_fields": []},
            "source_documents": [
                {"source": pdf_path.name, "extraction_method": "text"}
            ],
            "raw_text_characters": 4800,
        }
        return AgentResult(success=True, data=medical_data, metadata=metadata)


class _StubHistoryAgent:
    def __init__(self, *args, **kwargs):
        pass

    def process(self, medical_data: MedicalData) -> AgentResult:
        texto = (
            "3. HISTÓRICO DO CASO\n\n"
            "Parágrafo 1: O periciando relata acidente ocupacional em 12/03/2022, "
            "com queda de plataforma elevada durante atividade de manutenção preventiva.\n\n"
            "Parágrafo 2: Após o evento, houve atendimento emergencial, imobilização e "
            "posterior intervenção cirúrgica para estabilização da fratura.\n\n"
            "Parágrafo 3: O tratamento incluiu fisioterapia intensiva com foco em "
            "restauração de mobilidade e força muscular.\n\n"
            "Parágrafo 4: Documentação médica comprova evolução favorável, "
            "porém com sequelas funcionais residuais.\n\n"
            "Parágrafo 5: O contexto laboral exige esforços físicos moderados a intensos, "
            "potencializando impacto das limitações atuais."
        )
        return AgentResult(success=True, data=texto, metadata={"paragrafos": 5})


class _StubPhysicalExamAgent:
    def __init__(self, *args, **kwargs):
        pass

    def execute(self, medical_data: MedicalData) -> AgentResult:
        texto = (
            "4. EXAME FÍSICO ATUAL\n\n"
            "- Estado Geral: Paciente orientado, cooperativo.\n"
            "- Membro Inferior Direito: Limitação de flexão em 35º, dor à palpação tibial.\n"
            "- Marcha: Claudicante, com apoio compensatório contralateral.\n"
            "- Força muscular: Grau 3/5 para dorsiflexão."
        )
        metadata = {"tokens": {"input": 150, "output": 210}, "palavras": 78}
        return AgentResult(success=True, data=texto, metadata=metadata)


class _StubTechnicalDiscussionAgent:
    def __init__(self, *args, **kwargs):
        pass

    def execute(self, medical_data: MedicalData) -> AgentResult:
        texto = (
            "5. DISCUSSÃO TÉCNICA\n\n"
            "A limitação funcional decorre diretamente da fratura da diáfise da tíbia, "
            "mantendo nexo causal com o acidente de trabalho descrito. As demandas "
            "operacionais do cargo exigem ortostatismo prolongado e esforço repetitivo, "
            "incompatíveis com a sequela consolidada."
        )
        metadata = {"tokens": {"input": 120, "output": 260}, "palavras": 96}
        return AgentResult(success=True, data=texto, metadata=metadata)


class _StubQuestionnaireAgent:
    def __init__(self, *args, **kwargs):
        pass

    def execute(self, payload: dict) -> AgentResult:
        texto = (
            "6. RESPOSTAS AOS QUESITOS MÉDICO-PERICIAIS\n\n"
            "1) O acidente descrito está comprovado? Sim, conforme CAT e relatório cirúrgico.\n"
            "2) Há sequelas permanentes? Sim, limitação de amplitude e força no joelho direito."
        )
        metadata = {
            "tokens": {"input": 90, "output": 180},
            "palavras": 64,
            "num_quesitos": 10,
        }
        return AgentResult(success=True, data=texto, metadata=metadata)


class _StubQualityControlAgent:
    def __init__(self, *args, **kwargs):
        self._calls = 0

    def execute(self, payload: dict) -> AgentResult:
        self._calls += 1
        if self._calls == 1:
            data = {
                "status": "REVISAR",
                "score": 88,
                "critical_issues": [
                    "Detalhar melhor impactos funcionais na seção 4",
                ],
                "warnings": ["Ajustar reforço de nexo causal"],
                "suggestions": ["Adicionar nota de refinamento"],
                "timestamp": "2025-11-05T10:00:00-03:00",
            }
            metadata = {"passes_quality": False}
        else:
            data = {
                "status": "APROVADO",
                "score": 92,
                "critical_issues": [],
                "warnings": [],
                "suggestions": ["Documento apto para assinatura"],
                "timestamp": "2025-11-05T10:05:00-03:00",
            }
            metadata = {"passes_quality": True}

        return AgentResult(success=True, data=data, metadata=metadata)


class _StubRefinementAgent:
    def __init__(self, *args, **kwargs):
        pass

    def process(self, payload: dict) -> AgentResult:
        laudo_text = payload.get("laudo_text", "")
        refinado = (
            laudo_text
            + "\n\n[Refinamento automático aplicado: terminologia e estrutura revisadas.]"
        )
        metadata = {
            "fixes_applied": ["Ajuste terminológico", "Refino de estrutura"],
            "processing_time": 0.05,
            "problems_found": 1,
            "problems_fixable": 1,
            "validation_passed": True,
        }
        return AgentResult(success=True, data=refinado, metadata=metadata)


@pytest.mark.integration
@pytest.mark.docx
def test_docx_generation_offline(monkeypatch, tmp_path):
    """Garante geração estável de DOCX usando entrada real e agentes mockados."""

    monkeypatch.setenv("GOOGLE_VISION_OCR_FORCE", "0")
    monkeypatch.setenv("HORUS_OCR_CACHE_DIR", str(tmp_path / "ocr_cache"))

    monkeypatch.setattr(gl, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(gl, "ClaudeExtractorAgent", _StubClaudeExtractorAgent)
    monkeypatch.setattr(gl, "HistoryAgentV35", _StubHistoryAgent)
    monkeypatch.setattr(gl, "PhysicalExamAgent", _StubPhysicalExamAgent)
    monkeypatch.setattr(gl, "TechnicalDiscussionAgentV2", _StubTechnicalDiscussionAgent)
    monkeypatch.setattr(gl, "QuestionnaireAgent", _StubQuestionnaireAgent)
    monkeypatch.setattr(gl, "QualityControlAgent", _StubQualityControlAgent)
    monkeypatch.setattr(gl, "RefinementAgent", _StubRefinementAgent)

    input_dir = Path("data/input/_doc_cases")
    assert input_dir.exists(), "Diretório de casos de teste não encontrado"

    pdf_files = sorted(input_dir.glob("*.pdf"))
    assert pdf_files, "Nenhum PDF disponível em data/input/_doc_cases"

    resultados = []

    for pdf_path in pdf_files:
        resultado = gl.generate_laudo_v3(
            pdf_path,
            generate_docx=True,
            auto_quesitos=False,
            minimal_output=False,
        )

        assert resultado["success"] is True
        assert "[Refinamento automático aplicado" in resultado["laudo_text"]
        resultados.append(resultado)

        txt_path = Path(resultado["output_path"])
        docx_path = Path(resultado["docx_path"])
        summary_path = Path(resultado["ocr_summary_path"])

        assert txt_path.exists()
        assert docx_path.exists()
        assert summary_path.exists()

        documento = Document(docx_path)
        corpo_texto = "\n".join(par.text for par in documento.paragraphs)

        assert "LAUDO MÉDICO PERICIAL" in corpo_texto
        assert "4. EXAME FÍSICO ATUAL" in corpo_texto

        titulo_ocorrencias = corpo_texto.count("LAUDO MÉDICO PERICIAL")
        assert 1 <= titulo_ocorrencias <= 2

        if len(documento.sections) > 1:
            for section in documento.sections[1:]:
                header_text = "\n".join(p.text for p in section.header.paragraphs)
                assert "LAUDO MÉDICO PERICIAL" not in header_text

        metadata = resultado["metadata"]
        assert metadata["quality_score"] == 92
        assert metadata["quality_status"] == "APROVADO"

    # Confirma que todos os casos foram processados
    nomes_processados = {Path(r["output_path"]).stem for r in resultados}
    for pdf_path in pdf_files:
        esperado_prefix = f"LAUDO_{pdf_path.stem.replace(' ', '_')}".lower()
        assert any(stem.lower().startswith(esperado_prefix) for stem in nomes_processados)

