"""
Testes para o RefinementAgent - V3.8
Agente de refinamento pós-QC para melhorar laudos

Author: Dr. Rodolfo Cecílio Filho
Date: 01/11/2025
Version: 1.0
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from agents.refinement_agent import RefinementAgent, AgentResult


class TestRefinementAgent:
    """Testes TDD para o RefinementAgent"""

    @pytest.fixture
    def mock_client(self):
        """Mock do cliente Claude API"""
        return Mock()

    @pytest.fixture
    def agent(self, mock_client):
        """Instância do RefinementAgent para testes"""
        return RefinementAgent(mock_client)

    @pytest.fixture
    def sample_qc_report(self):
        """QC Report exemplo com problemas comuns"""
        return """
        🎯 Análise de Qualidade do Laudo

        Score: 58/100

        ❌ PROBLEMA: Seção 4 (EXAME DO PERICIANDO) ausente ou fora do padrão
        ❌ PROBLEMA: Descrição genérica em "lesões não especificadas"
        ❌ PROBLEMA: Laudo incompleto - termina abruptamente na questão 6
        ❌ PROBLEMA: Percentual muito amplo: "25-40%" (deve ser mais específico)
        ⚠️ AVISO: CID não mencionado no texto principal
        """

    @pytest.fixture
    def sample_medical_data(self):
        """Medical Data exemplo com dados extraídos"""
        return {
            "cpf": "123.456.789-00",
            "nome": "José da Silva",
            "idade_atual": 45,
            "profissao": "Pedreiro",
            "cid_principal": "M511",
            "data_acidente": "15/03/2020",
            "lesoes": "lombalgia com irradiação para membros inferiores",
            "exame_fisico": {
                "inspecao": "marcha antálgica",
                "palpacao": "dor à palpação da região lombar",
                "mobilidade": "limitação de flexão do tronco",
                "forca": "4/5 em MMII",
                "lasegue": "positivo bilateralmente"
            }
        }

    @pytest.fixture
    def sample_laudo_v1(self):
        """Laudo v1 com problemas para refinar"""
        return """1. CAPA
LAUDO MÉDICO PERICIAL
Dr. João Silva - CRM 12345

2. INTERESSADO
● INTERESSADO: José da Silva
● CPF: 123.456.789-00

3. INTRODUÇÃO
Trata-se de laudo médico pericial elaborado com base na análise...

4. METODOLOGIA
1. Análise documental
2. Exame clínico
3. Análise pericial

5. HISTÓRICO
O periciando apresenta histórico de lesões não especificadas decorrentes de acidente...

6. DISCUSSÃO
O caso apresenta características típicas de comprometimento funcional...

