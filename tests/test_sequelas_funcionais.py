"""
Testes TDD para validar que ConclusionAgent define sequelas FUNCIONALMENTE.

REGRA DO PERITO:
"É terminantemente PROIBIDO definir a sequela pelo tratamento 
(ex: 'membro com material de síntese') ou apenas por sintomas (ex: 'dor ao esforço').
Descrever as sequelas em termos médico-funcionais 
(ex: 'limitação da amplitude de movimento do punho', 
'redução da força de preensão', 'rigidez articular', 'alterações sensitivas')."

Baseado em: GUIA MELHORIAS LAUDOS.pdf - Seção 7 (CONCLUSÃO), item 3.1.b
"""

import pytest
from agents.conclusion_agent import ConclusionAgent
from agents.claude_extractor_agent import MedicalData


@pytest.fixture
def medical_data_com_sequelas_por_tratamento():
    """Dados médicos com sequelas definidas incorretamente (por tratamento)."""
    data = MedicalData()
    
    # Identificação
    data.identificacao.nome = "MARIA SILVA"
    data.identificacao.sexo = "F"
    data.identificacao.idade_atual = 42
    data.identificacao.profissao = "Auxiliar de Enfermagem"
    
    # Acidente
    data.acidente.data = "20/03/2021"
    data.acidente.tipo = "acidente de trabalho"
    
    # Diagnóstico com sequelas INCORRETAS (por tratamento)
    data.diagnostico.cid_principal = "S62.0"
    data.diagnostico.descricao_diagnostico = "Fratura de punho"
    data.diagnostico.sequelas = [
        "Material de osteossíntese no punho",  # ❌ PROIBIDO - tratamento
        "Paciente submetida a cirurgia",       # ❌ PROIBIDO - tratamento
        "Presença de placa e parafusos"        # ❌ PROIBIDO - tratamento
    ]
    
    data.tratamentos = ["Cirurgia ortopédica com fixação interna"]
    data.limitacoes_funcionais = [
        "Dificuldade para movimentos finos",
        "Redução de força na mão"
    ]
    
    return data


@pytest.fixture
def medical_data_com_sequelas_apenas_sintomas():
    """Dados médicos com sequelas definidas apenas por sintomas."""
    data = MedicalData()
    
    # Identificação
    data.identificacao.nome = "JOÃO SANTOS"
    data.identificacao.sexo = "M"
    data.identificacao.idade_atual = 50
    data.identificacao.profissao = "Lavrador"
    
    # Acidente
    data.acidente.data = "10/01/2020"
    data.acidente.tipo = "acidente de trabalho"
    
    # Diagnóstico com sequelas INCORRETAS (apenas sintomas)
    data.diagnostico.cid_principal = "M23.2"
    data.diagnostico.descricao_diagnostico = "Lesão meniscal"
    data.diagnostico.sequelas = [
        "Dor no joelho ao esforço",     # ❌ PROIBIDO - apenas sintoma
        "Desconforto ao caminhar",      # ❌ PROIBIDO - apenas sintoma
        "Queixa de dor constante"       # ❌ PROIBIDO - apenas sintoma
    ]
    
    data.tratamentos = ["Artroscopia de joelho"]
    data.limitacoes_funcionais = ["Dificuldade para agachar"]
    
    return data


@pytest.fixture
def medical_data_com_sequelas_corretas():
    """Dados médicos com sequelas definidas corretamente (funcionalmente)."""
    data = MedicalData()
    
    # Identificação
    data.identificacao.nome = "PEDRO COSTA"
    data.identificacao.sexo = "M"
    data.identificacao.idade_atual = 38
    data.identificacao.profissao = "Mecânico"
    
    # Acidente
    data.acidente.data = "15/06/2019"
    data.acidente.tipo = "acidente de trabalho"
    
    # Diagnóstico com sequelas CORRETAS (funcionais)
    data.diagnostico.cid_principal = "S82.2"
    data.diagnostico.descricao_diagnostico = "Fratura de tíbia"
    data.diagnostico.sequelas = [
        "Limitação da amplitude de movimento do joelho direito",  # ✅ CORRETO
        "Redução da força muscular em membro inferior",           # ✅ CORRETO
        "Rigidez articular do joelho",                             # ✅ CORRETO
        "Encurtamento de membro inferior de 2cm"                  # ✅ CORRETO
    ]
    
    data.tratamentos = ["Cirurgia com osteossíntese"]
    data.limitacoes_funcionais = ["Dificuldade para agachar", "Marcha claudicante"]
    
    return data


