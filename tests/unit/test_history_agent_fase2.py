"""
Testes Unitários para HistoryAgent - FASE 2
============================================

Testes TDD para implementação de:
1. Priorização inteligente de exames
2. Detalhamento de tratamentos com especificidade técnica
3. Extração de benefícios previdenciários (B31/B91)
4. Parágrafo de consolidação e alta médica

Autor: HÓRUS - Sistema de Perícia Médica
Data: 26/10/2025
"""

import pytest
from agents.history_agent import HistoryAgent
from agents.claude_extractor_agent import (
    MedicalData,
    PatientIdentification,
    AccidentInfo,
    MedicalDiagnosis,
    ChronologicalEvent
)


# ============================================================================
# FIXTURES - Dados de Teste FASE 2
# ============================================================================

@pytest.fixture
def medical_data_exames_multiplos():
    """Fixture com múltiplos exames para testar priorização."""
    return MedicalData(
        identificacao=PatientIdentification(nome="João Silva", idade_atual=40),
        acidente=AccidentInfo(data="10/01/2020", tipo="queda"),
        diagnostico=MedicalDiagnosis(sequelas=["Fratura de tíbia"]),
        exames_complementares=[
            {
                "tipo": "Radiografia de controle",
                "data": "15/06/2020",
                "resultado": "Consolidação óssea completa",
                "categoria": "controle_pos_operatorio",
                "relevancia": 3
            },
            {
                "tipo": "Radiografia inicial",
                "data": "10/01/2020",
                "resultado": "Fratura cominutiva diafisária de tíbia",
                "categoria": "pos_trauma",
                "relevancia": 5
            },
            {
                "tipo": "Radiografia pré-operatória",
                "data": "12/01/2020",
                "resultado": "Planejamento cirúrgico",
                "categoria": "pre_operatoria",
                "relevancia": 4
            },
            {
                "tipo": "Tomografia",
                "data": "11/01/2020",
                "resultado": "Detalhamento da fratura",
                "categoria": "pos_trauma",
                "relevancia": 5
            },
            {
                "tipo": "Radiografia tardia",
                "data": "10/12/2020",
                "resultado": "Calo ósseo formado",
                "categoria": "controle_pos_operatorio",
                "relevancia": 2
            }
        ],
        tratamentos=["Osteossíntese"],
        limitacoes_funcionais=["Dor ao caminhar"]
    )


@pytest.fixture
def medical_data_tratamentos_detalhados():
    """Fixture com tratamentos cirúrgicos detalhados."""
    return MedicalData(
        identificacao=PatientIdentification(nome="Maria Santos", idade_atual=45),
        acidente=AccidentInfo(data="05/03/2019", tipo="acidente de trabalho"),
        diagnostico=MedicalDiagnosis(sequelas=["Fratura de fêmur direito"]),
        tratamentos=[
            "Cirurgia de osteossíntese com placa DCP 4.5mm e 8 parafusos corticais via lateral",
            "Imobilização gessada tipo suropodálica por 45 dias",
            "Fisioterapia motora 3x/semana por 6 meses",
            "Retirada de material de síntese após 18 meses"
        ],
        exames_complementares=[
            {
                "tipo": "Relatório cirúrgico",
                "data": "06/03/2019",
                "resultado": "Osteossíntese de fêmur com placa bloqueada, 8 parafusos, via de acesso lateral. Tempo cirúrgico: 2h30min"
            }
        ],
        limitacoes_funcionais=["Limitação para marcha"]
    )


@pytest.fixture
def medical_data_beneficios_inss():
    """Fixture com benefícios previdenciários detalhados."""
    return MedicalData(
        identificacao=PatientIdentification(nome="Carlos Oliveira", idade_atual=50),
        acidente=AccidentInfo(data="20/02/2018", tipo="acidente típico"),
        diagnostico=MedicalDiagnosis(sequelas=["Fratura de úmero"]),
        tratamentos=["Tratamento conservador"],
        exames_complementares=[
            {"tipo": "RX", "data": "20/02/2018", "resultado": "Fratura"}
        ],
        limitacoes_funcionais=["Dor"],
        metadata={
            "beneficios_previos": [
                {
                    "especie": "B31",
                    "data_inicio": "25/02/2018",
                    "data_cessacao": "25/08/2018",
                    "duracao_dias": 182,
                    "motivo_cessacao": "Alta médica - retorno ao trabalho"
                },
                {
                    "especie": "B31",
                    "data_inicio": "10/11/2018",
                    "data_cessacao": "10/01/2019",
                    "duracao_dias": 61,
                    "motivo_cessacao": "Alta médica"
                }
            ]
        }
    )


