"""
Testes para Fase 2 - Narrativa Histórica V3.5
"""

import pytest
from agents.history_agent_v3_5 import HistoryAgentV35
from agents.claude_extractor_agent import MedicalData, PatientIdentification, AccidentInfo, MedicalDiagnosis
from utils.medical_terminology import convert_to_medical_term, convert_text_to_medical


class TestMedicalTerminology:
    """Testa conversão de termos leigos para técnicos"""

    def test_anatomical_terms_conversion(self):
        """Converte termos anatômicos leigos"""
        assert convert_to_medical_term("canela", "anatomical") == "panturrilha"
        assert convert_to_medical_term("perna", "anatomical") == "membro inferior"
        assert convert_to_medical_term("braço", "anatomical") == "membro superior"

    def test_injury_terms_conversion(self):
        """Converte termos de lesões leigos"""
        assert convert_to_medical_term("quebrou", "injury") == "fraturou"
        assert convert_to_medical_term("machucou", "injury") == "lesionou"
        assert convert_to_medical_term("torceu", "injury") == "sofreu entorse"

    def test_procedure_terms_conversion(self):
        """Converte termos de procedimentos leigos"""
        assert convert_to_medical_term("colocou placa", "procedure") == "osteossíntese com placa"
        assert convert_to_medical_term("operou", "procedure") == "foi submetido a procedimento cirúrgico"

    def test_full_text_conversion(self):
        """Converte texto completo com múltiplos termos"""
        texto = "quebrou a canela direita"
        convertido = convert_text_to_medical(texto)
        assert "fraturou" in convertido
        assert "panturrilha" in convertido


class TestHistoryAgentV35:
    """Testa geração de histórico com 5 parágrafos"""

    def _create_sample_data(self) -> MedicalData:
        """Cria dados de amostra para testes"""
        data = MedicalData()
        data.identificacao = PatientIdentification(
            nome="Antonio Lima de Sousa",
            sexo="M",
            idade_atual=41,
            profissao="Lavrador"
        )
        data.acidente = AccidentInfo(
            data="15/03/2023",
            tipo="disparo acidental de arma de fogo",
            local="Córrego",
            circunstancias="ao retornar do banho em córrego"
        )
        data.diagnostico = MedicalDiagnosis(
            sequelas=["Perda de 80% do movimento da perna", "Atrofia muscular"],
            descricao_diagnostico="Lesão extensa em membro inferior direito"
        )
        data.tratamentos = ["tratamento cirúrgico", "uso de muletas por 6 meses"]
        data.limitacoes_funcionais = [
            "dificuldade de deambulação",
            "dificuldades para ficar em pé por longos períodos",
            "dor na região afetada"
        ]

        return data

    def test_history_generation_structure(self):
        """Testa estrutura básica do histórico gerado"""
        agent = HistoryAgentV35()
        data = self._create_sample_data()

        result = agent.process(data)

        assert result.success is True
        assert result.data is not None
        assert "3. HISTÓRICO" in result.data
        assert result.metadata["paragrafos"] == 5

    def test_history_no_placeholders(self):
        """Testa que não há placeholders no histórico"""
        agent = HistoryAgentV35()
        data = self._create_sample_data()

        result = agent.process(data)

        # Não deve ter placeholders
        assert "[" not in result.data
        assert "]" not in result.data

    def test_history_gender_consistency(self):
        """Testa concordância de gênero no histórico"""
        agent = HistoryAgentV35()
        data = self._create_sample_data()

        # Teste masculino
        data.identificacao.sexo = "M"
        result = agent.process(data)
        assert "O periciando" in result.data or "o periciando" in result.data
        assert "Sr. Antonio" in result.data

        # Teste feminino
        data.identificacao.nome = "Josefa Freitas dos Santos"
        data.identificacao.sexo = "F"
        result = agent.process(data)
        assert "A pericianda" in result.data or "a pericianda" in result.data
        assert "Sra. Josefa" in result.data

    def test_history_temporal_formatting(self):
        """Testa formatação de período temporal"""
        agent = HistoryAgentV35()
        data = self._create_sample_data()

        result = agent.process(data)

        # Deve incluir data do acidente
        assert "2023" in result.data or "há aproximadamente" in result.data.lower()

    def test_history_medical_terminology(self):
        """Testa uso de terminologia médica"""
        agent = HistoryAgentV35()
        data = self._create_sample_data()

        result = agent.process(data)

        # Verificar que termos técnicos estão presentes
        # "membro inferior" ao invés de "perna"
        # Não deve ter "canela" (termo leigo)
        assert "canela" not in result.data.lower() or "panturrilha" in result.data.lower()

    def test_history_five_paragraph_structure(self):
        """Testa estrutura de 5-8 parágrafos (V3.6: inclui validação documental)"""
        agent = HistoryAgentV35()
        data = self._create_sample_data()

        result = agent.process(data)

        # Contar parágrafos (dupla quebra de linha)
        paragrafos = [p.strip() for p in result.data.split('\n\n') if p.strip()]

        # V3.6: Pode ter 6-8 parágrafos (novo parágrafo de validação documental)
        assert 5 <= len(paragrafos) <= 9

    def test_history_accident_description_clean(self):
        """Testa que descrição de acidente não está fragmentada"""
        agent = HistoryAgentV35()
        data = self._create_sample_data()

        result = agent.process(data)

        # NÃO deve ter fragmento como "foi vítima de Ao retornar..."
        assert "foi vítima de Ao" not in result.data
        assert "foi vítima de ao" not in result.data

        # DEVE ter algo como "quando retornava" ou similar
        if "retornar" in result.data.lower():
            assert "quando" in result.data.lower() or "ao retornar" in result.data.lower()

    def test_history_professional_impact(self):
        """Testa que histórico NÃO menciona impacto laboral (V3.6: proibido pelo perito)"""
        agent = HistoryAgentV35()
        data = self._create_sample_data()

        result = agent.process(data)

        # V3.6: PROIBIDO mencionar capacidade laboral no histórico
        # Regra do perito: conclusões pertencem à Discussão/Conclusão
        assert "capacidade laboral" not in result.data.lower(), \
            "Histórico NÃO deve mencionar capacidade laboral (proibido pelo perito V3.6)"
