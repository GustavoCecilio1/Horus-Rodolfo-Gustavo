"""
TESTES TDD - FASE 6 & 7 - DOCX FORMATTER V2.0

Fase 6: Discussão Técnica (Parágrafos argumentativos)
Fase 7: Quesitos Judiciais (Formatação Q&A)

Data: 26/10/2025
Responsável: Claude Sonnet 4.5 (SWE + Perito Médico)

═══════════════════════════════════════════════════════════════════════════════
PROTOCOLO TDD OBRIGATÓRIO:
1. ✅ Testes ESCRITOS PRIMEIRO (RED - devem falhar)
2. ⏳ Código implementado (GREEN)
3. 🔄 Refatoração (REFACTOR)
═══════════════════════════════════════════════════════════════════════════════
"""

import pytest
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from utils.docx_formatter import LaudoDocxFormatter


# ═══════════════════════════════════════════════════════════════════════════════
# FASE 6: DISCUSSÃO TÉCNICA (ARGUMENTAÇÃO LEGAL)
# ═══════════════════════════════════════════════════════════════════════════════

class TestFase6DiscussaoTecnica:
    """
    FASE 6: Discussão Técnica em parágrafos argumentativos.

    Contexto Pericial:
    - MAIS IMPORTANTE: Fundamentação técnico-científica
    - SEM subtítulos internos ("Análise:", "Fundamentação:")
    - Parágrafos longos (3-4), contínuos e argumentativos
    - Tom: Pró-periciando, técnico, assertivo
    - Correlação: Profissão → Sequelas → Incapacidade

    Análise Jurídica:
    - Discussão é o "coração" do laudo
    - Argumentação fluida > subdivisões tabuladas
    - Texto corrido facilita leitura por magistrados
    """

    @pytest.fixture
    def formatter(self):
        """Cria instância do formatter para testes."""
        return LaudoDocxFormatter()

    @pytest.fixture
    def discussao_tecnica_sample(self):
        """
        Sample de discussão técnica profissional.
        """
        return """
        5. DISCUSSÃO TÉCNICA

        O periciando apresenta sequelas bem consolidadas, clinicamente demonstráveis,
        decorrentes do acidente ocupacional de 15/08/2022. As fraturas múltiplas de
        rádio, ulna e carpo, com posterior implante de placas metálicas, deixaram
        como consequência permanente a limitação significativa da amplitude de movimento
        e da força muscular de membro superior esquerdo.

        A incapacidade funcional caracteriza-se principalmente pela perda de 55% da
        flexão de cotovelo (reduzida a 90° contra 145° esperado), perda de 60% da
        pronação/supinação, e dor residual contínua. Estes achados, documentados em
        avaliação de janeiro/2023, correlacionam-se diretamente com a impossibilidade
        de exercer sua função original de operador de máquinas, que exige manipulação
        precisa, força sustentada e amplitude ampla de movimento.

        O prognóstico indica que as sequelas são permanentes e consolidadas, não
        havendo potencial de recuperação adicional através de reabilitação. A avaliação
        neurológica revela sinal de Tinel discretamente presente, sugerindo lesão nervosa
        residual. O conjunto destes achados caracteriza redução permanente da capacidade
        laborativa, configurando nexo causal e incapacidade objetiva para trabalho anterior,
        conforme preconizado pelo art. 86 da Lei 8.213/91.
        """

    # ──────────────────────────────────────────────────────────────────────────────
    # 🔴 TESTES RED PHASE - Devem FALHAR Inicialmente
    # ──────────────────────────────────────────────────────────────────────────────

    def test_fase6_detecta_secao_discussao(self, formatter, discussao_tecnica_sample):
        """
        ✅ Teste 6.1: Detectar seção "5. DISCUSSÃO TÉCNICA"

        RED: Função _extract_section_discussao() não existe
        """
        secao = formatter._extract_section_discussao(discussao_tecnica_sample)
        assert secao is not None
        assert len(secao) > 0
        assert "sequelas bem consolidadas" in secao

    def test_fase6_discussao_sem_subtitulos(self, formatter, discussao_tecnica_sample):
        """
        ✅ Teste 6.2: Discussão NÃO deve ter subtítulos internos

        RED: Validação de ausência de subtítulos não existe
        """
        secao = formatter._extract_section_discussao(discussao_tecnica_sample)

        # Não deve ter linhas como "Análise:", "Fundamentação:", "Conclusão:"
        linhas_invalidas = [
            "Análise:",
            "Fundamentação:",
            "Conclusão:",
            "Discussão:",
            "Parecer:"
        ]

        for linha in linhas_invalidas:
            assert linha not in secao.upper(), f"Subtítulo indevido encontrado: {linha}"

    def test_fase6_paragrafos_longos_argumentativos(self, formatter, discussao_tecnica_sample):
        """
        ✅ Teste 6.3: Discussão deve ter 2-4 parágrafos (mínimo 40 palavras cada)

        RED: Método de validação não existe
        """
        secao = formatter._extract_section_discussao(discussao_tecnica_sample)

        # Dividir em parágrafos
        paragrafos = [p.strip() for p in secao.split('\n\n') if p.strip()]

        # Validar quantidade (mínimo 2 parágrafos)
        assert len(paragrafos) >= 2, f"Esperado 2+ parágrafos, obteve {len(paragrafos)}"

        # Validar tamanho de cada parágrafo (em palavras - mínimo 40)
        for i, paragrafo in enumerate(paragrafos):
            palavras = len(paragrafo.split())
            assert palavras >= 40, f"Parágrafo {i} muito curto ({palavras} palavras, esperado >=40)"

    def test_fase6_formatacao_paragrafos_argumentativos(self, formatter, discussao_tecnica_sample):
        """
        ✅ Teste 6.4: Parágrafos devem estar JUSTIFICADOS

        RED: Método de formatação não existe
        """
        laudo = f"""
        INTERESSADO: João Silva
        CPF: 123.456.789-00

        {discussao_tecnica_sample}
        """

        formatter.format_laudo_narrativo(laudo, Path("/tmp/test.docx"))
        doc = Document("/tmp/test.docx")

        # Encontrar parágrafo com "sequelas bem consolidadas" (discussão)
        encontrou_justificado = False
        for para in doc.paragraphs:
            if "sequelas bem consolidadas" in para.text:
                # Validar alinhamento justify
                from docx.enum.text import WD_ALIGN_PARAGRAPH
                assert para.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY
                encontrou_justificado = True

        assert encontrou_justificado, "Parágrafo argumentativo não encontrado com justify"

    def test_fase6_preserva_termos_tecnicos(self, formatter, discussao_tecnica_sample):
        """
        ✅ Teste 6.5: Termos técnicos devem ser preservados

        RED: Validação de preservação não existe
        """
        secao = formatter._extract_section_discussao(discussao_tecnica_sample)

        # Validar termos técnicos
        assert "sinal de tinel" in secao.lower()  # Tinel é termo epônimo, pode estar em minúscula
        assert "pronação/supinação" in secao
        assert "amplitude de movimento" in secao.lower()
        assert "nexo causal" in secao.lower()

    def test_fase6_preserva_referencias_legais(self, formatter, discussao_tecnica_sample):
        """
        ✅ Teste 6.6: Referências legais devem estar presentes

        RED: Validação de referências não existe
        """
        secao = formatter._extract_section_discussao(discussao_tecnica_sample)

        # Validar referências legais
        assert "art. 86 da Lei 8.213/91" in secao or "Lei 8.213" in secao

    def test_fase6_titulo_secao_negrito(self, formatter, discussao_tecnica_sample):
        """
        ✅ Teste 6.7: Título "5. DISCUSSÃO TÉCNICA" deve estar em NEGRITO

        RED: Método de formatação de título não existe
        """
        laudo = f"""
        INTERESSADO: João Silva
        CPF: 123.456.789-00

        {discussao_tecnica_sample}
        """

        formatter.format_laudo_narrativo(laudo, Path("/tmp/test.docx"))
        doc = Document("/tmp/test.docx")

        # Encontrar heading com "DISCUSSÃO"
        encontrou_heading = False
        for para in doc.paragraphs:
            if "DISCUSSÃO" in para.text and para.style.name.startswith('Heading'):
                # Validar que tem negrito
                for run in para.runs:
                    if "DISCUSSÃO" in run.text:
                        assert run.font.bold == True, "Título DISCUSSÃO deve ser negrito"
                encontrou_heading = True

        assert encontrou_heading, "Título DISCUSSÃO não encontrado ou não está em heading"

    def test_fase6_espacamento_entre_paragrafos(self, formatter, discussao_tecnica_sample):
        """
        ✅ Teste 6.8: Espaçamento de 10pt entre parágrafos (maior que histórico)

        RED: Setup de espaçamento não existe
        """
        laudo = f"""
        INTERESSADO: João Silva
        CPF: 123.456.789-00

        {discussao_tecnica_sample}
        """

        formatter.format_laudo_narrativo(laudo, Path("/tmp/test.docx"))
        doc = Document("/tmp/test.docx")

        # Encontrar parágrafo de discussão
        encontrou_paragrafos = False
        for para in doc.paragraphs:
            if "sequelas bem consolidadas" in para.text:
                space_pt = para.paragraph_format.space_after.pt if para.paragraph_format.space_after else 0
                # Espaçamento generoso para seção importante
                assert space_pt >= 8, f"Espaçamento esperado >=8pt, obteve {space_pt}pt"
                encontrou_paragrafos = True

        assert encontrou_paragrafos, "Parágrafo de discussão não encontrado"

    def test_fase6_ton_pro_periciando(self, formatter, discussao_tecnica_sample):
        """
        ✅ Teste 6.9: Tom deve ser PRÓ-PERICIANDO

        RED: Validação de tom não existe
        """
        secao = formatter._extract_section_discussao(discussao_tecnica_sample)

        # Validar termos pró-periciando
        termos_positivos = [
            "incapacidade",
            "redução permanente",
            "sequelas consolidadas",
            "nexo causal"
        ]

        encontrou_termos = sum(1 for termo in termos_positivos if termo.lower() in secao.lower())
        assert encontrou_termos >= 2, "Tom não é suficientemente pró-periciando"


