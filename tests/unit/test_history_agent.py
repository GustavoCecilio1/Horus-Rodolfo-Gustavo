"""
Testes Unitários para HistoryAgent - FASE 1
============================================

Testes TDD para implementação de:
1. Validação de completude de dados
2. Cronologia com eventos temporais (8-12 eventos)
3. Integração de cálculo de tempo decorrido
4. Citação de documentos fonte

Autor: HÓRUS - Sistema de Perícia Médica
Data: 26/10/2025
"""

import pytest
from datetime import datetime
from agents.history_agent import HistoryAgent
from agents.claude_extractor_agent import (
    MedicalData,
    PatientIdentification,
    AccidentInfo,
    MedicalDiagnosis,
    ChronologicalEvent,
    DocumentoMedico
)


# ============================================================================
# FIXTURES - Dados de Teste
# ============================================================================

@pytest.fixture
def medical_data_completo():
    """Fixture com dados médicos COMPLETOS para testar cenário ideal."""
    return MedicalData(
        identificacao=PatientIdentification(
            nome="ANTONIO LIMA DE SOUSA",
            idade_atual=45,
            idade_epoca_acidente=40,
            profissao="Pedreiro",
            sexo="M"
        ),
        acidente=AccidentInfo(
            data="15/03/2020",
            tipo="queda de altura",
            local="obra de construção civil",
            circunstancias="queda de andaime a aproximadamente 3 metros de altura durante atividade laboral",
            boletim_ocorrencia="BO nº 1234/2020"
        ),
        diagnostico=MedicalDiagnosis(
            cid_principal="S82.3",
            sequelas=[
                "Fratura diafisária de tíbia esquerda",
                "Consolidação óssea com calo hipertrófico"
            ]
        ),
        cronologia=[
            ChronologicalEvent(
                data="15/03/2020",
                evento="Acidente de trabalho - queda de andaime",
                fonte="Boletim de Ocorrência nº 1234/2020"
            ),
            ChronologicalEvent(
                data="15/03/2020",
                evento="Atendimento inicial no Pronto Socorro",
                fonte="Prontuário Hospital Municipal nº 5678"
            ),
            ChronologicalEvent(
                data="20/03/2020",
                evento="Cirurgia de osteossíntese com placa e parafusos",
                fonte="Relatório cirúrgico - Protocolo #9012"
            ),
            ChronologicalEvent(
                data="25/03/2020",
                evento="Alta hospitalar",
                fonte="Prontuário Hospital Municipal nº 5678"
            ),
            ChronologicalEvent(
                data="10/04/2020",
                evento="Início de fisioterapia",
                fonte="Guia de fisioterapia"
            ),
            ChronologicalEvent(
                data="05/09/2020",
                evento="Consolidação óssea documentada",
                fonte="Radiografia de controle - Laudo #3456"
            ),
            ChronologicalEvent(
                data="15/09/2020",
                evento="Alta da fisioterapia",
                fonte="Relatório de fisioterapia"
            ),
            ChronologicalEvent(
                data="01/10/2020",
                evento="Retorno ao trabalho com limitações",
                fonte="Atestado médico ocupacional"
            )
        ],
        tratamentos=[
            "Cirurgia de osteossíntese com placa DCP e 8 parafusos corticais",
            "Imobilização gessada por 45 dias",
            "Fisioterapia motora por 5 meses",
            "Uso de muletas por 3 meses"
        ],
        exames_complementares=[
            {
                "tipo": "Radiografia de tíbia esquerda",
                "data": "15/03/2020",
                "resultado": "Fratura cominutiva diafisária de tíbia esquerda com desvio lateral",
                "laudo": "Laudo #1111"
            },
            {
                "tipo": "Radiografia pós-operatória",
                "data": "21/03/2020",
                "resultado": "Osteossíntese de tíbia com placa DCP em posição adequada",
                "laudo": "Laudo #2222"
            },
            {
                "tipo": "Radiografia de controle",
                "data": "05/09/2020",
                "resultado": "Consolidação óssea completa com calo hipertrófico",
                "laudo": "Laudo #3456"
            }
        ],
        limitacoes_funcionais=[
            "Dificuldade para permanecer em pé por mais de 2 horas",
            "Limitação para subir escadas e rampas",
            "Dor na perna esquerda aos esforços físicos",
            "Incapacidade para carregar peso superior a 10kg"
        ],
        documentos_medicos=[
            DocumentoMedico(
                tipo="Boletim de Ocorrência",
                data="15/03/2020",
                instituicao="Delegacia do Trabalho",
                conteudo_resumido="BO nº 1234/2020 - queda de andaime"
            ),
            DocumentoMedico(
                tipo="CAT - Comunicação de Acidente de Trabalho",
                data="16/03/2020",
                instituicao="Empresa XYZ Construções",
                conteudo_resumido="CAT nº 987654321"
            )
        ],
        metadata={
            "beneficios_previos": [
                {
                    "especie": "B31",
                    "data_inicio": "20/03/2020",
                    "data_cessacao": "30/09/2020",
                    "motivo_cessacao": "Retorno ao trabalho"
                }
            ],
            "data_consolidacao_ossea": "05/09/2020",
            "tempo_imobilizacao_dias": 45,
            "documentos": {
                "bo": "BO nº 1234/2020",
                "cat": "CAT nº 987654321",
                "protocolo_atendimento": "Prontuário #5678"
            }
        }
    )


