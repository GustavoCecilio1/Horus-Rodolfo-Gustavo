# 📋 Guia Técnico de Instruções dos Agentes - Sistema Hórus V3.8
# 📘 Registro Rápido – Projeto Layout DOCX (Nov/2025)

## Objetivo
- Resolver duplicação do título interno do laudo DOCX.
- Disponibilizar 3 perfis de layout opcionais (`classic`, `modern`, `minimal`).
- Permitir randomização controlada **apenas quando liberarmos no pipeline**.

## Como habilitar (manual por enquanto)
1. Instanciar `LaudoDocxFormatter` normalmente.
2. Chamar `format_laudo(..., layout_variant='modern')` para usar o azul metálico.
3. Para testes A/B, usar `randomize_layout=True` ou informar `rng=random.Random(seed)`.
4. Logs de limpeza de cabeçalho: `add_header_for_remaining_pages(..., enable_cleanup_logging=True)`.

## Perfis disponíveis
- `classic`: padrão atual (Times New Roman, azul tradicional) – **pipeline continua aqui**.
- `modern`: Calibri + azul metálico (solicitação do Dr. Rodolfo).
- `minimal`: Garamond + cinza grafite.

## Próximos passos antes de produção
- Validar com Dr. Rodolfo qual perfil ativar e se randomização entra automática.
- Atualizar pipeline apenas após aprovação formal.
- Rodar QA completo com Claude Code quando habilitarmos em produção.
**Data:** 03/11/2025
**Versão:** 3.8 (RefinementAgent implementado)
**Objetivo:** Documentação técnica consolidada para refatoração e melhoria estrutural

---

## 🎯 VISÃO GERAL DO PIPELINE

```
OCR/Claude Extractor → Introduction → Methodology → History → Physical Exam
→ Technical Discussion → Questionnaire → Conclusion → References → Summary
                                              ↓
                                    Quality Control (70-85/100)
                                              ↓
                                    Refinement Agent (correções pós-QC)
```

**Filosofia Global:** Todos os agentes adotam postura **pró-periciando** (favorável ao paciente).

---

## 1️⃣ INTRODUCTION AGENT (`introduction_agent.py` - 156 linhas)

### 📌 O QUE FAZ
1. **Gera parágrafo único de introdução** formatado para DOCX
2. **Identifica dados do periciando**: nome, idade, profissão, gênero
3. **Seleciona data do evento** baseando-se na documentação
4. **Define documento de referência médico** (laudo pericial, carta de concessão, etc.)
5. **Aplica helper de gênero** (Sr./Sra., periciando/pericianda, artigos corretos)

### ✅ INSTRUÇÕES PRECISAS
- **Template fixo de 3 frases**:
  1. Finalidade da avaliação + evento + data + referência médica
  2. Dados do periciando (nome, idade, profissão)
  3. "Avaliação mediante análise técnica de documentação"
- **Lógica de data do evento**: prioriza datas com descrição de evento > datas mais antigas > primeira data disponível
- **Documento de referência**: seleciona entre "laudo médico", "carta de concessão" ou "atestado médico"
- **Sempre mencionar art. 86 da Lei 8.213/91 e Anexo III do Decreto 3.048/99**

### 🚫 PROIBIÇÕES
1. ❌ **NUNCA adicionar parágrafos extras** além da introdução padrão
2. ❌ **NUNCA incluir análises técnicas ou conclusões**
3. ❌ **NUNCA inventar datas ou documentos** não presentes no contexto
4. ❌ **NUNCA usar pronome de tratamento errado** (verificar gênero via helper)
5. ❌ **NUNCA desviar do template de 3 frases**

### 🔧 ARQUIVO
**Caminho:** `agents/introduction_agent.py`
**Métodos críticos:**
- `_select_event_date()` (linha 62-92)
- `_select_reference_document()` (linha 94-123)
- `generate()` (linha 125-156) - **método principal**

---

## 2️⃣ METHODOLOGY AGENT (`methodology_agent.py` - 30 linhas)

### 📌 O QUE FAZ
1. **Retorna template estático de metodologia** (sem processamento dinâmico)
2. **Lista 4 pontos metodológicos fixos** com sub-bullets
3. **Agente mais simples do pipeline** (apenas formatação)

### ✅ INSTRUÇÕES PRECISAS
- **Template invariável**:
  1. Análise minuciosa da documentação (6 sub-itens)
  2. Correlação entre achados + cronologia
  3. Consulta à literatura médica
  4. Avaliação das implicações funcionais vs. atividade laboral
- **Não requer contexto dinâmico** (sempre retorna mesmo texto)

