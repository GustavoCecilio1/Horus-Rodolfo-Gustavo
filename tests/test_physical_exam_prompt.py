"""
Testes TDD para PhysicalExamAgent - Validação do PROMPT (sem chamada de API).

REGRAS DO PERITO (GUIA MELHORIAS LAUDOS.pdf - Seção 4 EXAME FÍSICO):
1. REMOVER "Outros Sistemas" do prompt
2. PROIBIR conclusões sobre capacidade laboral

Data: 29/10/2025
Referência: GUIA MELHORIAS LAUDOS.pdf - Anexo B
"""

import pytest
from agents.physical_exam_agent import PhysicalExamAgent
from agents.claude_extractor_agent import MedicalData


@pytest.fixture
def medical_data_basico():
    """Dados médicos básicos para testes de prompt."""
    data = MedicalData()
    data.identificacao.nome = "TESTE"
    data.identificacao.idade_atual = 40
    data.identificacao.sexo = "M"
    data.diagnostico.cid_principal = "S82.2"
    data.diagnostico.sequelas = ["Limitação de joelho"]
    data.limitacoes_funcionais = ["Dificuldade para agachar"]
    data.tratamentos = ["Cirurgia"]
    data.cronologia = []
    return data


class TestPhysicalExamPromptProibicoes:
    """Testes para validar que PROMPT está correto (sem 'Outros Sistemas')."""

    def test_prompt_nao_instrui_escrever_outros_sistemas(self, medical_data_basico):
        """Verifica que prompt NÃO instrui a escrever seção 'Outros Sistemas'."""
        agent = PhysicalExamAgent()
        prompt = agent._build_prompt(medical_data_basico)
        
        # PROIBIDO: instruir IA a incluir "Outros Sistemas:" como subseção
        # Nota: "outros sistemas" pode aparecer em PROIBIÇÕES (ok), mas não como INSTRUÇÃO
        
        # Buscar padrões que instruem a escrever a seção
        padroes_proibidos = [
            "Outros Sistemas:",
            "outros sistemas:",
            "- Outros Sistemas (",
            "Outros Sistemas (breve menção"
        ]
        
        tem_instrucao_proibida = any(padrao in prompt for padrao in padroes_proibidos)
        
        assert not tem_instrucao_proibida, \
            "Prompt NÃO deve instruir a escrever seção 'Outros Sistemas'"

    def test_prompt_tem_proibicao_sistemas_nao_relacionados(self, medical_data_basico):
        """Verifica que prompt PROÍBE avaliação de sistemas não relacionados."""
        agent = PhysicalExamAgent()
        prompt = agent._build_prompt(medical_data_basico)
        
        prompt_lower = prompt.lower()
        
        # OBRIGATÓRIO: prompt deve PROIBIR avaliação de outros sistemas
        # A palavra pode aparecer, mas em contexto de PROIBIÇÃO
        termos_proibicao = [
            "vedado",
            "proibid",  # pega "proibido" e "proibição"
            "não avalie"
        ]
        
        tem_proibicao = any(termo in prompt_lower for termo in termos_proibicao)
        
        assert tem_proibicao, \
            "Prompt deve PROIBIR avaliação de sistemas não relacionados à sequela"

    def test_prompt_tem_proibicao_conclusao_explicita(self, medical_data_basico):
        """Verifica que prompt tem PROIBIÇÃO EXPLÍCITA de conclusões."""
        agent = PhysicalExamAgent()
        prompt = agent._build_prompt(medical_data_basico)
        
        prompt_lower = prompt.lower()
        
        # OBRIGATÓRIO: proibição explícita
        termos_proibicao = [
            "vedado",
            "proibido",
            "não deve",
            "capacidade laboral"
        ]
        
        # Deve mencionar proibição de conclusão sobre capacidade laboral
        menciona_proibicao = any(termo in prompt_lower for termo in termos_proibicao)
        
        assert menciona_proibicao, \
            "Prompt deve ter proibição EXPLÍCITA de conclusões sobre capacidade laboral"

    def test_prompt_instrui_foco_sequela(self, medical_data_basico):
        """Verifica que prompt instrui FOCO ESTRITO na sequela."""
        agent = PhysicalExamAgent()
        prompt = agent._build_prompt(medical_data_basico)
        
        prompt_lower = prompt.lower()
        
        # OBRIGATÓRIO: instruir foco na sequela
        termos_foco = [
            "foco",
            "objeto da perícia",
            "sequela",
            "membro afetado",
            "região afetada"
        ]
        
        tem_foco = any(termo in prompt_lower for termo in termos_foco)
        
        assert tem_foco, \
            "Prompt deve instruir FOCO estrito na sequela/membro afetado"

    def test_prompt_mantem_escala_mrc(self, medical_data_basico):
        """Verifica que prompt mantém instrução de escala MRC correta."""
        agent = PhysicalExamAgent()
        prompt = agent._build_prompt(medical_data_basico)
        
        # OBRIGATÓRIO: instruir uso de escala X/5
        assert "X/5" in prompt or "4/5" in prompt or "3/5" in prompt, \
            "Prompt deve instruir uso de escala MRC (X/5)"
        
        # PROIBIDO: mostrar romano como exemplo CORRETO
        # Nota: romano pode aparecer em "exemplo proibido: III/V" (ok)
        # Mas não deve aparecer como instrução ou exemplo correto
        
        # Verificar que se romano aparece, é em contexto de proibição
        if "III/V" in prompt or "IV/V" in prompt:
            # Deve aparecer junto com "proibido" ou "nunca"
            assert "proibido" in prompt.lower() or "nunca" in prompt.lower(), \
                "Se romano aparece, deve ser em contexto de proibição"

    def test_prompt_tem_estrutura_simplificada(self, medical_data_basico):
        """Verifica que prompt tem estrutura simplificada (sem 'Outros Sistemas')."""
        agent = PhysicalExamAgent()
        prompt = agent._build_prompt(medical_data_basico)
        
        # Estrutura esperada:
        # - Estado Geral
        # - Exame Específico/Achados Específicos
        # SEM "Outros Sistemas"
        
        assert "Estado Geral" in prompt or "estado geral" in prompt.lower(), \
            "Prompt deve instruir sobre 'Estado Geral'"
        
        assert "Exame Específico" in prompt or "Achados Específicos" in prompt, \
            "Prompt deve instruir sobre 'Exame Específico' ou 'Achados Específicos'"


class TestPhysicalExamPromptQualidade:
    """Testes para validar qualidade geral do prompt."""

    def test_prompt_tem_exemplos_corretos(self, medical_data_basico):
        """Verifica que prompt tem exemplos de redação correta."""
        agent = PhysicalExamAgent()
        prompt = agent._build_prompt(medical_data_basico)
        
        # DESEJÁVEL: prompt deve ter exemplos
        assert "EXEMPLO" in prompt or "exemplo" in prompt.lower(), \
            "Prompt deve ter exemplos de redação correta"

    def test_prompt_tem_tamanho_adequado(self, medical_data_basico):
        """Verifica que prompt tem tamanho adequado."""
        agent = PhysicalExamAgent()
        prompt = agent._build_prompt(medical_data_basico)
        
        palavras = len(prompt.split())
        
        # Prompt deve ter 200-1200 palavras (detalhado mas não excessivo)
        assert 200 <= palavras <= 1200, \
            f"Prompt com {palavras} palavras (esperado 200-1200)"