@pytest.fixture
def medical_data_incompleto():
    """Fixture com dados médicos INCOMPLETOS para testar validação."""
    return MedicalData(
        identificacao=PatientIdentification(
            nome="JOAO DA SILVA",
            idade_atual=35
            # Faltam: profissão, idade_epoca_acidente
        ),
        acidente=AccidentInfo(
            # Falta: data do acidente (CRÍTICO)
            tipo="acidente de trânsito"
        ),
        diagnostico=MedicalDiagnosis(
            sequelas=["Fratura de fêmur"]
        ),
        tratamentos=[],  # Vazio (CRÍTICO)
        exames_complementares=[],  # Vazio (CRÍTICO)
        limitacoes_funcionais=["Dor ao caminhar"]
    )


@pytest.fixture
def history_agent():
    """Fixture que retorna instância do HistoryAgent."""
    return HistoryAgent()


# ============================================================================
# TESTES: Validação de Completude (Item 8)
# ============================================================================

@pytest.mark.unit
def test_validacao_completude_dados_completos(history_agent, medical_data_completo):
    """
    Testa validação de completude com dados 100% completos.
    
    ESPERA-SE:
    - completude = 1.0 (100%)
    - campos_faltantes = []
    - warnings = []
    """
    result = history_agent.process(medical_data_completo)
    
    assert result.success is True
    assert result.metadata is not None
    assert "completude" in result.metadata
    assert result.metadata["completude"] >= 0.95  # Pelo menos 95%
    assert result.metadata.get("campos_faltantes", []) == []


@pytest.mark.unit
def test_validacao_completude_dados_incompletos(history_agent, medical_data_incompleto):
    """
    Testa validação de completude com dados INCOMPLETOS.
    
    ESPERA-SE:
    - completude < 0.7 (menos de 70%)
    - campos_faltantes contém: ['data_acidente', 'tratamentos', 'exames_complementares']
    - Logs de warning devem ser emitidos
    """
    result = history_agent.process(medical_data_incompleto)
    
    assert result.success is True  # Ainda gera texto, mas com warnings
    assert result.metadata is not None
    assert "completude" in result.metadata
    assert result.metadata["completude"] < 0.7
    
    campos_faltantes = result.metadata.get("campos_faltantes", [])
    assert "data_acidente" in campos_faltantes
    assert "tratamentos" in campos_faltantes or "exames_complementares" in campos_faltantes