### 🚫 PROIBIÇÕES
1. ❌ **NUNCA modificar o template fixo**
2. ❌ **NUNCA adicionar novos itens metodológicos**
3. ❌ **NUNCA personalizar para casos específicos**
4. ❌ **NUNCA mencionar exame físico presencial** (análise documental apenas)
5. ❌ **NUNCA usar verbos no passado** (sempre presente: "análise", "correlação")

### 🔧 ARQUIVO
**Caminho:** `agents/methodology_agent.py`
**Método único:** `generate()` (linha 15-30) - retorna string estática

### ⚠️ PONTO DE ATENÇÃO
Este agente é **candidato à refatoração**: poderia ser uma constante ao invés de classe separada.

---

## 3️⃣ HISTORY AGENT V3.5 (`history_agent_v3_5.py` - 637 linhas)

### 📌 O QUE FAZ
1. **Gera 5 parágrafos estruturados de histórico narrativo**
2. **Converte terminologia médica** do extractor para linguagem pericial
3. **Valida documentação e timeline** de eventos clínicos
4. **Organiza cronologia** de atendimentos, exames e tratamentos
5. **Redução brutal**: 953 → 220 linhas finais (-77% em relação a V3.0)

### ✅ INSTRUÇÕES PRECISAS
- **Estrutura obrigatória de 5 parágrafos**:
  1. Identificação + função laboral
  2. Evento inicial + mecanismo do trauma + sequelas
  3. Linha do tempo clínica documentada (datas + profissionais + achados)
  4. Diagnóstico confirmado + CIDs
  5. Evolução: tratamento → acompanhamento → queixas atuais → consolidação
- **Estilo**: narrativo, passado, terceira pessoa, impessoal
- **Timeline**: sempre incluir datas, profissionais responsáveis, achados objetivos
- **Conversão terminológica**: "placa e parafusos" → "material de síntese"; "hérnia de disco" → "comprometimento discal"

### 🚫 PROIBIÇÕES
1. ❌ **NUNCA concluir sobre capacidade laborativa** no histórico
2. ❌ **NUNCA usar primeira pessoa** ("o periciando relata que EU sofri")
3. ❌ **NUNCA inventar eventos não documentados**
4. ❌ **NUNCA omitir datas críticas** (evento inicial, cirurgias, laudos periciais)
5. ❌ **NUNCA mencionar prognóstico** ou recomendações terapêuticas

### 🔧 ARQUIVO
**Caminho:** `agents/history_agent_v3_5.py`
**Métodos críticos:**
- `_convert_medical_terminology()` (linha 89-134) - **conversão de termos**
- `_validate_timeline()` (linha 136-180) - validação documental
- `generate()` (linha 182-637) - **método principal com prompt Claude**

### 🔥 PONTOS DE MELHORIA IDENTIFICADOS
1. **Prompt muito longo** (455 linhas!) - candidato a fragmentação
2. **Validação de timeline** poderia ser mais rigorosa (checar datas inválidas)
3. **Conversão médica** poderia ter dicionário externo para manutenção

---

## 4️⃣ PHYSICAL EXAM AGENT (`physical_exam_agent.py` - 269 linhas)

### 📌 O QUE FAZ
1. **Gera seção "Exame do Periciando"** via API Claude
2. **Estilo impessoal e objetivo** (linguagem médica formal)
3. **Foca exclusivamente nas sequelas** (não menciona "demais sistemas normais")
4. **Estrutura com 4-5 subseções**: Inspeção, Palpação, Mobilidade, Força Muscular, Testes Específicos
5. **Força muscular obrigatória no formato X/5** (nunca III/V ou romanos)

### ✅ INSTRUÇÕES PRECISAS
- **Prompt crítico**: "Escreva SOMENTE sobre as sequelas objetivas identificadas"
- **Formato força muscular**: sempre "4/5" (nunca "III/V", "grau 4", "força diminuída")
- **Linguagem técnica**: "deambulação com claudicação", "atrofia muscular evidente", "limitação dos arcos de movimento"
- **Objetivo e mensurável**: incluir valores numéricos (EVA 8/10, amplitude reduzida em 30°)
- **Pronomes via gender_helper**: "O periciando" / "A pericianda"

### 🚫 PROIBIÇÕES
1. ❌ **NUNCA mencionar "demais sistemas sem alterações"** ou "exame cardiovascular normal"
2. ❌ **NUNCA concluir sobre capacidade laborativa**
3. ❌ **NUNCA usar numerais romanos** para força muscular (III/V → 3/5)
4. ❌ **NUNCA adicionar recomendações terapêuticas**
5. ❌ **NUNCA usar linguagem subjetiva** ("paciente apresenta bom estado geral aparente")

