"""
Testes TDD para validar que ConclusionAgent NÃO inclui prognóstico.

REGRA DO PERITO:
"É VEDADO incluir na Conclusão qualquer informação sobre prognóstico,
recomendações de tratamento, fisioterapia ou datas para reavaliação.
O laudo de auxílio-acidente atesta uma sequela CONSOLIDADA e PERMANENTE."

Baseado em: GUIA MELHORIAS LAUDOS.pdf - Seção 7 (CONCLUSÃO)
"""

import pytest
from agents.conclusion_agent import ConclusionAgent
from agents.claude_extractor_agent import (
    MedicalData, 
    PatientIdentification, 
    AccidentInfo, 
    MedicalDiagnosis
)


@pytest.fixture
def medical_data_exemplo():
    """Dados médicos exemplo para testes."""
    data = MedicalData()
    
    # Identificação
    data.identificacao.nome = "JOSÉ SILVA"
    data.identificacao.sexo = "M"
    data.identificacao.idade_atual = 45
    data.identificacao.profissao = "Lavrador"
    
    # Acidente
    data.acidente.data = "15/08/2020"
    data.acidente.tipo = "acidente de trabalho"
    data.acidente.local = "zona rural"
    data.acidente.circunstancias = "queda de altura"
    
    # Diagnóstico
    data.diagnostico.cid_principal = "S82.2"
    data.diagnostico.descricao_diagnostico = "Fratura de tíbia"
    data.diagnostico.sequelas = [
        "Limitação de amplitude de movimento do joelho direito",
        "Redução de força muscular em membro inferior direito",
        "Rigidez articular"
    ]
    
    # Outros campos
    data.tratamentos = ["Cirurgia ortopédica com osteossíntese"]
    data.limitacoes_funcionais = [
        "Dificuldade para agachar",
        "Limitação para longas caminhadas",
        "Dor aos esforços físicos"
    ]
    data.contexto_profissional = "Trabalho rural com demandas físicas intensas"
    
    return data