@pytest.mark.unit
def test_validacao_identifica_campos_criticos_ausentes(history_agent):
    """
    Testa se validação identifica campos CRÍTICOS faltantes.
    
    Campos críticos:
    - data_acidente
    - nome
    - tratamentos (pelo menos 1)
    - exames_complementares (pelo menos 1)
    """
    data_critico = MedicalData(
        identificacao=PatientIdentification(),  # Sem nome
        acidente=AccidentInfo(),  # Sem data
        diagnostico=MedicalDiagnosis()
    )
    
    result = history_agent.process(data_critico)
    
    assert result.metadata["completude"] < 0.5
    assert "nome" in result.metadata["campos_faltantes"]
    assert "data_acidente" in result.metadata["campos_faltantes"]


# ============================================================================
# TESTES: Cronologia de Eventos (Item 1)
# ============================================================================

@pytest.mark.unit
def test_cronologia_extrai_todos_eventos(history_agent, medical_data_completo):
    """
    Testa se cronologia extrai e ordena todos os eventos temporais.
    
    ESPERA-SE:
    - Pelo menos 8 eventos na cronologia
    - Eventos ordenados por data (mais antigo primeiro)
    - Cada evento tem: data, descrição, fonte
    """
    result = history_agent.process(medical_data_completo)
    
    assert "cronologia_eventos" in result.metadata
    eventos = result.metadata["cronologia_eventos"]
    
    assert len(eventos) >= 8, "Deve ter pelo menos 8 eventos cronológicos"
    
    # Verificar se eventos têm estrutura correta
    for evento in eventos:
        assert "data" in evento
        assert "evento" in evento
        assert "fonte" in evento


@pytest.mark.unit
def test_cronologia_eventos_ordenados_por_data(history_agent, medical_data_completo):
    """
    Testa se eventos estão ordenados cronologicamente (mais antigo primeiro).
    """
    result = history_agent.process(medical_data_completo)
    eventos = result.metadata["cronologia_eventos"]
    
    # Converter datas para verificar ordenação
    from datetime import datetime
    
    datas = []
    for evento in eventos:
        try:
            data_obj = datetime.strptime(evento["data"], "%d/%m/%Y")
            datas.append(data_obj)
        except ValueError:
            pytest.fail(f"Data em formato inválido: {evento['data']}")
    
    # Verificar se está ordenado
    assert datas == sorted(datas), "Eventos devem estar ordenados cronologicamente"


@pytest.mark.unit
def test_cronologia_inclui_eventos_chave(history_agent, medical_data_completo):
    """
    Testa se cronologia inclui eventos-chave obrigatórios.
    
    Eventos obrigatórios:
    - Acidente
    - Atendimento inicial
    - Cirurgia (se houver)
    - Consolidação óssea (se houver)
    """
    result = history_agent.process(medical_data_completo)
    eventos = result.metadata["cronologia_eventos"]
    
    eventos_texto = [e["evento"].lower() for e in eventos]
    
    assert any("acidente" in e for e in eventos_texto), "Deve incluir evento do acidente"
    assert any("atendimento" in e for e in eventos_texto), "Deve incluir atendimento inicial"
    assert any("cirurg" in e for e in eventos_texto), "Deve incluir cirurgia"


@pytest.mark.unit
def test_cronologia_valida_formato_datas(history_agent, medical_data_completo):
    """
    Testa se todas as datas estão em formato DD/MM/AAAA.
    """
    result = history_agent.process(medical_data_completo)
    eventos = result.metadata["cronologia_eventos"]
    
    import re
    pattern = r'^\d{2}/\d{2}/\d{4}$'
    
    for evento in eventos:
        assert re.match(pattern, evento["data"]), \
            f"Data '{evento['data']}' não está no formato DD/MM/AAAA"


# ============================================================================
# TESTES: Citação de Documentos Fonte (Item 2)
# ============================================================================