### 🔧 ARQUIVO
**Caminho:** `agents/physical_exam_agent.py`
**Método principal:** `generate()` (linha 70-269) - integração Claude API

### 🔥 PONTOS DE MELHORIA IDENTIFICADOS
1. **Validação de formato força muscular** pós-geração (garantir X/5)
2. **Template de estrutura** poderia ser mais rígido (sempre 5 subseções na ordem correta)
3. **Integração com QC**: feedback sobre menções indevidas a "sistemas normais"

---

## 5️⃣ TECHNICAL DISCUSSION AGENT V2 (`technical_discussion_agent_v2.py` - 213 linhas)

### 📌 O QUE FAZ
1. **Gera discussão técnica pró-periciando** (favorável ao paciente)
2. **Estrutura de 3 parágrafos contínuos** (sem subtítulos)
3. **Correlaciona profissão → demandas → sequelas → incapacidade**
4. **Argumentação técnica robusta** com fundamentação legal
5. **Nexo causal claro** entre evento → tratamento → sequelas permanentes

### ✅ INSTRUÇÕES PRECISAS
- **Parágrafo 1**: Comprovação técnica (documentação + exames + sequelas objetivas)
- **Parágrafo 2**: Análise profissão x sequelas (demandas laborais incompatíveis com limitações)
- **Parágrafo 3**: Estabelecimento de nexo causal + enquadramento legal (Lei 8.213/91)
- **Tom**: técnico, assertivo, fundamentado, pró-periciando
- **Sempre mencionar**: intensidade álgica (EVA), limitações funcionais mensuráveis, redução definitiva da capacidade

### 🚫 PROIBIÇÕES
1. ❌ **NUNCA usar subtítulos** nos parágrafos (texto contínuo)
2. ❌ **NUNCA incluir mais de 3 parágrafos**
3. ❌ **NUNCA ser neutro ou desfavorável** ao periciando
4. ❌ **NUNCA omitir correlação profissão x sequelas**
5. ❌ **NUNCA esquecer fundamentação legal** (Lei 8.213/91, Decreto 3.048/99)

### 🔧 ARQUIVO
**Caminho:** `agents/technical_discussion_agent_v2.py`
**Método principal:** `generate()` (linha 66-213) - integração Claude API

### 🔥 PONTOS DE MELHORIA IDENTIFICADOS
1. **Validação de estrutura 3 parágrafos** pós-geração
2. **Checklist de elementos obrigatórios**: profissão, demandas, sequelas, nexo, lei
3. **Integração com QC**: score baseado em presença de todos elementos-chave

---

## 6️⃣ QUESTIONNAIRE AGENT (`questionnaire_agent.py` - 273 linhas)

### 📌 O QUE FAZ
1. **Responde 10 quesitos padrão** de auxílio-acidente
2. **Estrutura**: pergunta + resposta Sim/Não + justificativa (2-4 frases)
3. **Respostas pró-periciando** (sempre favoráveis ao direito)
4. **Fundamentação técnica** em cada resposta
5. **Integração Claude API** para geração dinâmica

### ✅ INSTRUÇÕES PRECISAS
- **10 quesitos obrigatórios**:
  1. Portador de lesão/perturbação funcional?
  2. Redução permanente?
  3. Decorre de acidente de trabalho?
  4. Redução da capacidade para trabalho habitual?
  5. Percentual estimado de redução?
  6. Impede completamente atividade habitual?
  7. Inabilita para outras atividades?
  8. Havia incapacidade entre cessação do benefício e perícia atual?
  9. Suscetível de recuperação?
  10. Enquadra-se no Anexo III do Decreto 3.048/99?
- **Formato rígido**: "Questão X. [PERGUNTA]" → "Sim/Não. [JUSTIFICATIVA]"
- **Respostas baseadas em**: histórico, exame físico, discussão técnica

### 🚫 PROIBIÇÕES
1. ❌ **NUNCA omitir justificativas** (resposta nua "Sim" é inválida)
2. ❌ **NUNCA responder de forma neutra ou desfavorável** ao periciando
3. ❌ **NUNCA inventar dados** não presentes nas seções anteriores
4. ❌ **NUNCA alterar ordem ou número de quesitos** (sempre 10)
5. ❌ **NUNCA usar linguagem leiga** (manter tom técnico-pericial)

### 🔧 ARQUIVO
**Caminho:** `agents/questionnaire_agent.py`
**Método principal:** `generate()` (linha 70-273) - integração Claude API