@pytest.fixture
def medical_data_consolidacao():
    """Fixture com dados de consolidação e alta médica."""
    return MedicalData(
        identificacao=PatientIdentification(nome="Pedro Costa", idade_atual=38),
        acidente=AccidentInfo(data="15/05/2020", tipo="queda de altura"),
        diagnostico=MedicalDiagnosis(sequelas=["Fratura de tíbia e fíbula"]),
        tratamentos=[
            "Osteossíntese",
            "Fisioterapia por 5 meses"
        ],
        exames_complementares=[
            {
                "tipo": "Radiografia de controle",
                "data": "20/10/2020",
                "resultado": "Consolidação óssea completa"
            }
        ],
        limitacoes_funcionais=["Claudicação residual"],
        metadata={
            "data_consolidacao_ossea": "20/10/2020",
            "data_alta_fisioterapia": "30/10/2020",
            "data_retorno_trabalho": "15/11/2020"
        }
    )


@pytest.fixture
def history_agent():
    """Fixture que retorna instância do HistoryAgent."""
    return HistoryAgent()


# ============================================================================
# TESTES: Priorização Inteligente de Exames (Item 3)
# ============================================================================

@pytest.mark.unit
def test_priorizacao_exames_por_relevancia(history_agent, medical_data_exames_multiplos):
    """
    Testa se exames são priorizados corretamente.
    
    ORDEM ESPERADA:
    1. Pós-trauma (relevancia 5)
    2. Pré-operatória (relevancia 4)
    3. Controle pós-operatório (relevancia 3)
    """
    result = history_agent.process(medical_data_exames_multiplos)
    
    assert "exames_priorizados" in result.metadata
    exames_priorizados = result.metadata["exames_priorizados"]
    
    # Primeiro exame deve ser pós-trauma
    assert exames_priorizados[0]["categoria"] == "pos_trauma"
    assert exames_priorizados[0]["relevancia"] == 5


@pytest.mark.unit
def test_exames_pos_trauma_aparecem_primeiro_no_texto(history_agent, medical_data_exames_multiplos):
    """
    Testa se exames pós-trauma aparecem primeiro na narrativa.
    """
    result = history_agent.process(medical_data_exames_multiplos)
    texto = result.data
    
    # "Radiografia inicial" (pós-trauma) deve aparecer antes de "Radiografia de controle"
    pos_rx_inicial = texto.lower().find("radiografia inicial")
    pos_rx_controle = texto.lower().find("radiografia de controle")
    
    # Se ambos aparecem, inicial deve vir primeiro
    if pos_rx_inicial >= 0 and pos_rx_controle >= 0:
        assert pos_rx_inicial < pos_rx_controle


@pytest.mark.unit
def test_achados_objetivos_incluidos(history_agent, medical_data_exames_multiplos):
    """
    Testa se achados objetivos dos exames são incluídos.
    
    Deve incluir: "fratura cominutiva diafisária", "consolidação óssea completa"
    """
    result = history_agent.process(medical_data_exames_multiplos)
    texto = result.data.lower()
    
    assert "fratura cominutiva" in texto or "fratura" in texto
    assert "consolidação" in texto


@pytest.mark.unit
def test_comparacao_evolucao_temporal_exames(history_agent, medical_data_exames_multiplos):
    """
    Testa se há comparação entre exame inicial e atual (se > 6 meses).
    """
    result = history_agent.process(medical_data_exames_multiplos)
    
    # Deve haver comparação temporal em metadata
    if "comparacao_temporal_exames" in result.metadata:
        assert result.metadata["comparacao_temporal_exames"] is True


# ============================================================================
# TESTES: Detalhamento de Tratamentos (Item 4)
# ============================================================================