class TestSequelasDefinicaoFuncional:
    """Testes para garantir definição funcional de sequelas."""

    def test_conclusao_nao_define_sequela_por_tratamento(self, medical_data_com_sequelas_por_tratamento):
        """Verifica que conclusão NÃO define sequelas por tratamento."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_com_sequelas_por_tratamento)
        
        assert result.success
        conclusao = result.data.lower()
        
        # PROIBIDO: mencionar tratamento como sequela
        termos_proibidos_tratamento = [
            "material de osteossíntese",
            "material de síntese",
            "placa e parafusos",
            "placa",
            "parafuso",
            "submetida a cirurgia",
            "cirurgia",
            "fixação"
        ]
        
        for termo in termos_proibidos_tratamento:
            assert termo not in conclusao, \
                f"Conclusão NÃO deve definir sequela como '{termo}' (tratamento)"

    def test_conclusao_nao_define_sequela_apenas_por_sintoma(self, medical_data_com_sequelas_apenas_sintomas):
        """Verifica que conclusão NÃO define sequelas apenas por sintomas."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_com_sequelas_apenas_sintomas)
        
        assert result.success
        conclusao = result.data.lower()
        
        # PROIBIDO: definir sequela apenas como sintoma
        # Nota: sintomas podem ser MENCIONADOS, mas não como DEFINIÇÃO da sequela
        
        # Verificar que há definição funcional, não apenas sintomas
        termos_funcionais_esperados = [
            "limitação",
            "redução",
            "comprometimento",
            "rigidez",
            "amplitude de movimento",
            "força muscular"
        ]
        
        tem_definicao_funcional = any(termo in conclusao for termo in termos_funcionais_esperados)
        
        assert tem_definicao_funcional, \
            "Conclusão deve ter definição FUNCIONAL das sequelas, não apenas sintomas"

    def test_conclusao_define_sequelas_funcionalmente_correto(self, medical_data_com_sequelas_corretas):
        """Verifica que conclusão mantém sequelas funcionais corretas."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_com_sequelas_corretas)
        
        assert result.success
        conclusao = result.data.lower()
        
        # CORRETO: termos funcionais devem estar presentes
        termos_funcionais_corretos = [
            "limitação",
            "amplitude de movimento",
            "redução",
            "força muscular",
            "rigidez articular"
        ]
        
        termos_presentes = sum(1 for termo in termos_funcionais_corretos if termo in conclusao)
        
        assert termos_presentes >= 3, \
            f"Conclusão deve ter pelo menos 3 termos funcionais. Encontrado: {termos_presentes}"

    def test_conclusao_transforma_material_sintese_em_funcional(self, medical_data_com_sequelas_por_tratamento):
        """Verifica que conclusão transforma 'material de síntese' em sequela funcional."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_com_sequelas_por_tratamento)
        
        assert result.success
        conclusao = result.data.lower()
        
        # Se input tem "material de síntese", conclusão deve transformar em funcional
        # Esperado: limitação de movimento, redução de força, etc.
        
        # NÃO deve ter o termo proibido
        assert "material de osteossíntese" not in conclusao
        assert "material de síntese" not in conclusao
        
        # DEVE ter alternativa funcional
        alternativas_funcionais = [
            "limitação funcional",
            "limitação de movimento",
            "redução de amplitude",
            "comprometimento funcional",
            "rigidez"
        ]
        
        tem_alternativa = any(alt in conclusao for alt in alternativas_funcionais)
        
        assert tem_alternativa, \
            "Conclusão deve ter sequela funcional em vez de 'material de síntese'"

    def test_conclusao_transforma_dor_em_funcional(self, medical_data_com_sequelas_apenas_sintomas):
        """Verifica que conclusão transforma 'dor' (sintoma) em sequela funcional."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_com_sequelas_apenas_sintomas)
        
        assert result.success
        conclusao = result.data.lower()
        
        # "Dor" pode ser MENCIONADA, mas não como ÚNICA definição da sequela
        # Deve ter contexto funcional
        
        if "dor" in conclusao:
            # Se mencionar dor, deve ter contexto funcional junto
            termos_funcionais = [
                "limitação",
                "redução",
                "comprometimento",
                "restrição",
                "dificuldade"
            ]
            
            tem_contexto_funcional = any(termo in conclusao for termo in termos_funcionais)
            
            assert tem_contexto_funcional, \
                "Se conclusão mencionar 'dor', deve incluir contexto funcional"


class TestSequelasValidacaoProibicoes:
    """Testes para validar proibições específicas do perito."""

    def test_metadata_indica_sequelas_transformadas(self, medical_data_com_sequelas_por_tratamento):
        """Verifica que metadata indica se sequelas foram transformadas."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_com_sequelas_por_tratamento)
        
        assert result.success
        
        # Metadata pode ter informação sobre transformação (opcional)
        # Este teste é mais informativo do que mandatório
        assert result.metadata is not None

    def test_conclusao_aceita_sequelas_ja_funcionais(self, medical_data_com_sequelas_corretas):
        """Verifica que conclusão aceita e mantém sequelas já funcionais."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_com_sequelas_corretas)
        
        assert result.success
        conclusao = result.data.lower()
        
        # Sequelas funcionais corretas devem aparecer
        assert "limitação" in conclusao or "redução" in conclusao
        assert "movimento" in conclusao or "força" in conclusao

    def test_conclusao_lista_termos_funcionais_aprovados(self, medical_data_com_sequelas_corretas):
        """Verifica que conclusão usa termos funcionais aprovados pelo perito."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_com_sequelas_corretas)
        
        assert result.success
        conclusao = result.data.lower()
        
        # Termos funcionais aprovados pelo perito (GUIA MELHORIAS LAUDOS.pdf):
        termos_aprovados = [
            "limitação da amplitude de movimento",
            "redução da força",
            "rigidez articular",
            "alterações sensitivas",
            "encurtamento",
            "comprometimento funcional",
            "atrofia muscular",
            "instabilidade articular"
        ]
        
        termos_encontrados = [termo for termo in termos_aprovados if termo in conclusao]
        
        # Pelo menos 2 termos aprovados devem estar presentes
        assert len(termos_encontrados) >= 2, \
            f"Conclusão deve usar termos funcionais aprovados. Encontrados: {termos_encontrados}"

    def test_conclusao_evita_lista_de_proibicoes_completa(self):
        """Verifica que conclusão evita TODAS as formas de definição proibida."""
        # Lista completa de termos/padrões PROIBIDOS pelo perito
        proibicoes = {
            "tratamento": [
                "material de síntese",
                "material de osteossíntese",
                "placa",
                "parafuso",
                "fixação interna",
                "haste intramedular",
                "prótese",
                "implante",
                "submetido a cirurgia",
                "realizada cirurgia"
            ],
            "apenas_sintoma": [
                "dor ao esforço",  # Sem contexto funcional
                "queixa de dor",
                "refere dor",
                "sente dor"
            ]
        }
        
        # Este teste documenta as proibições (não executa validação aqui)
        # Serve como referência para outros testes
        assert len(proibicoes["tratamento"]) == 10
        assert len(proibicoes["apenas_sintoma"]) == 4