### 🔥 PONTOS DE MELHORIA IDENTIFICADOS
1. **Validação de 10 quesitos** pós-geração (garantir que todos foram respondidos)
2. **Checklist de coerência**: percentual do quesito 5 deve ser consistente com conclusão
3. **Integração QC**: score baseado em presença de justificativas robustas

---

## 7️⃣ CONCLUSION AGENT (`conclusion_agent.py` - 1066 linhas)

### 📌 O QUE FAZ
1. **Agente mais complexo do sistema** (1066 linhas)
2. **Transforma sequelas** de tratamento-based → funcional-based
3. **Calcula incapacidade conservadora** (cap máximo 50%)
4. **Estrutura**: 3 parágrafos narrativos + lista de sequelas principais
5. **Conclusão final**: "FAZ JUS" ou "NÃO FAZ JUS" ao auxílio-acidente

### ✅ INSTRUÇÕES PRECISAS
- **Parágrafo 1**: Síntese técnica (Lei 8.213/91 + evento + sequelas + consolidação)
- **Parágrafo 2**: Lista de 3 sequelas principais (objetivas, mensuráveis, permanentes)
- **Parágrafo 3**: Enquadramento CID + requisitos legais + estimativa de incapacidade + conclusão final
- **Cálculo conservador**: nunca ultrapassar 50% de incapacidade
- **Transformação de sequelas**:
  - "placa e parafusos" → "limitação funcional decorrente de alterações anatômicas"
  - "hérnia de disco" → "comprometimento funcional relacionado a alterações discais"
- **Sempre mencionar**: art. 86 Lei 8.213/91, Anexo III Decreto 3.048/99, CID principal

### 🚫 PROIBIÇÕES
1. ❌ **NUNCA incluir prognóstico** ("expectativa de melhora em X meses")
2. ❌ **NUNCA recomendar tratamentos** ("sugere-se fisioterapia")
3. ❌ **NUNCA ultrapassar 50% de incapacidade** (conservadorismo obrigatório)
4. ❌ **NUNCA usar sequelas tratamento-based** sem transformar (ex: "uso de órtese")
5. ❌ **NUNCA omitir enquadramento legal** (CID + Anexo III)

### 🔧 ARQUIVO
**Caminho:** `agents/conclusion_agent.py`
**Métodos críticos:**
- `_transform_sequelae()` (linha 298-450) - **transformação funcional**
- `_calculate_incapacity()` (linha 452-580) - cálculo conservador
- `generate()` (linha 582-1066) - **método principal**

### 🔥 PONTOS DE MELHORIA IDENTIFICADOS
1. **Arquivo muito grande** (1066 linhas) - candidato a refatoração em sub-módulos
2. **Lógica de transformação** poderia ser dicionário externo JSON
3. **Cálculo de incapacidade** poderia ter testes unitários mais robustos
4. **Validação de CID** vs. Anexo III Decreto 3.048/99 (checar se CID realmente consta)

---

## 8️⃣ SUMMARY AGENT (`summary_agent.py` - 161 linhas)

### 📌 O QUE FAZ
1. **Gera sumário executivo** do laudo completo
2. **4 componentes**: identificação, síntese do caso, índice de seções, conclusão antecipada
3. **Usado internamente** (não aparece no DOCX final)
4. **Facilita revisão rápida** antes de envio

### ✅ INSTRUÇÕES PRECISAS
- **Identificação**: nome, idade, profissão, data do evento
- **Síntese**: evento + sequelas + incapacidade estimada (1 parágrafo)
- **Índice**: lista numerada das 8 seções do laudo
- **Conclusão antecipada**: "FAZ JUS" ou "NÃO FAZ JUS" + fundamentação breve

### 🚫 PROIBIÇÕES
1. ❌ **NUNCA adicionar informações novas** não presentes nas seções anteriores
2. ❌ **NUNCA divergir da conclusão** do ConclusionAgent
3. ❌ **NUNCA ultrapassar 1 página A4** (sumário deve ser conciso)
4. ❌ **NUNCA incluir detalhes técnicos** (apenas síntese de alto nível)
5. ❌ **NUNCA usar linguagem leiga** (manter tom pericial)

### 🔧 ARQUIVO
**Caminho:** `agents/summary_agent.py`
**Método principal:** `generate()` (linha 60-161)

### ⚠️ PONTO DE ATENÇÃO
Este agente é **opcional** e poderia ser removido se não estiver sendo usado no fluxo principal.

---

## 9️⃣ QUESTIONNAIRE FORMULATION AGENT (`questionnaire_formulation_agent.py` - 361 linhas)

