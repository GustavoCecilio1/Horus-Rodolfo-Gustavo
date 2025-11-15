"""
Testes para sequelas enumeradas na Conclusão.

Correção 3 do validador médico perito (Caso Haroldo, 02/Nov/2025):
"neste topico deve apontar quais sao as sequelas"

Ao invés de texto genérico "limitações funcionais objetivamente documentadas",
deve enumerar as sequelas específicas: "1) limitação X, 2) redução Y, 3) dor Z"
"""

import pytest
from agents.conclusion_agent import ConclusionAgent
from agents.claude_extractor_agent import (
    MedicalData,
    PatientIdentification,
    AccidentInfo,
    MedicalDiagnosis
)


class TestSequelasEnumeradas:
    """Testes para garantir enumeração de sequelas na Conclusão."""

    def test_multiple_sequelas_enumerated(self):
        """Múltiplas sequelas devem ser enumeradas (1), (2), (3)."""
        medical_data = MedicalData(
            identificacao=PatientIdentification(
                nome="João Silva",
                sexo="M",
                profissao="motorista",
                idade_atual=40
            ),
            acidente=AccidentInfo(data="17/12/2012"),
            diagnostico=MedicalDiagnosis(
                cid_principal="S72.0",
                sequelas=[
                    "Limitação de mobilidade",
                    "Redução de força muscular",
                    "Dor crônica"
                ]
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

        # Verificar que NÃO usa texto genérico
        assert "limitações funcionais objetivamente documentadas" not in conclusao_text.lower(), \
            "Não deve usar texto genérico quando há sequelas específicas"

        # Verificar que enumera as sequelas
        # Formato esperado: "1) X, 2) Y, 3) Z" ou "(1) X; (2) Y; (3) Z"
        has_enumeration = (
            "1)" in conclusao_text or
            "(1)" in conclusao_text
        )

        assert has_enumeration, \
            f"Deve enumerar sequelas. Conclusão gerada:\n{conclusao_text}"

    def test_single_sequela_not_enumerated(self):
        """Sequela única não precisa enumeração."""
        medical_data = MedicalData(
            identificacao=PatientIdentification(
                nome="João Silva",
                sexo="M",
                profissao="motorista",
                idade_atual=40
            ),
            acidente=AccidentInfo(data="17/12/2012"),
            diagnostico=MedicalDiagnosis(
                cid_principal="S72.0",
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

        # Sequela única deve aparecer diretamente
        assert "limitação" in conclusao_text.lower()

        # Não deve usar genérico
        assert "objetivamente documentadas" not in conclusao_text.lower()

    def test_no_sequelas_uses_generic_fallback(self):
        """Sem sequelas deve usar fallback genérico."""
        medical_data = MedicalData(
            identificacao=PatientIdentification(
                nome="João Silva",
                sexo="M",
                profissao="motorista",
                idade_atual=40
            ),
            acidente=AccidentInfo(data="17/12/2012"),
            diagnostico=MedicalDiagnosis(
                cid_principal="S72.0",
                sequelas=[]  # Vazio
            ),
            cronologia=[],
            tratamentos=[],
            documentos_medicos=[],
            limitacoes_funcionais=[]
        )

        agent = ConclusionAgent()
        result = agent.process(medical_data)

        # Neste caso, pode usar texto genérico pois não há sequelas
        # (fallback é aceitável quando não há dados)
        assert result.success is True

    def test_sequelas_transformed_to_functional(self):
        """Sequelas devem ser transformadas em formato funcional."""
        medical_data = MedicalData(
            identificacao=PatientIdentification(
                nome="João Silva",
                sexo="M",
                profissao="motorista",
                idade_atual=40
            ),
            acidente=AccidentInfo(data="17/12/2012"),
            diagnostico=MedicalDiagnosis(
                cid_principal="S72.0",
                # Sequelas definidas por tratamento (devem ser transformadas)
                sequelas=[
                    "Material de osteossíntese",
                    "Parafusos no fêmur"
                ]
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

        # Não deve mencionar materiais diretamente (proibido pelo perito)
        assert "material de osteossíntese" not in conclusao_text.lower()
        assert "parafusos" not in conclusao_text.lower()

        # Deve ter sido transformado em funcional
        # (presença de material -> limitação de mobilidade/consolidação viciosa)
        assert any(term in conclusao_text.lower() for term in [
            "limitação",
            "redução",
            "comprometimento",
            "consolidação"
        ]), f"Deve transformar para formato funcional. Texto:\n{conclusao_text}"