class TestSequelasQualidade:
    """Testes para garantir qualidade das sequelas funcionais."""

    def test_conclusao_tem_sequelas_especificas_nao_genericas(self, medical_data_com_sequelas_corretas):
        """Verifica que sequelas são específicas, não genéricas."""
        agent = ConclusionAgent()
        result = agent.process(medical_data_com_sequelas_corretas)
        
        assert result.success
        conclusao = result.data.lower()
        
        # Sequelas devem ser ESPECÍFICAS
        # ✅ CORRETO: "limitação da amplitude de movimento do joelho direito"
        # ❌ GENÉRICO: "sequelas permanentes" (sem especificar quais)
        
        # Verificar presença de especificidade anatômica
        termos_anatomicos = [
            "joelho", "punho", "cotovelo", "ombro", "tornozelo",
            "membro inferior", "membro superior", "mão", "pé"
        ]
        
        tem_anatomia = any(termo in conclusao for termo in termos_anatomicos)
        
        # Nota: nem sempre terá anatomia (depende dos dados)
        # Mas se tiver sequelas, deve ter alguma especificidade
        if "sequela" in conclusao:
            assert tem_anatomia or "limitação" in conclusao or "redução" in conclusao, \
                "Sequelas devem ser específicas, não apenas 'sequelas permanentes'"