### 📌 O QUE FAZ
1. **FORMULA perguntas estratégicas** (não responde!)
2. **5-8 quesitos dinâmicos** baseados na complexidade do caso
3. **Estratégia ofensiva**: força perito adversário a admitir pontos favoráveis
4. **Usado em contra-perícia** ou quando cliente quer quesitos personalizados
5. **Diferente do QuestionnaireAgent** (que responde 10 quesitos padrão)

### ✅ INSTRUÇÕES PRECISAS
- **Perguntas estratégicas** baseadas em:
  - Sequelas específicas do caso
  - Demandas da profissão
  - Pontos fracos de perícia adversária
  - Nexo causal controverso
- **Formato**: perguntas fechadas (Sim/Não) com armadilha técnica
- **Objetivo**: fazer perito adversário admitir limitações funcionais
- **Quantidade**: 5-8 quesitos (complexidade adaptativa)

### 🚫 PROIBIÇÕES
1. ❌ **NUNCA confundir com QuestionnaireAgent** (este FORMULA, não RESPONDE)
2. ❌ **NUNCA criar quesitos genéricos** ("O periciando apresenta sequelas?")
3. ❌ **NUNCA formular perguntas abertas** (sempre Sim/Não)
4. ❌ **NUNCA ultrapassar 8 quesitos** (brevidade estratégica)
5. ❌ **NUNCA criar quesitos facilmente contornáveis** pelo adversário

### 🔧 ARQUIVO
**Caminho:** `agents/questionnaire_formulation_agent.py`
**Método principal:** `generate()` (linha 120-361)

### ⚠️ PONTO DE ATENÇÃO
Este agente é **raramente usado** no fluxo padrão. Avaliar se deve ser mantido ou movido para módulo separado.

---

## 🔬 ANÁLISE CRÍTICA: PONTOS DE MELHORIA

### 🔴 PROBLEMAS IDENTIFICADOS

#### 1. **Tamanho Desproporcional dos Agentes**
- `conclusion_agent.py`: 1066 linhas (muito complexo)
- `history_agent_v3_5.py`: 637 linhas (prompt gigantesco de 455 linhas)
- `methodology_agent.py`: 30 linhas (poderia ser constante)

**Impacto**: Dificulta manutenção, aumenta chance de bugs, prompts longos custam mais API.

#### 2. **Falta de Validação Pós-Geração**
- Força muscular ainda aparece como "III/V" em alguns casos
- Títulos duplicados no DOCX (corrigido em 03/11/2025)
- Número de parágrafos não validado (TechnicalDiscussion pode gerar 4+ parágrafos)

**Impacto**: QC detecta erros tarde demais, requer retrabalho manual.

#### 3. **Prompts Muito Longos**
- `history_agent_v3_5.py`: 455 linhas de prompt Claude
- `conclusion_agent.py`: ~300 linhas de prompt Claude

**Impacto**: Custo elevado de API, latência maior, dificuldade de debug.

#### 4. **Dependências Cruzadas Frágeis**
- QuestoesAgent depende de HistoryAgent + PhysicalExamAgent + DiscussionAgent
- ConclusionAgent depende de TODOS agentes anteriores
- Se um agente falha, cascata de erros

**Impacto**: Pipeline quebra facilmente, dificulta testes unitários.

#### 5. **Ausência de Agente Avaliador**
- QC atual apenas pontua (70-85/100)
- Não há agente que **corrija automaticamente** erros detectados
- Humano precisa intervir manualmente

**Impacto**: Retrabalho manual, inconsistência entre laudos, crescimento tumoral de código.

---

### 🟢 RECOMENDAÇÕES ESTRATÉGICAS

## 🎯 OPÇÃO 1: REFATORAÇÃO CIRÚRGICA (Abordagem Conservadora)

### Objetivo
Melhorar código existente sem adicionar complexidade nova.

### Ações
1. **ConclusionAgent**: Fragmentar em 3 sub-módulos
   - `conclusion_calculator.py` - cálculo de incapacidade
   - `conclusion_transformer.py` - transformação de sequelas
   - `conclusion_generator.py` - orquestrador principal

2. **HistoryAgent**: Reduzir prompt de 455 → 150 linhas
   - Extrair exemplos para arquivo JSON separado
   - Usar few-shot learning ao invés de mega-prompt

3. **PhysicalExamAgent**: Adicionar validação pós-geração
   - Regex para detectar "III/V" → converter para "3/5"
   - Checar presença de 5 subseções obrigatórias

4. **MethodologyAgent**: Converter classe → constante
   - `METHODOLOGY_TEMPLATE` em `config/templates.py`

5. **QC Agent**: Adicionar validação estrutural automática
   - Checar 3 parágrafos em TechnicalDiscussion
   - Checar 10 quesitos em Questionnaire
   - Checar presença de CID + Anexo III em Conclusion