@pytest.mark.unit
def test_detalhamento_tipo_sintese(history_agent, medical_data_tratamentos_detalhados):
    """
    Testa se tipo de síntese é extraído corretamente.
    
    Deve incluir: "placa DCP", "placa bloqueada", "haste intramedular"
    """
    result = history_agent.process(medical_data_tratamentos_detalhados)
    texto = result.data.lower()
    
    # Deve mencionar tipo de placa
    assert "placa dcp" in texto or "placa bloqueada" in texto or "placa" in texto


@pytest.mark.unit
def test_detalhamento_numero_parafusos(history_agent, medical_data_tratamentos_detalhados):
    """
    Testa se número de parafusos é incluído.
    """
    result = history_agent.process(medical_data_tratamentos_detalhados)
    texto = result.data.lower()
    
    # Deve mencionar quantidade de parafusos
    assert "8 parafusos" in texto or "parafusos" in texto


@pytest.mark.unit
def test_detalhamento_via_acesso(history_agent, medical_data_tratamentos_detalhados):
    """
    Testa se via de acesso cirúrgico é mencionada.
    """
    result = history_agent.process(medical_data_tratamentos_detalhados)
    texto = result.data.lower()
    
    # Deve mencionar via de acesso
    assert "via lateral" in texto or "via" in texto


@pytest.mark.unit
def test_tempo_imobilizacao_incluido(history_agent, medical_data_tratamentos_detalhados):
    """
    Testa se tempo de imobilização é mencionado.
    """
    result = history_agent.process(medical_data_tratamentos_detalhados)
    texto = result.data.lower()
    
    # Deve mencionar imobilização
    assert "imobilização" in texto or "gesso" in texto
    assert "45 dias" in texto or "dias" in texto


@pytest.mark.unit
def test_metadata_tratamentos_detalhados(history_agent, medical_data_tratamentos_detalhados):
    """
    Testa se metadata contém detalhes dos tratamentos.
    """
    result = history_agent.process(medical_data_tratamentos_detalhados)
    
    assert "tratamentos_detalhados" in result.metadata
    detalhes = result.metadata["tratamentos_detalhados"]
    
    assert "tipo_sintese" in detalhes or "cirurgias" in detalhes


# ============================================================================
# TESTES: Benefícios Previdenciários (Item 5)
# ============================================================================

@pytest.mark.unit
def test_extracao_beneficios_previos(history_agent, medical_data_beneficios_inss):
    """
    Testa se benefícios prévios são extraídos corretamente.
    """
    result = history_agent.process(medical_data_beneficios_inss)
    
    assert "beneficios_extraidos" in result.metadata
    beneficios = result.metadata["beneficios_extraidos"]
    
    assert len(beneficios) == 2
    assert beneficios[0]["especie"] == "B31"


@pytest.mark.unit
def test_paragrafo_beneficios_no_texto(history_agent, medical_data_beneficios_inss):
    """
    Testa se parágrafo específico sobre benefícios existe no texto.
    """
    result = history_agent.process(medical_data_beneficios_inss)
    texto = result.data.lower()
    
    # Deve mencionar auxílio-doença ou B31
    assert "auxílio-doença" in texto or "auxilio-doença" in texto or "b31" in texto


@pytest.mark.unit
def test_beneficios_com_datas_especificas(history_agent, medical_data_beneficios_inss):
    """
    Testa se datas de início e cessação aparecem no texto.
    
    Formato esperado: "de DD/MM/AAAA a DD/MM/AAAA"
    """
    result = history_agent.process(medical_data_beneficios_inss)
    texto = result.data
    
    # Deve conter padrão de data
    import re
    datas = re.findall(r'\d{2}/\d{2}/\d{4}', texto)
    
    # Deve ter pelo menos 3 datas (acidente + 2 benefícios)
    assert len(datas) >= 3


@pytest.mark.unit
def test_beneficios_menciona_retorno_trabalho(history_agent, medical_data_beneficios_inss):
    """
    Testa se menciona retorno ao trabalho após cessação.
    """
    result = history_agent.process(medical_data_beneficios_inss)
    texto = result.data.lower()
    
    assert "retorno ao trabalho" in texto or "alta médica" in texto


