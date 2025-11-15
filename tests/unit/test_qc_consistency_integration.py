"""
Testes para integração de validação de consistência no QualityControlAgent.

Correção 2 do validador médico perito (Caso Haroldo, 02/Nov/2025).
"""

import pytest
from agents.quality_control_agent import QualityControlAgent
from agents.claude_extractor_agent import (
    MedicalData,
    PatientIdentification,
    AccidentInfo,
    MedicalDiagnosis
)


class TestQCConsistencyIntegration:
    """Testes de integração da validação de consistência."""

    def test_inconsistent_profession_flagged_as_critical(self):
        """Inconsistência de profissão deve ser flagada como CRÍTICA."""
        # Criar MedicalData mock
        medical_data = MedicalData(
            identificacao=PatientIdentification(
                nome="João Silva",
                cpf="123.456.789-00",
                sexo="M",
                profissao="serviços gerais",
                idade_atual=40,
                idade_epoca_acidente=35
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
            tratamentos=[],
            documentos_medicos=[],
            limitacoes_funcionais=[]
        )

        # Criar laudo com inconsistência (História: "serviços gerais" vs Discussão: "trabalho rural")
        laudo_inconsistente = """
1. INTRODUÇÃO
Análise pericial do Sr. João Silva.

3. HISTÓRICO
O periciando, Sr. João Silva, 35 anos à época, exercia a função de serviços gerais.
Foi vítima de acidente de moto em 17/12/2012.

4. EXAME ATUAL
Presença de material de síntese.

5. DISCUSSÃO TÉCNICA
O periciando atua com trabalho rural e apresenta limitações.

6. RESPOSTAS AOS QUESITOS
Resposta 1: Sim.

7. CONCLUSÃO
Considerando a profissão de serviços gerais, há redução laboral.
O Sr. João Silva FAZ JUS ao benefício conforme Lei 8.213/91 e Decreto 3.048/99.
"""

        # Executar QC
        qc_agent = QualityControlAgent()
        result = qc_agent.process({
            "medical_data": medical_data,
            "laudo_completo": laudo_inconsistente
        })

        assert result.success is True
        report = result.data

        # Verificar que inconsistência foi detectada
        assert report["passes_quality"] is False, \
            "Laudo com inconsistência não deveria passar no QC"

        # Verificar que há issue crítica
        critical_issues = report["critical_issues"]
        has_consistency_error = any(
            "INCONSISTÊNCIA" in issue.upper() and "PROFISSÃO" in issue.upper()
            for issue in critical_issues
        )

        assert has_consistency_error, \
            f"Deveria ter issue crítica de consistência. Issues: {critical_issues}"

        # Verificar penalidade no score
        assert report["score"] < 80, \
            "Score deveria ser < 80 devido à inconsistência crítica"

    def test_consistent_profession_passes(self):
        """Profissão consistente deve passar sem erros."""
        medical_data = MedicalData(
            identificacao=PatientIdentification(
                nome="João Silva",
                cpf="123.456.789-00",
                sexo="M",
                profissao="motorista",
                idade_atual=40,
                idade_epoca_acidente=35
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
            tratamentos=[],
            documentos_medicos=[],
            limitacoes_funcionais=[]
        )

        # Laudo consistente (motorista em todas as seções)
        laudo_consistente = """
1. INTRODUÇÃO
Análise pericial do Sr. João Silva.

2. METODOLOGIA UTILIZADA
Análise documental conforme Decreto 3.048/99.

3. HISTÓRICO
O periciando, Sr. João Silva, 35 anos à época, exercia a função de motorista.
Foi vítima de acidente de moto em 17/12/2012, sofrendo fratura de fêmur.

4. EXAME ATUAL
Presença de material de síntese (placa e parafusos) em membro inferior esquerdo.
Limitação de mobilidade articular de 30 graus.

5. DISCUSSÃO TÉCNICA
Considerando que exercia a função de motorista, atividade que demanda longos períodos
na posição sentada e movimentos repetitivos de pedais, as sequelas consolidadas
(limitação articular e presença de material de síntese permanente) impactam
significativamente a capacidade laboral.

6. RESPOSTAS AOS QUESITOS MÉDICO-PERICIAIS
Quesito 1: Há sequelas consolidadas? Resposta: Sim, limitação articular permanente.
Quesito 2: Há redução laboral? Resposta: Sim, redução parcial e permanente.

7. CONCLUSÃO
Para a profissão de motorista há redução parcial e permanente da capacidade
laborativa, em grau moderado (20-30%), caracterizando sequela consolidada
conforme Lei 8.213/91 e Anexo III do Decreto 3.048/99.
O Sr. João Silva FAZ JUS ao benefício de Auxílio-Acidente.
"""

        qc_agent = QualityControlAgent()
        result = qc_agent.process({
            "medical_data": medical_data,
            "laudo_completo": laudo_consistente
        })

        assert result.success is True
        report = result.data

        # Não deve ter erro de consistência
        critical_issues = report["critical_issues"]
        has_consistency_error = any(
            "INCONSISTÊNCIA" in issue.upper() and "PROFISSÃO" in issue.upper()
            for issue in critical_issues
        )

        assert not has_consistency_error, \
            f"Não deveria ter erro de consistência. Issues: {critical_issues}"