### Vantagens
✅ Menor risco de quebra
✅ Redução imediata de linhas de código
✅ Melhora manutenibilidade

### Desvantagens
❌ Não resolve problema de validação automática
❌ Ainda requer intervenção humana em erros
❌ Não previne crescimento tumoral futuro

---

## 🎯 OPÇÃO 2: AGENTE ARTEMIS (Abordagem Inovadora)

### Objetivo
Criar **agente avaliador médico-pericial** com raciocínio avançado que **corrige automaticamente** erros detectados pelo QC.

### Arquitetura

```
Pipeline Normal → QC Agent (70-85/100) → ARTEMIS AGENT
                                              ↓
                                    [Score < 75?]
                                              ↓
                                    Análise Pericial Especializada
                                    - Nexo causal fraco?
                                    - Sequelas mal descritas?
                                    - Argumentação jurídica insuficiente?
                                    - Força muscular em formato errado?
                                              ↓
                                    CORREÇÕES AUTOMÁTICAS
                                    - Reescreve parágrafos problemáticos
                                    - Fortalece argumentação técnica
                                    - Ajusta terminologia médica
                                    - Valida enquadramento legal
                                              ↓
                                    Laudo Refinado (80-90/100)
```

### Características do Artemis Agent

1. **Modelo Avançado**: Claude Opus ou Sonnet com extended thinking
2. **Conhecimento Especializado**:
   - Lei 8.213/91 (artigos 18-21, 86)
   - Decreto 3.048/99 Anexo III completo
   - Jurisprudência TNU sobre auxílio-acidente
   - Terminologia médica pericial
3. **Capacidades**:
   - Detectar argumentação fraca
   - Sugerir reformulações técnicas
   - Validar nexo causal
   - Checar coerência entre seções
   - Aplicar correções automaticamente
4. **Integração**: Roda APENAS se QC < 75/100

### Prompt Base Artemis (Esboço)

```python
ARTEMIS_PROMPT = """
Você é Dr. Artemis, médico perito especialista em auxílio-acidente (Lei 8.213/91).

MISSÃO: Avaliar laudo pericial gerado por IA e aplicar correções técnicas.

EXPERTISE:
- 15 anos de experiência em perícias INSS
- Especialização em ortopedia, neurologia, coluna vertebral
- Conhecimento profundo de Lei 8.213/91 e Decreto 3.048/99 Anexo III

TAREFAS:
1. Ler laudo completo gerado pelos agentes
2. Identificar 3 problemas mais críticos:
   - Nexo causal fraco ou ambíguo
   - Sequelas descritas sem objetividade
   - Argumentação jurídica insuficiente
   - Terminologia médica inadequada
   - Incoerência entre seções
3. Para cada problema: propor correção técnica específica
4. Reescrever parágrafos problemáticos mantendo estilo original
5. Validar que correções não contradizem dados documentais

RESTRIÇÕES:
- NUNCA inventar dados não presentes na documentação
- NUNCA alterar datas, nomes, eventos factuais
- NUNCA mudar conclusão "FAZ JUS" ↔ "NÃO FAZ JUS" (apenas refinar argumentação)
- Manter postura pró-periciando

OUTPUT:
{
  "score_original": 72,
  "problemas_identificados": [...],
  "correcoes_aplicadas": [...],
  "score_final": 84,
  "laudo_refinado": "..."
}
"""
```

### Implementação

**Arquivo:** `agents/artemis_evaluator_agent.py` (~400 linhas)

```python
class ArtemisEvaluatorAgent:
    """
    Agente avaliador médico-pericial com raciocínio avançado.
    Corrige automaticamente erros detectados pelo QC.
    """

    def __init__(self, model="claude-opus-4"):
        self.model = model
        self.legal_knowledge = self._load_legal_database()

    def evaluate_and_refine(self, laudo: str, qc_score: int, qc_report: dict) -> dict:
        """
        Avalia laudo e aplica correções técnicas se score < 75.

        Returns:
            {
                "refined_laudo": str,
                "corrections_applied": list,
                "final_score": int,
                "expert_notes": str
            }
        """
        if qc_score >= 75:
            return {"refined_laudo": laudo, "corrections_applied": [], "final_score": qc_score}

        # 1. Análise técnica especializada
        problems = self._identify_critical_problems(laudo, qc_report)

        # 2. Geração de correções via Claude Opus
        corrections = self._generate_corrections(laudo, problems)

        # 3. Aplicação automática de correções
        refined_laudo = self._apply_corrections(laudo, corrections)

        # 4. Validação pós-correção
        final_score = self._validate_refinement(refined_laudo)

        return {
            "refined_laudo": refined_laudo,
            "corrections_applied": corrections,
            "final_score": final_score,
            "expert_notes": self._generate_expert_notes(problems, corrections)
        }
```