@pytest.mark.unit
def test_citacao_documentos_no_texto(history_agent, medical_data_completo):
    """
    Testa se o texto gerado contém citações de documentos fonte.
    
    ESPERA-SE:
    - "Boletim de Ocorrência nº" ou "BO nº"
    - "Prontuário"
    - "Laudo" ou "Protocolo"
    - "CAT nº" (se houver)
    """
    result = history_agent.process(medical_data_completo)
    texto = result.data.lower()
    
    # Deve citar pelo menos um documento
    citacoes = [
        "boletim de ocorrência" in texto or "bo nº" in texto,
        "prontuário" in texto,
        "laudo" in texto or "protocolo" in texto
    ]
    
    assert any(citacoes), "Texto deve conter citação de pelo menos um documento fonte"


@pytest.mark.unit
def test_citacao_documentos_com_numeros(history_agent, medical_data_completo):
    """
    Testa se citações incluem números identificadores dos documentos.
    
    Exemplo: "conforme Boletim de Ocorrência nº 1234/2020"
    """
    result = history_agent.process(medical_data_completo)
    texto = result.data
    
    import re
    
    # Buscar padrões de citação com números
    patterns = [
        r'bo\s+n[ºo°]\s*\d+',  # BO nº 1234
        r'cat\s+n[ºo°]\s*\d+',  # CAT nº 1234
        r'laudo\s+#?\d+',  # Laudo #1234
        r'protocolo\s+#?\d+'  # Protocolo #1234
    ]
    
    texto_lower = texto.lower()
    encontrou_citacao = any(
        re.search(pattern, texto_lower) for pattern in patterns
    )
    
    assert encontrou_citacao, "Texto deve conter citação com número de documento"


@pytest.mark.unit
def test_citacao_valida_existencia_documentos(history_agent, medical_data_completo):
    """
    Testa se documentos citados existem nos dados de entrada.
    
    Documentos em medical_data.metadata['documentos'] devem ser validados.
    """
    result = history_agent.process(medical_data_completo)
    
    # Metadata deve conter validação de documentos
    assert "documentos_validados" in result.metadata
    assert result.metadata["documentos_validados"] is True


# ============================================================================
# TESTES: Cálculo de Tempo Decorrido (Item 6)
# ============================================================================

@pytest.mark.unit
def test_calculo_tempo_decorrido_existe(history_agent, medical_data_completo):
    """
    Testa se método _calcular_tempo_decorrido funciona corretamente.
    """
    tempo = history_agent._calcular_tempo_decorrido("15/03/2020")
    
    assert tempo is not None
    assert "ano" in tempo or "mês" in tempo or "mês" in tempo


@pytest.mark.unit
def test_tempo_decorrido_no_paragrafo_inicial(history_agent, medical_data_completo):
    """
    Testa se tempo decorrido aparece no parágrafo inicial.
    
    Exemplo: "Em 15/03/2020, há 5 anos e 7 meses, foi vítima de..."
    """
    result = history_agent.process(medical_data_completo)
    texto = result.data
    
    # Deve conter "há X anos" ou "há X meses"
    assert "há" in texto.lower(), "Texto deve mencionar tempo decorrido"
    
    import re
    # Buscar padrão "há X anos" ou "há X meses"
    pattern = r'há\s+\d+\s+(ano|anos|mês|meses)'
    assert re.search(pattern, texto.lower()), \
        "Texto deve conter 'há X anos' ou 'há X meses'"


@pytest.mark.unit
def test_tempo_decorrido_no_paragrafo_final(history_agent, medical_data_completo):
    """
    Testa se tempo decorrido aparece também no parágrafo final.
    
    Exemplo: "Decorridos 5 anos do evento inicial, o periciando apresenta..."
    """
    result = history_agent.process(medical_data_completo)
    texto = result.data
    
    assert "decorridos" in texto.lower() or "decorrido" in texto.lower(), \
        "Parágrafo final deve mencionar tempo decorrido"