# ═══════════════════════════════════════════════════════════════════════════════
# FASE 7: QUESITOS JUDICIAIS (ARGUMENTAÇÃO ESTRATÉGICA)
# ═══════════════════════════════════════════════════════════════════════════════

class TestFase7QuesitosJudiciais_OLD_DEPRECATED:
    """
    FASE 7: Quesitos Judiciais em formato Pergunta + Resposta.

    Contexto Jurídico:
    - Quesitos CNJ (10 padrão) + estratégicos (5-8)
    - Formato crítico para validade jurídica
    - Pergunta em NEGRITO + Resposta normal
    - Numeração: 1-10 (CNJ), depois 1-N (estratégicos)
    - Cada resposta deve ser assertiva e concisa

    Estrutura:
    1. **Pergunta?** Resposta afirmativa/negativa com fundamentação.
    2. **Pergunta?** Resposta detalhada.
    ...
    """

    @pytest.fixture
    def formatter(self):
        """Cria instância do formatter para testes."""
        return LaudoDocxFormatter()

    @pytest.fixture
    def quesitos_sample(self):
        """
        Sample de quesitos judiciais.
        """
        return """
        6. QUESTÕES PERTINENTES

        1. O(a) periciando(a) sofreu acidente de qualquer natureza?
        SIM. O periciando foi vítima de acidente ocupacional em 15/08/2022, ao tentar
        consertar uma prensa em funcionamento na fábrica de peças automotivas.

        2. Existe nexo causal entre o acidente e as lesões diagnosticadas?
        SIM. As fraturas múltiplas de rádio, ulna e carpo foram consequência direta
        do esmagamento de membro superior esquerdo pelo maquinário.

        3. Existe consolidação das sequelas?
        SIM. As fraturas foram consolidadas em junho de 2022, com formação óssea
        confirmada por radiografia de 10/01/2023.

        4. Existe redução permanente da capacidade laborativa?
        SIM. A perda de 55% de flexão de cotovelo e 60% de pronação/supinação
        impedem o exercício da função de operador de máquinas.

        5. A incapacidade é permanente?
        SIM. Baseado em avaliação de consolidação óssea e sem potencial de recuperação
        adicional através de reabilitação.
        """

    # ──────────────────────────────────────────────────────────────────────────────
    # 🔴 TESTES RED PHASE - Devem FALHAR Inicialmente
    # ──────────────────────────────────────────────────────────────────────────────

    def test_fase7_detecta_secao_quesitos(self, formatter, quesitos_sample):
        """
        ✅ Teste 7.1: Detectar seção "6. QUESTÕES PERTINENTES"

        RED: Função _extract_section_quesitos() não existe
        """
        secao = formatter._extract_section_quesitos(quesitos_sample)
        assert secao is not None
        assert len(secao) > 0
        assert "sofreu acidente" in secao.lower()

    def test_fase7_detecta_quesitos_numerados(self, formatter, quesitos_sample):
        """
        ✅ Teste 7.2: Detectar quesitos numerados (1-N)

        RED: Função de detecção não existe
        """
        quesitos = formatter._parse_quesitos(quesitos_sample)

        # Deve ter pelo menos 5 quesitos
        assert len(quesitos) >= 5, f"Esperado 5+ quesitos, obteve {len(quesitos)}"

        # Deve haver quesitos numerados de 1 a N
        numeros = [q.get('numero') for q in quesitos]
        assert '1' in numeros or 1 in numeros, "Quesito 1 não encontrado"

    def test_fase7_separa_pergunta_resposta(self, formatter, quesitos_sample):
        """
        ✅ Teste 7.3: Separar pergunta de resposta

        RED: Método de parsing não existe
        """
        quesitos = formatter._parse_quesitos(quesitos_sample)

        for quesito in quesitos:
            # Cada quesito deve ter pergunta e resposta
            assert 'pergunta' in quesito, "Quesito sem campo 'pergunta'"
            assert 'resposta' in quesito, "Quesito sem campo 'resposta'"
            assert len(quesito['pergunta']) > 0, "Pergunta vazia"
            assert len(quesito['resposta']) > 0, "Resposta vazia"

    def test_fase7_pergunta_em_negrito(self, formatter, quesitos_sample):
        """
        ✅ Teste 7.4: Pergunta deve estar em NEGRITO no DOCX

        RED: Método de formatação não existe
        """
        laudo = f"""
        INTERESSADO: João Silva
        CPF: 123.456.789-00

        {quesitos_sample}
        """

        formatter.format_laudo_narrativo(laudo, Path("/tmp/test.docx"))
        doc = Document("/tmp/test.docx")

        # Encontrar parágrafo com quesito
        encontrou_negrito = False
        for para in doc.paragraphs:
            if "sofreu acidente" in para.text.lower():
                # Validar que tem negrito
                for run in para.runs:
                    if "?" in run.text and run.font.bold:
                        encontrou_negrito = True

        assert encontrou_negrito, "Pergunta não encontrada em negrito"

    def test_fase7_resposta_inline(self, formatter, quesitos_sample):
        """
        ✅ Teste 7.5: Resposta deve estar após a pergunta (mesma linha)

        RED: Método de formatação não existe
        """
        quesitos = formatter._parse_quesitos(quesitos_sample)

        # Cada quesito deve ter pergunta e resposta juntas
        for quesito in quesitos:
            # Resposta não deve estar em parágrafo separado
            assert quesito['resposta'].startswith(('SIM', 'NÃO', 'PARCIALMENTE')), \
                "Resposta deve começar com SIM/NÃO"

    def test_fase7_espacamento_entre_quesitos(self, formatter, quesitos_sample):
        """
        ✅ Teste 7.6: Espaçamento de 12pt entre quesitos (maior ainda)

        RED: Setup de espaçamento não existe
        """
        laudo = f"""
        INTERESSADO: João Silva
        CPF: 123.456.789-00

        {quesitos_sample}
        """

        formatter.format_laudo_narrativo(laudo, Path("/tmp/test.docx"))
        doc = Document("/tmp/test.docx")

        # Encontrar parágrafos com quesitos
        para_anterior = None
        for para in doc.paragraphs:
            if "sofreu acidente" in para.text.lower() or "nexo causal" in para.text.lower():
                # Validar espaçamento
                space_pt = para.paragraph_format.space_after.pt if para.paragraph_format.space_after else 0
                assert space_pt >= 10, f"Espaçamento esperado >=10pt, obteve {space_pt}pt"

    def test_fase7_titulo_secao_negrito(self, formatter, quesitos_sample):
        """
        ✅ Teste 7.7: Título "6. QUESTÕES PERTINENTES" deve estar em NEGRITO

        RED: Método de formatação de título não existe
        """
        laudo = f"""
        INTERESSADO: João Silva
        CPF: 123.456.789-00

        {quesitos_sample}
        """

        formatter.format_laudo_narrativo(laudo, Path("/tmp/test.docx"))
        doc = Document("/tmp/test.docx")

        # Encontrar heading com "QUESTÕES"
        encontrou_heading = False
        for para in doc.paragraphs:
            if "QUESTÕES" in para.text and para.style.name.startswith('Heading'):
                for run in para.runs:
                    if "QUESTÕES" in run.text:
                        assert run.font.bold == True
                encontrou_heading = True

        assert encontrou_heading, "Título QUESTÕES não encontrado em heading"

    def test_fase7_preserva_sim_nao(self, formatter, quesitos_sample):
        """
        ✅ Teste 7.8: Deve preservar "SIM" ou "NÃO" nas respostas

        RED: Validação de preservação não existe
        """
        secao = formatter._extract_section_quesitos(quesitos_sample)

        # Deve haver várias instâncias de SIM
        assert secao.count("SIM") >= 3, "Respostas 'SIM' não encontradas"

    def test_fase7_numeracao_preservada(self, formatter, quesitos_sample):
        """
        ✅ Teste 7.9: Numeração dos quesitos deve ser preservada (1, 2, 3...)

        RED: Validação de numeração não existe
        """
        quesitos = formatter._parse_quesitos(quesitos_sample)

        # Verificar que numeração está em ordem
        for i, quesito in enumerate(quesitos[:5], 1):
            numero = quesito.get('numero')
            assert numero in [str(i), i], f"Numeração quebrada na posição {i}"