class TestConclusaoSemPrognostico:
    """Testes para garantir ausência de prognóstico na conclusão."""

    def test_conclusao_nao_contem_palavra_recomenda(self, medical_data_exemplo):
        """Verifica que conclusão NÃO contém 'Recomenda-se'."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        conclusao = result.data.lower()
        
        # PROIBIDO: "Recomenda-se..."
        assert "recomenda-se" not in conclusao, \
            "Conclusão NÃO deve conter recomendações (proibido pelo perito)"

    def test_conclusao_nao_contem_palavra_reavalicao(self, medical_data_exemplo):
        """Verifica que conclusão NÃO contém 'reavaliação'."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        conclusao = result.data.lower()
        
        # PROIBIDO: "reavaliação pericial em X meses"
        assert "reavaliação" not in conclusao and "reavaliacao" not in conclusao, \
            "Conclusão NÃO deve sugerir reavaliação futura (sequela é CONSOLIDADA)"

    def test_conclusao_nao_contem_tratamento_adicional(self, medical_data_exemplo):
        """Verifica que conclusão NÃO sugere tratamentos adicionais."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        conclusao = result.data.lower()
        
        # PROIBIDO: sugestões de tratamento
        palavras_proibidas = [
            "fisioterapia",
            "reabilitação intensiva",
            "tratamentos complementares",
            "tratamento adicional",
            "terapia ocupacional"
        ]
        
        for palavra in palavras_proibidas:
            assert palavra not in conclusao, \
                f"Conclusão NÃO deve sugerir '{palavra}' (laudo atesta sequela CONSOLIDADA)"

    def test_conclusao_nao_contem_acompanhamento_medico(self, medical_data_exemplo):
        """Verifica que conclusão NÃO recomenda acompanhamento médico."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        conclusao = result.data.lower()
        
        # PROIBIDO: "acompanhamento ortopédico periódico"
        assert "acompanhamento ortopédico" not in conclusao, \
            "Conclusão NÃO deve recomendar acompanhamento (sequela é PERMANENTE)"
        
        assert "acompanhamento multidisciplinar" not in conclusao, \
            "Conclusão NÃO deve recomendar acompanhamento multidisciplinar"

    def test_conclusao_nao_contem_possibilidade_melhora(self, medical_data_exemplo):
        """Verifica que conclusão NÃO menciona possibilidade de melhora."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        conclusao = result.data.lower()
        
        # PROIBIDO: "possibilidade de melhora funcional"
        assert "possibilidade de melhora" not in conclusao, \
            "Conclusão NÃO deve mencionar melhora futura (sequela é PERMANENTE)"
        
        assert "melhora funcional parcial" not in conclusao, \
            "Conclusão atesta sequela consolidada, não prevê melhora"

    def test_conclusao_nao_contem_prognostico(self, medical_data_exemplo):
        """Verifica que conclusão NÃO contém parágrafo de prognóstico."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        conclusao = result.data.lower()
        
        # PROIBIDO: "Quanto ao prognóstico..."
        assert "quanto ao prognóstico" not in conclusao and "quanto ao prognostico" not in conclusao, \
            "Conclusão NÃO deve ter parágrafo de prognóstico"

    def test_conclusao_foca_em_consolidado_permanente(self, medical_data_exemplo):
        """Verifica que conclusão enfatiza caráter consolidado e permanente."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        conclusao = result.data.lower()
        
        # OBRIGATÓRIO: mencionar caráter permanente/consolidado
        assert "permanente" in conclusao or "consolidada" in conclusao or "consolidado" in conclusao, \
            "Conclusão DEVE enfatizar caráter permanente/consolidado da sequela"

    def test_conclusao_estrutura_sem_paragrafo_6_prognostico(self, medical_data_exemplo):
        """Verifica que estrutura da conclusão NÃO tem 'Parágrafo 6' de prognóstico."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        
        # Verificar que código não gerou parágrafo de prognóstico
        # (Teste estrutural - valida que método _determinar_prognostico não é chamado)
        assert result.success
        
        # Contar parágrafos (separados por \n\n)
        conclusao = result.data
        paragrafos = [p.strip() for p in conclusao.split('\n\n') if p.strip()]
        paragrafos_textuais = [p for p in paragrafos if not p.startswith('Pontos Principais')]

        # Estrutura atual: 3 parágrafos contínuos + resumo em tópicos
        assert len(paragrafos_textuais) == 3, \
            f"Conclusão tem {len(paragrafos_textuais)} parágrafos textuais. Esperado 3"


class TestConclusaoQualidadeSemPrognostico:
    """Testes para garantir que remoção de prognóstico não quebrou a qualidade."""

    def test_conclusao_ainda_tem_estrutura_basica(self, medical_data_exemplo):
        """Verifica que conclusão ainda tem estrutura mínima necessária."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        conclusao = result.data.lower()
        
        # Elementos obrigatórios que devem permanecer
        assert "lei 8.213/91" in conclusao or "lei 8213/91" in conclusao, \
            "Conclusão deve mencionar Lei 8.213/91"
        
        assert "auxílio-acidente" in conclusao or "auxilio-acidente" in conclusao, \
            "Conclusão deve mencionar auxílio-acidente"
        
        assert "capacidade laborativa" in conclusao, \
            "Conclusão deve mencionar capacidade laborativa"

    def test_conclusao_tem_tamanho_adequado(self, medical_data_exemplo):
        """Verifica que conclusão ainda tem tamanho adequado (mesmo sem prognóstico)."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        conclusao = result.data
        
        palavras = len(conclusao.split())
        
        # Conclusão deve ter 200-500 palavras (era ~300-600 com prognóstico)
        assert 150 <= palavras <= 600, \
            f"Conclusão tem {palavras} palavras. Esperado 150-600 (sem prognóstico)"

    def test_metadata_nao_referencia_prognostico(self, medical_data_exemplo):
        """Verifica que metadata não contém referências ao prognóstico."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_exemplo)
        
        assert result.success
        
        # Metadata não deve ter keys relacionadas a prognóstico
        metadata_keys = [k.lower() for k in result.metadata.keys()]
        
        assert "prognostico" not in metadata_keys and "prognóstico" not in metadata_keys, \
            "Metadata não deve conter referências a prognóstico"

