"""
Testes para nexo causal detalhado na Conclusão.

Correção 4 do validador médico perito (Caso Haroldo, 02/Nov/2025):
"relacionar de forma mais direta, informando qual a relação da lesão com o acidente"

Ao invés de texto vago "Relação direta com o acidente de trabalho",
deve detalhar o mecanismo: acidente → lesão → tratamento → sequela.
"""

import pytest
from agents.conclusion_agent import ConclusionAgent
from agents.claude_extractor_agent import (
    MedicalData,
    PatientIdentification,
    AccidentInfo,
    MedicalDiagnosis
)


class TestNexoCausalDetalhado:
    """Testes para garantir nexo causal detalhado na Conclusão."""

    def test_nexo_causal_shows_mechanism(self):
        """Nexo causal deve mostrar mecanismo: acidente → lesão → tratamento → sequela."""
        medical_data = MedicalData(
            identificacao=PatientIdentification(
                nome="João Silva",
                sexo="M",
                profissao="motorista",
                idade_atual=40
            ),
            acidente=AccidentInfo(
                data="17/12/2012",
                tipo="Acidente de moto"
            ),
            diagnostico=MedicalDiagnosis(
                cid_principal="S72.0",
                descricao_diagnostico="Fratura de fêmur",
                sequelas=["Limitação de mobilidade articular"]
            ),
            cronologia=[],
            tratamentos=[],
            documentos_medicos=[],
            limitacoes_funcionais=[]
        )

        agent = ConclusionAgent()
        result = agent.process(medical_data)

        assert result.success is True
        conclusao_text = result.data

        # Verificar que NÃO usa texto vago
        assert "relação direta com o acidente de trabalho" not in conclusao_text.lower(), \
            "Não deve usar texto vago genérico"

        # Verificar que mostra elementos da cadeia causal
        # Deve mencionar: acidente, lesão, sequela
        assert "acidente" in conclusao_text.lower() or "evento" in conclusao_text.lower()
        assert "17/12/2012" in conclusao_text or "2012" in conclusao_text
        assert "fratura" in conclusao_text.lower() or "lesão" in conclusao_text.lower()

        # Verificar que usa setas (→) ou equivalente para mostrar sequência
        has_causal_chain = (
            "→" in conclusao_text or
            "->" in conclusao_text or
            "resultou" in conclusao_text.lower() or
            "sequela consolidada" in conclusao_text.lower()
        )

        assert has_causal_chain, \
            f"Deve mostrar cadeia causal clara. Conclusão:\n{conclusao_text}"

    def test_nexo_causal_with_treatment_details(self):
        """Nexo causal deve incluir tratamentos quando disponíveis."""
        # Mock de um Treatment object
        class MockTreatment:
            def __init__(self, descricao):
                self.descricao = descricao

        medical_data = MedicalData(
            identificacao=PatientIdentification(
                nome="João Silva",
                sexo="M",
                profissao="motorista",
                idade_atual=40
            ),
            acidente=AccidentInfo(
                data="17/12/2012",
                tipo="Acidente de moto"
            ),
            diagnostico=MedicalDiagnosis(
                cid_principal="S72.0",
                descricao_diagnostico="Fratura de fêmur",
                sequelas=["Limitação de mobilidade"]
            ),
            cronologia=[],
            tratamentos=[
                MockTreatment("Osteossíntese com placa e parafusos"),
                MockTreatment("Fisioterapia")
            ],
            documentos_medicos=[],
            limitacoes_funcionais=[]
        )

        agent = ConclusionAgent()
        result = agent.process(medical_data)

        assert result.success is True
        conclusao_text = result.data

        # Deve mencionar tratamento
        assert "tratamento" in conclusao_text.lower() or "osteossíntese" in conclusao_text.lower(), \
            "Deve incluir informação sobre tratamentos quando disponíveis"

    def test_nexo_causal_minimal_data(self):
        """Nexo causal deve funcionar mesmo com dados mínimos."""
        medical_data = MedicalData(
            identificacao=PatientIdentification(
                nome="João Silva",
                sexo="M",
                profissao="motorista",
                idade_atual=40
            ),
            acidente=AccidentInfo(data="17/12/2012"),  # Sem tipo
            diagnostico=MedicalDiagnosis(
                cid_principal="S72.0",
                sequelas=["Limitação funcional"]
            ),
            cronologia=[],
            tratamentos=[],
            documentos_medicos=[],
            limitacoes_funcionais=[]
        )

        agent = ConclusionAgent()
        result = agent.process(medical_data)

        # Deve gerar conclusão mesmo sem todos os detalhes
        assert result.success is True
        conclusao_text = result.data

        # Deve ter pelo menos data e sequela
        assert "2012" in conclusao_text
        assert "limitação" in conclusao_text.lower() or "sequela" in conclusao_text.lower()