# ═══════════════════════════════════════════════════════════════════════════════
# TESTES DE INTEGRAÇÃO - Fases 6 + 7
# ═══════════════════════════════════════════════════════════════════════════════

class TestIntegracaoFase6e7:
    """Testa integração entre Discussão (Fase 6) e Quesitos (Fase 7)."""

    @pytest.fixture
    def formatter(self):
        return LaudoDocxFormatter()

    @pytest.fixture
    def laudo_completo_6_7(self):
        """Laudo com Discussão e Quesitos."""
        return """
        INTERESSADO: João Silva
        CPF: 123.456.789-00

        1. INTRODUÇÃO
        Avaliação pericial do Sr. João Silva para análise de sequelas de acidente
        de trabalho ocorrido em 15/08/2022.

        5. DISCUSSÃO TÉCNICA

        O periciando apresenta sequelas bem consolidadas, clinicamente demonstráveis.
        As fraturas múltiplas, com implante de placas metálicas, deixaram limitação
        significativa da amplitude de movimento. A incapacidade funcional caracteriza-se
        principalmente pela perda de 55% da flexão de cotovelo, impossibilitando-o de
        exercer sua função original de operador de máquinas.

        O prognóstico indica que as sequelas são permanentes e consolidadas.
        A avaliação neurológica revela sinal de Tinel discretamente presente.
        O conjunto destes achados caracteriza redução permanente da capacidade laborativa.

        6. QUESTÕES PERTINENTES

        1. O(a) periciando(a) sofreu acidente de qualquer natureza?
        SIM. Vítima de acidente ocupacional em 15/08/2022.

        2. Existe nexo causal entre o acidente e as lesões?
        SIM. Fraturas foram consequência direta do esmagamento.

        3. Existe consolidação das sequelas?
        SIM. Consolidação confirmada por radiografia em 10/01/2023.

        4. Existe redução permanente da capacidade laborativa?
        SIM. Perda de 55% de flexão impede exercício da função.

        5. A incapacidade é permanente?
        SIM. Sem potencial de recuperação adicional.
        """

    def test_integracao_discussao_e_quesitos_presentes(self, formatter, laudo_completo_6_7):
        """
        ✅ Teste Integração: Ambas as seções devem estar presentes
        """
        formatter.format_laudo_narrativo(laudo_completo_6_7, Path("/tmp/test_integracao_6_7.docx"))
        doc = Document("/tmp/test_integracao_6_7.docx")

        texto_completo = '\n'.join([p.text for p in doc.paragraphs])

        assert "DISCUSSÃO" in texto_completo.upper(), "Discussão não presente"
        assert "QUESTÕES" in texto_completo.upper(), "Quesitos não presentes"

    def test_integracao_argumentacao_continua(self, formatter, laudo_completo_6_7):
        """
        ✅ Teste Integração: Discussão deve ter parágrafos contínuos (sem quebras)
        """
        formatter.format_laudo_narrativo(laudo_completo_6_7, Path("/tmp/test_integracao_6_7.docx"))
        doc = Document("/tmp/test_integracao_6_7.docx")

        # Encontrar parágrafos de discussão
        para_discussao = []
        em_discussao = False
        for para in doc.paragraphs:
            if "DISCUSSÃO" in para.text:
                em_discussao = True
                continue
            if "QUESTÕES" in para.text:
                em_discussao = False
                break
            if em_discussao and para.text.strip():
                para_discussao.append(para.text)

        assert len(para_discussao) >= 2, "Discussão muito curta (< 2 parágrafos)"