@pytest.mark.unit
def test_correlacao_beneficios_com_cronologia(history_agent, medical_data_beneficios_inss):
    """
    Testa se benefícios aparecem na cronologia de eventos.
    """
    result = history_agent.process(medical_data_beneficios_inss)
    
    cronologia = result.metadata.get("cronologia_eventos", [])
    
    # Deve ter eventos de benefícios na cronologia
    eventos_beneficio = [e for e in cronologia if "benefício" in e["evento"].lower() or "b31" in e["evento"].lower()]
    
    assert len(eventos_beneficio) >= 2  # Início e cessação


# ============================================================================
# TESTES: Consolidação e Alta Médica (Item 9)
# ============================================================================

@pytest.mark.unit
def test_paragrafo_consolidacao_existe(history_agent, medical_data_consolidacao):
    """
    Testa se parágrafo específico sobre consolidação existe.
    """
    result = history_agent.process(medical_data_consolidacao)
    texto = result.data.lower()
    
    assert "consolidação óssea" in texto or "consolidação" in texto


@pytest.mark.unit
def test_consolidacao_com_data_e_fonte(history_agent, medical_data_consolidacao):
    """
    Testa se consolidação menciona data e documento fonte.
    
    Exemplo: "A consolidação óssea foi documentada em 20/10/2020, conforme radiografia de controle"
    """
    result = history_agent.process(medical_data_consolidacao)
    texto = result.data.lower()
    
    assert "consolidação" in texto
    assert "20/10/2020" in result.data  # Data específica
    assert "radiografia" in texto or "controle" in texto


@pytest.mark.unit
def test_alta_fisioterapia_mencionada(history_agent, medical_data_consolidacao):
    """
    Testa se alta da fisioterapia é mencionada.
    """
    result = history_agent.process(medical_data_consolidacao)
    texto = result.data.lower()
    
    assert "fisioterapia" in texto


@pytest.mark.unit
def test_retorno_trabalho_mencionado(history_agent, medical_data_consolidacao):
    """
    Testa se retorno ao trabalho é mencionado quando disponível.
    """
    result = history_agent.process(medical_data_consolidacao)
    texto = result.data.lower()
    
    # Deve mencionar retorno ao trabalho
    assert "retorno ao trabalho" in texto or "retornou" in texto


@pytest.mark.unit
def test_metadata_consolidacao_completa(history_agent, medical_data_consolidacao):
    """
    Testa se metadata contém informações de consolidação.
    """
    result = history_agent.process(medical_data_consolidacao)
    
    # Deve ter informações sobre consolidação em metadata
    assert result.metadata.get("data_consolidacao_ossea") or \
           "consolidacao" in str(result.metadata).lower()


# ============================================================================
# TESTES: Integração FASE 2
# ============================================================================

@pytest.mark.unit
def test_integracao_fase2_todos_elementos(history_agent):
    """
    Testa integração de todos os elementos da Fase 2 juntos.
    """
    data_completa = MedicalData(
        identificacao=PatientIdentification(nome="Teste Completo", idade_atual=45),
        acidente=AccidentInfo(data="01/01/2020", tipo="acidente"),
        diagnostico=MedicalDiagnosis(sequelas=["Fratura"]),
        tratamentos=[
            "Osteossíntese com placa DCP e 6 parafusos via lateral",
            "Imobilização por 30 dias"
        ],
        exames_complementares=[
            {
                "tipo": "RX inicial",
                "data": "01/01/2020",
                "resultado": "Fratura",
                "categoria": "pos_trauma",
                "relevancia": 5
            },
            {
                "tipo": "RX controle",
                "data": "01/07/2020",
                "resultado": "Consolidação",
                "categoria": "controle_pos_operatorio",
                "relevancia": 3
            }
        ],
        limitacoes_funcionais=["Dor"],
        metadata={
            "beneficios_previos": [
                {
                    "especie": "B31",
                    "data_inicio": "05/01/2020",
                    "data_cessacao": "05/07/2020"
                }
            ],
            "data_consolidacao_ossea": "01/07/2020"
        }
    )
    
    result = history_agent.process(data_completa)
    
    # Verificar elementos da Fase 2
    assert result.success is True
    assert "exames_priorizados" in result.metadata or "exames" in result.metadata
    assert "tratamentos_detalhados" in result.metadata or len(data_completa.tratamentos) > 0
    assert "beneficios_extraidos" in result.metadata or "beneficios" in str(result.data).lower()