### Vantagens
✅ **Correção automática** de erros (reduz intervenção humana)
✅ **Raciocínio avançado** detecta problemas sutis
✅ **Conhecimento especializado** em auxílio-acidente
✅ **Previne crescimento tumoral** (correções centralizadas)
✅ **Aprendizado contínuo** (pode ser treinado com casos reais)

### Desvantagens
❌ **Custo API maior** (Claude Opus ~10x mais caro que Haiku)
❌ **Latência adicional** (+30-60 segundos por laudo)
❌ **Complexidade extra** (novo agente para manter)
❌ **Risco de over-correction** (agente pode alterar demais)

---

## 🎯 OPÇÃO 3: HÍBRIDA (Recomendação Final)

### Estratégia
**Refatoração cirúrgica PRIMEIRO + Artemis Agent como camada final.**

### Fases

#### FASE 1: Refatoração Imediata (1-2 semanas)
1. ✅ Fragmentar ConclusionAgent (1066 → 300 linhas)
2. ✅ Reduzir prompt HistoryAgent (455 → 150 linhas)
3. ✅ Adicionar validações pós-geração (força muscular, estrutura de parágrafos)
4. ✅ Converter MethodologyAgent em constante
5. ✅ Adicionar testes unitários para cada agente

**Resultado Esperado**: Redução de 30% em bugs, -40% em linhas de código.

#### FASE 2: Implementação Artemis (2-3 semanas)
1. ✅ Criar `artemis_evaluator_agent.py` com prompt base
2. ✅ Integrar no pipeline: QC → [score < 75?] → Artemis → Refinement
3. ✅ Criar base de conhecimento legal (JSON):
   - Lei 8.213/91 artigos-chave
   - Decreto 3.048/99 Anexo III completo
   - CIDs mais comuns + enquadramento
4. ✅ Adicionar métricas:
   - Taxa de correção automática bem-sucedida
   - Economia de tempo vs. revisão manual
   - Custo API adicional

**Resultado Esperado**: 80% dos laudos com score < 75 corrigidos automaticamente para 80-85/100.

#### FASE 3: Otimização Contínua (ongoing)
1. ✅ Análise de casos onde Artemis falhou
2. ✅ Refinamento de prompts baseado em feedback humano
3. ✅ Expansão de base de conhecimento (novos CIDs, jurisprudência)
4. ✅ A/B testing: Artemis vs. Revisão Manual (tempo, custo, qualidade)

---

## 📊 MATRIZ DE DECISÃO

| Critério | Refatoração Apenas | Artemis Apenas | **HÍBRIDA** |
|----------|-------------------|----------------|-------------|
| **Redução de bugs** | 30% | 50% | **70%** |
| **Automação** | 0% | 80% | **80%** |
| **Custo API** | -$0 | +$0.10/laudo | **+$0.07/laudo** |
| **Tempo implementação** | 2 semanas | 3 semanas | **4 semanas** |
| **Risco técnico** | Baixo | Médio | **Médio** |
| **Manutenibilidade longo prazo** | Média | Alta | **Muito Alta** |
| **Prevenção crescimento tumoral** | Baixa | Alta | **Muito Alta** |

**VENCEDOR: ABORDAGEM HÍBRIDA** 🏆

---

## 🛠️ ARQUIVOS CRÍTICOS PARA REFATORAÇÃO

### Prioridade ALTA (Refatorar IMEDIATAMENTE)
1. **`agents/conclusion_agent.py`** (1066 linhas)
   - Fragmentar em 3 sub-módulos
   - Extrair lógica de cálculo de incapacidade

2. **`agents/history_agent_v3_5.py`** (637 linhas)
   - Reduzir prompt de 455 → 150 linhas
   - Mover exemplos para JSON externo

3. **`agents/physical_exam_agent.py`** (269 linhas)
   - Adicionar validação "III/V" → "3/5"
   - Checar estrutura de 5 subseções

### Prioridade MÉDIA (Refatorar em seguida)
4. **`agents/technical_discussion_agent_v2.py`** (213 linhas)
   - Validar estrutura 3 parágrafos
   - Checklist de elementos obrigatórios

5. **`agents/questionnaire_agent.py`** (273 linhas)
   - Validar 10 quesitos presentes
   - Checar coerência com conclusão

### Prioridade BAIXA (Otimização futura)
6. **`agents/methodology_agent.py`** (30 linhas)
   - Converter classe → constante