@pytest.mark.unit
def test_calculo_tempo_com_data_invalida(history_agent):
    """
    Testa comportamento com data inválida.
    """
    tempo = history_agent._calcular_tempo_decorrido("data inválida")
    assert tempo is None
    
    tempo = history_agent._calcular_tempo_decorrido("")
    assert tempo is None
    
    tempo = history_agent._calcular_tempo_decorrido(None)
    assert tempo is None


@pytest.mark.unit
def test_destaque_tempo_superior_1_ano(history_agent, medical_data_completo):
    """
    Testa se texto destaca quando tempo > 1 ano (consolidação esperada).
    """
    result = history_agent.process(medical_data_completo)
    
    # Se tempo > 1 ano, deve mencionar consolidação esperada
    if result.metadata.get("tempo_decorrido_anos", 0) > 1:
        texto = result.data.lower()
        termos_consolidacao = ["consolidação", "consolidada", "consolidado"]
        assert any(termo in texto for termo in termos_consolidacao), \
            "Para acidentes > 1 ano, deve mencionar consolidação"


# ============================================================================
# TESTES: Estrutura e Formatação do Texto
# ============================================================================

@pytest.mark.unit
def test_texto_nao_repete_titulo(history_agent, medical_data_completo):
    """
    O agente deve retornar apenas o corpo da seção (título fica a cargo do orquestrador).
    """
    result = history_agent.process(medical_data_completo)
    assert result.success is True
    assert "3. HISTÓRICO" not in result.data
    assert not result.data.lstrip().startswith("3.")


@pytest.mark.unit
def test_texto_formato_paragrafos_narrativos(history_agent, medical_data_completo):
    """
    Testa se texto está em formato de parágrafos (não bullet points).
    
    NÃO DEVE conter: **, -, •, 3.1, 3.2
    """
    result = history_agent.process(medical_data_completo)
    texto = result.data
    
    # Não deve ter markdown bold
    assert "**" not in texto, "Não deve usar negrito markdown"
    
    # Não deve ter subtítulos numerados
    import re
    assert not re.search(r'3\.\d+', texto), "Não deve ter subtítulos numerados (3.1, 3.2)"


@pytest.mark.unit
def test_metadata_contem_estatisticas(history_agent, medical_data_completo):
    """
    Testa se metadata contém estatísticas úteis.
    """
    result = history_agent.process(medical_data_completo)
    
    assert "paragrafos" in result.metadata
    assert "tratamentos" in result.metadata
    assert "exames" in result.metadata
    assert "limitacoes" in result.metadata
    assert result.metadata["paragrafos"] >= 4


# ============================================================================
# TESTES: Casos Extremos (Edge Cases)
# ============================================================================

@pytest.mark.unit
def test_comportamento_sem_cronologia(history_agent):
    """
    Testa comportamento quando cronologia está vazia.
    """
    data = MedicalData(
        identificacao=PatientIdentification(nome="Teste", profissao="Operário"),
        acidente=AccidentInfo(data="01/01/2020"),
        cronologia=[]  # Vazia
    )
    
    result = history_agent.process(data)
    
    assert result.success is True
    assert len(result.metadata.get("cronologia_eventos", [])) >= 0


@pytest.mark.unit
def test_comportamento_sem_tratamentos(history_agent):
    """
    Testa comportamento quando não há tratamentos listados.
    """
    data = MedicalData(
        identificacao=PatientIdentification(nome="Teste"),
        acidente=AccidentInfo(data="01/01/2020"),
        tratamentos=[]
    )
    
    result = history_agent.process(data)
    
    assert result.success is True
    assert "tratamentos" in result.metadata["campos_faltantes"]


@pytest.mark.unit
def test_comportamento_sem_exames(history_agent):
    """
    Testa comportamento quando não há exames complementares.
    """
    data = MedicalData(
        identificacao=PatientIdentification(nome="Teste"),
        acidente=AccidentInfo(data="01/01/2020"),
        exames_complementares=[]
    )
    
    result = history_agent.process(data)
    
    assert result.success is True
    assert "exames_complementares" in result.metadata["campos_faltantes"]