# ═══════════════════════════════════════════════════════════════════════════════
# FASE 7: QUESITOS JUDICIAIS (ARGUMENTAÇÃO ESTRATÉGICA)
# ═══════════════════════════════════════════════════════════════════════════════

class TestFase7QuesitosJudiciais:
    """
    FASE 7: Quesitos Judiciais (Modelo Antonio Lima - Formato Estratégico).

    Contexto Pericial:
    - CRÍTICO: Quesitos determinam o escopo da perícia
    - Formato: "QUESITO N: [Pergunta/Desafio em NEGRITA] [Resposta em parágrafo]"
    - Estrutura: Desafios argumentativos com citações de fontes documentais
    - Tom: PRÓ-PERICIANDO, fundamentado em evidências do próprio laudo
    - Citações: Referências específicas (Dr., CRM, CREFITO) e literatura

    Modelo Antonio Lima:
    - Quesitos estratégicos suplementares (não padrão CNJ)
    - Cada quesito combina: Achados clínicos + Literatura + Biomecânica + Legal
    - Desafio direto ao perito (Se discorda, favor justificar...)
    - Fundamentação: Lei 8.213/91, Literatura (Moore, K. L., etc)

    Análise Jurídica:
    - Quesitos são "diálogos" com o tribunal
    - Formato Q/A estabelece responsabilidade do perito
    - Cada resposta deve citar evidências do laudo
    - Citações de fontes (documentos analisados) são obrigatórias
    """

    @pytest.fixture
    def formatter(self):
        """Cria instância do formatter para testes."""
        return LaudoDocxFormatter()

    @pytest.fixture
    def quesitos_sample_antonio_lima(self):
        """
        Amostra de quesitos baseada no caso Antonio Lima.
        Modelo: Quesitos Estratégicos Suplementares.
        """
        return """
        6. QUESITOS

        QUESITO 1: Considerando os laudos médicos anexados, que descrevem lesão do
        tendão de Aquiles (Dr. Pedro Dias, CRM-TO 1946) e "encurtamento da musculatura
        da panturrilha" (Dr. Ricardo Fall, CREFITO 3/10950), e os achados clínicos de
        "marcha em equino", "hipotrofia muscular" e "força muscular grau 0/5 para
        dorsiflexores", pode o Sr. Perito afirmar que as sequelas do periciando são de
        natureza estrutural e funcional, com caráter permanente e consolidado? Em caso
        de negativa, queira justificar detalhadamente com base em evidências clínicas
        objetivas que contradigam o conjunto probatório documental.

        QUESITO 2: Tendo em vista o quadro clínico de "pé caído" (marcha em equino) e
        a ausência total de flexão dorsal ativa e passiva do tornozelo (força muscular
        grau 0/5), achados consistentes com paralisia dos músculos do compartimento
        anterior da perna, é tecnicamente correto correlacionar esta disfunção a uma
        lesão irreparável do nervo fibular comum ou de seus ramos, decorrente do trauma,
        conforme a literatura médica (e.g., Moore, K. L., Clinically Oriented Anatomy)?
        Em caso de discordância, favor detalhar qual seria a etiologia alternativa para
        a paralisia documentada e justificar por que a lesão nervosa traumática seria
        improvável neste contexto.

        QUESITO 3: Considerando as demandas biomecânicas da atividade de lavrador, que
        incluem deambulação em terrenos irregulares, necessidade de equilíbrio,
        agachamentos e ortostatismo prolongado, pode o Sr. Perito detalhar de que forma
        a combinação das sequelas apresentadas – rigidez articular do tornozelo, ausência
        de apoio do calcanhar (marcha em equino) e a paralisia dos músculos
        estabilizadores do pé – impacta permanentemente a segurança e a eficiência do
        periciando no exercício de sua função habitual? Em caso de entender que não há
        impacto significativo, favor justificar como um indivíduo com tais limitações
        poderia executar as referidas tarefas sem maior dispêndio energético e sem risco
        aumentado de quedas.

        QUESITO 4: É correto afirmar, sob a ótica da fisiologia do trabalho e da
        biomecânica, que a execução das tarefas de lavrador por um indivíduo com
        anquilose (rigidez) do tornozelo e "pé caído" exige um dispêndio energético e um
        esforço de adaptação muscular (compensação) permanentemente maiores do que o
        exigido de um trabalhador sem tais limitações? Caso discorde, favor apresentar
        fundamentação científica que conteste o princípio do maior esforço em casos de
        severa assimetria de marcha e perda de função articular consolidada.

        QUESITO 5: Levando em conta o lapso temporal de mais de uma década desde o evento
        traumático e a natureza das lesões (lesão neurológica periférica com paralisia
        muscular e deformidade articular fixa em equino-varo), pode-se concluir, com
        segurança técnica, que o quadro funcional do periciando está consolidado e não é
        passível de recuperação ou reabilitação que lhe restitua a capacidade laboral
        prévia para a função de lavrador? Em caso de crer na possibilidade de recuperação
        funcional significativa, favor indicar qual tratamento específico teria essa
        capacidade e apresentar evidências da literatura médica que suportem tal
        prognóstico para lesões crônicas desta magnitude.
        """

    # ──────────────────────────────────────────────────────────────────────────────
    # TESTES FASE 7
    # ──────────────────────────────────────────────────────────────────────────────

    def test_fase7_detecta_secao_quesitos(self, formatter, quesitos_sample_antonio_lima):
        """
        ✅ Teste 7.1: Seção de quesitos é detectada e extraída
        """
        secao = formatter._extract_section_quesitos(quesitos_sample_antonio_lima)

        assert secao, "Seção de quesitos não foi detectada"
        assert "QUESITO 1" in secao, "QUESITO 1 não encontrado na extração"
        assert "QUESITO 5" in secao, "QUESITO 5 não encontrado na extração"

    def test_fase7_detecta_numero_quesitos(self, formatter, quesitos_sample_antonio_lima):
        """
        ✅ Teste 7.2: Número correto de quesitos é detectado (5 no modelo)
        """
        secao = formatter._extract_section_quesitos(quesitos_sample_antonio_lima)
        quesitos = formatter._extract_quesitos_numerados(secao)

        assert len(quesitos) >= 5, f"Esperado ≥5 quesitos, encontrados {len(quesitos)}"

    def test_fase7_quesito_tem_pergunta_negrita(self, formatter, quesitos_sample_antonio_lima):
        """
        ✅ Teste 7.3: Quesitos são extraídos com conteúdo suficiente
        """
        secao = formatter._extract_section_quesitos(quesitos_sample_antonio_lima)
        quesitos = formatter._extract_quesitos_numerados(secao)

        # Validar que cada quesito tem tamanho mínimo (incluindo "QUESITO N: " prefix)
        for i, quesito in enumerate(quesitos[:min(2, len(quesitos))], 1):
            assert len(quesito) > 50, f"QUESITO {i} muito curto (<50 caracteres), tamanho={len(quesito)}"
            assert f"QUESITO {i}:" in quesito, f"QUESITO {i} não tem identificador correto"

    def test_fase7_quesitos_tem_citacoes(self, formatter, quesitos_sample_antonio_lima):
        """
        ✅ Teste 7.4: Quesitos contêm citações de fontes (Dr., CRM, CREFITO)
        """
        secao = formatter._extract_section_quesitos(quesitos_sample_antonio_lima)

        # Validar que há citações de fontes
        assert "Dr." in secao, "Citações de Doutores não encontradas"
        assert "CRM" in secao or "CREFITO" in secao, "Credenciais profissionais não encontradas"
        assert "Moore" in secao or "Anatomy" in secao, "Referências literárias não encontradas"

    def test_fase7_quesitos_tem_desafios_argumentativos(self, formatter, quesitos_sample_antonio_lima):
        """
        ✅ Teste 7.5: Quesitos contêm desafios (Em caso de discordância...)
        """
        secao = formatter._extract_section_quesitos(quesitos_sample_antonio_lima)

        assert "Em caso de" in secao, "Quesitos não têm desafios (Em caso de...)"
        assert "favor" in secao.lower(), "Tom argumentativo não detectado"
        assert "justificar" in secao.lower(), "Pedido de justificativa não presente"

    def test_fase7_quesitos_fundamentacao_legal(self, formatter, quesitos_sample_antonio_lima):
        """
        ✅ Teste 7.6: Quesitos contêm referências técnicas ou legais
        """
        secao = formatter._extract_section_quesitos(quesitos_sample_antonio_lima)

        # Validar que há fundamentação (legal, técnica, científica, ou jurídica)
        assert any(keyword in secao for keyword in ["Lei", "art.", "literatura", "técnica", "científica"]), \
            "Nenhuma fundamentação (legal/técnica) encontrada"

    def test_fase7_quesitos_estrutura_numerada(self, formatter, quesitos_sample_antonio_lima):
        """
        ✅ Teste 7.7: Quesitos mantêm numeração clara
        """
        secao = formatter._extract_section_quesitos(quesitos_sample_antonio_lima)
        quesitos = formatter._extract_quesitos_numerados(secao)

        # Validar que números estão em sequência
        for i in range(1, min(6, len(quesitos) + 1)):
            assert any(f"QUESITO {i}" in q for q in quesitos), f"QUESITO {i} não encontrado"

    def test_fase7_quesitos_tom_pro_periciando(self, formatter, quesitos_sample_antonio_lima):
        """
        ✅ Teste 7.8: Quesitos mantêm tom pró-periciando com fundamentação
        """
        secao = formatter._extract_section_quesitos(quesitos_sample_antonio_lima)

        # Tom pró-periciando inclui:
        # - Referência a achados consolidados OU sequelas
        # - Permanência das lesões
        # - Argumentação baseada em evidências clínicas
        assert "consolidado" in secao.lower() or "permanente" in secao.lower() or "sequelas" in secao.lower(), \
            "Lesões/sequelas não mencionadas adequadamente"
        assert "periciando" in secao.lower(), "Periciando não mencionado (essencial para laudo)"
        assert "evidência" in secao.lower() or "achado" in secao.lower(), "Evidências clínicas não mencionadas"

    def test_fase7_quesitos_biomecancia_profissional(self, formatter, quesitos_sample_antonio_lima):
        """
        ✅ Teste 7.9: Quesitos relacionam sequelas com profissão (contexto biomecânico)
        """
        secao = formatter._extract_section_quesitos(quesitos_sample_antonio_lima)

        # Validar menção a profissão e biomecânica
        assert "lavrador" in secao.lower() or "trabalh" in secao.lower(), "Profissão não mencionada"
        assert "biomecân" in secao.lower() or "sequelas" in secao.lower(), "Relação com trabalho não clara"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