7. QUESTÕES PERTINENTES
1. O periciando apresenta sequelas? Sim, apresenta sequelas.
2. Qual o percentual? Entre 25-40% de comprometimento.
3. [Questões 3-6 respondidas...]
[Laudo interrompido]"""

    # ============== TESTES DE PARSING QC REPORT ==============

    def test_parse_qc_problems_extrai_problemas_corretamente(self, agent, sample_qc_report):
        """Testa extração de problemas do QC Report"""
        problems = agent._parse_qc_problems(sample_qc_report)

        assert len(problems) == 4  # 4 problemas, não conta avisos
        assert "Seção 4" in problems[0]
        assert "Descrição genérica" in problems[1]
        assert "Laudo incompleto" in problems[2]
        assert "Percentual muito amplo" in problems[3]

    def test_parse_qc_problems_ignora_avisos(self, agent):
        """Testa que avisos (⚠️) não são tratados como problemas críticos"""
        qc_text = """
        ❌ PROBLEMA: Erro crítico
        ⚠️ AVISO: Apenas um aviso
        """
        problems = agent._parse_qc_problems(qc_text)

        assert len(problems) == 1
        assert "Erro crítico" in problems[0]

    # ============== TESTES DE CLASSIFICAÇÃO ==============

    def test_classify_problems_separa_corrigiveis_e_nao_corrigiveis(self, agent):
        """Testa classificação: corrigível vs requer dados"""
        problems = [
            "Seção 4 ausente",
            "Descrição genérica",
            "CPF não informado",
            "CID ausente no documento",
            "Laudo incompleto",
            "Percentual muito amplo"
        ]

        fixable, requires_data = agent._classify_problems(problems)

        # Corrigíveis (formatação/redação)
        assert "Seção 4 ausente" in fixable
        assert "Descrição genérica" in fixable
        assert "Laudo incompleto" in fixable
        assert "Percentual muito amplo" in fixable

        # Requerem dados (não pode inventar)
        assert "CPF não informado" in requires_data
        assert any("CID" in item for item in requires_data)  # CID deve estar em requires_data

    # ============== TESTES DE VALIDAÇÃO ANTI-INVENÇÃO ==============

    def test_invented_data_detecta_cpf_inventado(self, agent, sample_medical_data):
        """Testa detecção de CPF inventado"""
        laudo_v2 = """
        ● CPF: 999.888.777-66  # INVENTADO!
        """

        assert agent._invented_data(laudo_v2, sample_medical_data) == True

    def test_invented_data_detecta_cid_inventado(self, agent, sample_medical_data):
        """Testa detecção de CID inventado"""
        laudo_v2 = """
        Diagnóstico: CID M999  # INVENTADO!
        """

        assert agent._invented_data(laudo_v2, sample_medical_data) == True

    def test_invented_data_detecta_data_inventada(self, agent, sample_medical_data):
        """Testa detecção de data inventada"""
        laudo_v2 = """
        Data do acidente: 31/12/2025  # INVENTADA!
        """

        assert agent._invented_data(laudo_v2, sample_medical_data) == True

    def test_invented_data_aceita_dados_corretos(self, agent, sample_medical_data):
        """Testa que dados corretos não são bloqueados"""
        laudo_v2 = f"""
        ● CPF: {sample_medical_data['cpf']}
        ● CID: {sample_medical_data['cid_principal']}
        ● Data: {sample_medical_data['data_acidente']}
        """

        assert agent._invented_data(laudo_v2, sample_medical_data) == False

    # ============== TESTES DE PROMPT DE REFINAMENTO ==============

    def test_build_refinement_prompt_inclui_regras_criticas(self, agent):
        """Testa que o prompt inclui regras anti-invenção"""
        prompt = agent._build_refinement_prompt(
            "Laudo texto",
            ["Seção 4 ausente"],
            {"cpf": "123.456.789-00"}
        )

        assert "NÃO invente" in prompt
        assert "NÃO crie dados" in prompt
        assert "APENAS" in prompt  # Verifica que usa APENAS no contexto
        assert "dados médicos disponíveis" in prompt.lower()

    # ============== TESTES DO PROCESSO COMPLETO ==============

    @patch('agents.refinement_agent.RefinementAgent._call_api')
    def test_process_refinamento_bem_sucedido(
        self, mock_api, agent, sample_laudo_v1, sample_qc_report, sample_medical_data
    ):
        """Testa refinamento bem-sucedido"""
        # Mock da resposta da API
        refined_laudo = sample_laudo_v1.replace(
            "lesões não especificadas",
            "lombalgia com irradiação para membros inferiores"
        ).replace(
            "Entre 25-40%",
            "30-35%"
        )
        mock_api.return_value = refined_laudo

        # Executa refinamento
        result = agent.process({
            "laudo_text": sample_laudo_v1,
            "qc_report": sample_qc_report,
            "medical_data": sample_medical_data
        })

        assert result.success == True
        assert result.data is not None
        assert "lombalgia com irradiação" in result.data
        assert "30-35%" in result.data
        assert result.metadata["fixes_applied"] is not None

    @patch('agents.refinement_agent.RefinementAgent._call_api')
    def test_process_bloqueia_dados_inventados(
        self, mock_api, agent, sample_laudo_v1, sample_qc_report, sample_medical_data
    ):
        """Testa bloqueio quando dados são inventados"""
        # Mock retorna laudo com CPF inventado
        refined_with_fake_data = sample_laudo_v1.replace(
            "123.456.789-00",
            "999.888.777-66"  # CPF INVENTADO!
        )
        mock_api.return_value = refined_with_fake_data

        # Executa refinamento
        result = agent.process({
            "laudo_text": sample_laudo_v1,
            "qc_report": sample_qc_report,
            "medical_data": sample_medical_data
        })

        assert result.success == False
        assert "inventado" in result.error.lower() or "inválido" in result.error.lower()
        assert result.data is None

    # ============== TESTES DE INTEGRAÇÃO ==============

    def test_process_com_qc_report_vazio(self, agent, sample_laudo_v1, sample_medical_data):
        """Testa comportamento com QC Report vazio (sem problemas)"""
        result = agent.process({
            "laudo_text": sample_laudo_v1,
            "qc_report": "Score: 95/100\n✅ Tudo OK",
            "medical_data": sample_medical_data
        })

        # Sem problemas, deve retornar laudo original
        assert result.success == True
        assert result.data == sample_laudo_v1
        assert result.metadata.get("no_refinement_needed") == True

    def test_process_adiciona_secao_exame_fisico(self, agent, sample_medical_data):
        """Testa criação da seção 4 com dados do exame físico"""
        laudo_sem_exame = """1. CAPA
2. INTERESSADO
3. INTRODUÇÃO
5. HISTÓRICO
6. DISCUSSÃO"""

        qc_report = "❌ PROBLEMA: Seção 4 (EXAME DO PERICIANDO) ausente"

        with patch.object(agent, '_call_api') as mock_api:
            # Mock adiciona seção 4
            mock_api.return_value = laudo_sem_exame.replace(
                "5. HISTÓRICO",
                """4. EXAME DO PERICIANDO
● Inspeção: marcha antálgica
● Palpação: dor à palpação da região lombar
● Mobilidade: limitação de flexão do tronco
● Força Muscular: 4/5 em MMII
● Teste de Lasègue: positivo bilateralmente

5. HISTÓRICO"""
            )

            result = agent.process({
                "laudo_text": laudo_sem_exame,
                "qc_report": qc_report,
                "medical_data": sample_medical_data
            })

            assert result.success == True
            assert "4. EXAME DO PERICIANDO" in result.data
            assert "marcha antálgica" in result.data
            assert "4/5" in result.data

    # ============== TESTES DE MÉTRICAS ==============

    def test_process_registra_metricas_de_refinamento(
        self, agent, sample_laudo_v1, sample_qc_report, sample_medical_data
    ):
        """Testa que métricas são registradas corretamente"""
        with patch.object(agent, '_call_api') as mock_api:
            mock_api.return_value = sample_laudo_v1  # Retorna sem mudanças

            result = agent.process({
                "laudo_text": sample_laudo_v1,
                "qc_report": sample_qc_report,
                "medical_data": sample_medical_data
            })

            assert "fixes_applied" in result.metadata
            assert "problems_found" in result.metadata
            assert "validation_passed" in result.metadata
            assert result.metadata["problems_found"] == 4