7. **`agents/questionnaire_formulation_agent.py`** (361 linhas)
   - Avaliar se deve ser mantido (uso raro)

---

## 🚀 PLANO DE AÇÃO RECOMENDADO

### SEMANA 1-2: Refatoração Cirúrgica
```bash
# 1. Criar branch de refatoração
git checkout -b refactor/agent-modularization

# 2. Fragmentar ConclusionAgent
mkdir -p agents/conclusion/
touch agents/conclusion/{calculator,transformer,generator}.py

# 3. Reduzir HistoryAgent prompt
mkdir -p config/prompts/
touch config/prompts/history_examples.json

# 4. Adicionar validações
mkdir -p utils/validators/
touch utils/validators/agent_output_validator.py

# 5. Testes unitários
pytest tests/unit/test_conclusion_calculator.py
pytest tests/unit/test_history_prompt_reduction.py
pytest tests/unit/test_physical_exam_validation.py
```

### SEMANA 3-4: Implementação Artemis
```bash
# 1. Criar agente Artemis
touch agents/artemis_evaluator_agent.py

# 2. Base de conhecimento legal
mkdir -p data/legal_knowledge/
touch data/legal_knowledge/{lei_8213.json,decreto_3048_anexo3.json,cids_comuns.json}

# 3. Integração pipeline
# Editar: generate_laudo_v3.py (linha ~450)
# Adicionar: if qc_score < 75: laudo = artemis.evaluate_and_refine(laudo)

# 4. Testes A/B
pytest tests/integration/test_artemis_vs_manual.py
```

### SEMANA 5+: Otimização Contínua
```bash
# 1. Métricas Artemis
python scripts/analyze_artemis_performance.py

# 2. Feedback loop
python scripts/collect_human_feedback.py

# 3. Atualização base conhecimento
python scripts/update_legal_database.py
```

---

## 📈 MÉTRICAS DE SUCESSO

### KPIs Refatoração
- ✅ **Redução linhas de código**: -40% em agentes críticos
- ✅ **Redução bugs**: -30% em 1 mês
- ✅ **Tempo de manutenção**: -50% por novo feature

### KPIs Artemis
- ✅ **Taxa correção automática**: 80% dos casos com score < 75
- ✅ **Score médio pós-Artemis**: 82-87/100
- ✅ **ROI**: economia de tempo > custo API adicional
- ✅ **Taxa de falha**: < 5% (casos onde Artemis piora o laudo)

---

## 🎓 CONCLUSÃO E RECOMENDAÇÃO FINAL

### Diagnóstico
O Sistema Hórus V3.8 está funcional mas apresenta **dívida técnica crítica**:
1. Agentes desproporcionais (1066 vs. 30 linhas)
2. Prompts gigantescos (455 linhas)
3. Validações pós-geração insuficientes
4. Ausência de correção automática de erros
5. Risco de crescimento tumoral sem roadmap fixo

### Recomendação: ABORDAGEM HÍBRIDA

#### ✅ CURTO PRAZO (Semanas 1-2): Refatoração Cirúrgica
**Objetivo**: Estabilizar código existente e reduzir dívida técnica.
**Foco**: ConclusionAgent, HistoryAgent, validações pós-geração.
**Resultado Esperado**: -40% linhas, -30% bugs.

#### ✅ MÉDIO PRAZO (Semanas 3-4): Artemis Agent
**Objetivo**: Automação de correções e prevenção de crescimento tumoral.
**Foco**: Criar agente avaliador especializado com raciocínio avançado.
**Resultado Esperado**: 80% correção automática, score 82-87/100.

#### ✅ LONGO PRAZO (Semanas 5+): Otimização Contínua
**Objetivo**: Aprendizado contínuo e melhoria incremental.
**Foco**: Feedback loop, expansão base conhecimento, A/B testing.
**Resultado Esperado**: Sistema auto-melhorável, custo-efetivo, escalável.

---

## 🔗 PRÓXIMOS PASSOS IMEDIATOS

1. **[DECISÃO NECESSÁRIA]** Aprovação da abordagem híbrida
2. **[AÇÃO]** Criar branch `refactor/agent-modularization`
3. **[AÇÃO]** Priorizar: ConclusionAgent (1066 linhas) → 3 sub-módulos
4. **[AÇÃO]** Escrever testes unitários ANTES de refatorar
5. **[AÇÃO]** Documentar decisões arquiteturais no `DECISION_LOG.md`

---

**Documento gerado em:** 03/11/2025 23:47
**Versão do sistema:** V3.8 (RefinementAgent implementado)
**Autor:** Análise técnica automatizada Claude Sonnet 4.5
**Status:** 🟢 Pronto para execução
