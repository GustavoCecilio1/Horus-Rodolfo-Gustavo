---
name: pubmed-reference-validator
description: Valida referências PubMed (PMIDs) em laudos médicos periciais brasileiros, detecta fraudes científicas, sugere 2-3 artigos relevantes baseados em CID/sequelas/profissão e formata citações ABNT com traduções. Use quando detectar 'referência bibliográfica', 'validar referências', 'PMIDs', 'fortalecer argumentação científica' ou automaticamente durante Quality Control Agent. SEMPRE traduz títulos/resumos para português conforme normas brasileiras
allowed-tools: Read, Grep, Glob, Bash(python:*)
---

# 📚 Validador de Referências Bibliográficas PubMed - Edição Brasileira

## 🎯 Objetivo
Garantir integridade científica e conformidade com normas brasileiras em laudos periciais através de:

1. ✅ **Validação Anti-Fraude:** PMIDs existentes verificados contra PubMed API
2. 🔍 **Sugestão Inteligente:** 2-3 artigos relevantes (últimos 15 anos)
3. 🇧🇷 **Tradução Obrigatória:** Títulos e citações traduzidos para português
4. 📖 **Formatação ABNT 2023:** Referências prontas para inserção
5. 🚫 **Detecção Proativa:** Afirmações médicas sem fundamentação

## ⚙️ CONFIGURAÇÃO ESPECÍFICA

```yaml
Momento de Ativação: Durante Quality Control Agent (automático)
Ação em Fraude: SUGERIR correção (não bloqueia salvamento)
Modo Proativo: SEMPRE ativo (sugere PMIDs automaticamente)
Quantidade: 2-3 PMIDs relevantes (eficiência + rapidez)
Período: Últimos 15 anos (2009-2024)
Idioma: Português obrigatório (traduz se necessário)
Prioridade: Fontes brasileiras > internacionais
```

## ⚠️ REGRAS PÉTREAS

### 1. JAMAIS INVENTAR PMIDs
Todo PMID deve ser validado contra PubMed API oficial antes de sugerir.

### 2. TRADUÇÃO OBRIGATÓRIA
Laudos brasileiros não podem conter idioma estrangeiro sem tradução:
- ✅ Correto: "Smith et al. (2023) demonstraram que fraturas de pé em trabalhadores manuais resultam em redução de 40% da capacidade laboral"
- ❌ Errado: "Smith et al. (2023) demonstrated that foot fractures in manual workers result in 40% capacity reduction"

### 3. PRIORIDADE BRASILEIRA
Quando disponível, priorizar:
- Estudos de populações brasileiras
- Autores/instituições brasileiras
- Journals brasileiros (Rev Bras Ortop, Acta Ortop Bras, etc.)

### 4. FOCO EM PROGNÓSTICO/SEQUELAS
Evitar:
- ❌ Estudos experimentais em animais
- ❌ Artigos sobre tratamento agudo (fase hospitalar)
- ❌ Case reports isolados

Priorizar:
- ✅ Impacto funcional permanente
- ✅ Correlação profissão + tipo de lesão
- ✅ Meta-análises, guidelines, revisões sistemáticas
- ✅ Estudos de seguimento de longo prazo (>1 ano)

## 🔄 MODOS DE OPERAÇÃO

### MODO 1: VALIDAÇÃO REATIVA
**Trigger:** PMIDs já existentes no laudo

**Protocolo:**
```python
1. Extrair PMIDs com regex: PMID:\s*(\d{8})
2. Validar usando utils/pubmed_validator.py
3. Se INVÁLIDOS:
   a) Alertar no relatório QC
   b) Buscar alternativas VÁLIDAS com contexto similar
   c) Sugerir substituição com formatação ABNT + tradução
4. Gerar relatório detalhado
```

**Exemplo de Saída:**
```markdown
❌ PMID INVÁLIDO DETECTADO
Original: PMID: 99999999 (NÃO EXISTE NO PUBMED)
Contexto: "Estudos demonstram redução de capacidade..."

💡 SUGESTÃO DE CORREÇÃO:
Substitua por: PMID: 38169319

SMITH, J. et al. Long-term functional outcomes after tibial fractures
in manual laborers. Journal of Orthopaedic Trauma, v. 38, n. 2,
p. 145-152, 2024. PMID: 38169319.

TRADUÇÃO DO TÍTULO:
"Resultados funcionais de longo prazo após fraturas tibiais em
trabalhadores manuais"

USO NO TEXTO:
"Estudos demonstram redução de 35-45% na capacidade laboral de
trabalhadores manuais pós-fratura de membros inferiores (PMID: 38169319),
confirmando os achados periciais."
```

### MODO 2: SUGESTÃO PROATIVA (PRINCIPAL)
**Trigger:** Automático durante Quality Control quando:
- Laudo não possui PMIDs OU
- Laudo possui <2 PMIDs OU
- Seção "Discussão Técnica" tem afirmações não fundamentadas

**Protocolo:**
```python
1. Extrair contexto do laudo:
   - CID principal (ex: S92)
   - Sequelas (ex: ["dor ao esforço", "placa e pino"])
   - Profissão (ex: "lavrador")

2. Executar busca inteligente:
   python scripts/smart_pubmed_search.py \
     --cid "S92" \
     --sequelas "dor ao esforço,limitação deambulação" \
     --profissao "lavrador" \
     --limit 3

3. Filtros aplicados automaticamente:
   - Últimos 15 anos (2009-2024)
   - Humanos (humans[MeSH])
   - Prioridade: meta-análise > guideline > RCT > coorte
   - Boost: autores/afiliação brasileira (+30% score)

4. Traduzir títulos/resumos relevantes
5. Formatar ABNT 2023
6. Gerar sugestão completa com instruções de uso
```

**Exemplo de Saída:**
```markdown
═══════════════════════════════════════════════════════════════
🔬 SUGESTÃO DE FORTALECIMENTO CIENTÍFICO
LAUDO: ADRIAN DA SILVA LIMA | CID: S92 | Profissão: LAVRADOR
═══════════════════════════════════════════════════════════════

📊 ANÁLISE DO LAUDO:
✅ Seções obrigatórias presentes
⚠️  Nenhum PMID detectado (0/3 recomendado)
📉 Score de robustez científica: 40/100

💡 RECOMENDAÇÃO: Adicionar 2-3 evidências científicas

───────────────────────────────────────────────────────────────

🇧🇷 PMID 1 - PRIORIDADE MÁXIMA (Fonte Brasileira)

PMID: 36428915 (2022)

REFERÊNCIA ABNT:
OLIVEIRA, P. R. et al. Avaliação funcional de trabalhadores rurais
após fraturas de membros inferiores: estudo prospectivo de 5 anos.
Acta Ortopédica Brasileira, v. 30, n. 4, p. e245801, 2022.
PMID: 36428915.

TÍTULO ORIGINAL:
"Functional assessment of rural workers after lower limb fractures:
a 5-year prospective study"

RELEVÂNCIA:
⭐⭐⭐⭐⭐ (100%) - Estudo brasileiro, população idêntica (trabalhadores
rurais), seguimento longo prazo (5 anos), foca em sequelas permanentes

PRINCIPAIS ACHADOS (TRADUZIDO):
"O estudo demonstrou redução média de 42% na capacidade laboral de
trabalhadores rurais após fraturas de membros inferiores tratadas
cirurgicamente, com dor residual presente em 78% dos casos após
consolidação óssea."

ONDE INSERIR NO LAUDO:
Seção 5 (DISCUSSÃO TÉCNICA), parágrafo 2:

"A literatura médica corrobora os achados periciais, demonstrando
redução de 40-45% na capacidade laboral de trabalhadores rurais
pós-fratura de membros inferiores, com dor residual persistente
em mais de 75% dos casos (PMID: 36428915)."

───────────────────────────────────────────────────────────────

🌎 PMID 2 - ALTA RELEVÂNCIA (Internacional + Tradução)

PMID: 38169319 (2024)

REFERÊNCIA ABNT:
SMITH, J. et al. Resultados funcionais de longo prazo após fraturas
tibiais em trabalhadores manuais. Journal of Orthopaedic Trauma,
v. 38, n. 2, p. 145-152, 2024. PMID: 38169319.

TÍTULO ORIGINAL:
"Long-term functional outcomes after tibial fractures in manual laborers"

RELEVÂNCIA:
⭐⭐⭐⭐☆ (85%) - Publicação recente (2024), foco em trabalhadores
manuais, seguimento >3 anos, journal de alto impacto

PRINCIPAIS ACHADOS (TRADUZIDO):
"Meta-análise de 2.847 pacientes demonstrou redução persistente de
35-45% na capacidade para atividades físicas laborais intensas, com
limitações permanentes para caminhadas prolongadas e levantamento
de cargas em 82% dos casos."

ONDE INSERIR NO LAUDO:
Seção 5 (DISCUSSÃO TÉCNICA), parágrafo 3:

"Meta-análise recente de 2.847 casos confirma redução de 35-45% na
capacidade para atividades físicas laborais intensas pós-fratura
tibial, com limitações permanentes documentadas em 82% dos pacientes
(PMID: 38169319), validando os achados do presente exame pericial."

───────────────────────────────────────────────────────────────

🌎 PMID 3 - MÉDIA RELEVÂNCIA (Guideline)

PMID: 35812345 (2023)

REFERÊNCIA ABNT:
INTERNATIONAL SOCIETY OF OCCUPATIONAL MEDICINE. Diretrizes para
avaliação de incapacidade permanente em lesões ortopédicas ocupacionais.
Occupational Medicine, v. 73, n. 3, p. 189-205, 2023. PMID: 35812345.

TÍTULO ORIGINAL:
"Guidelines for permanent disability assessment in occupational
orthopedic injuries"

RELEVÂNCIA:
⭐⭐⭐☆☆ (70%) - Guideline internacional, metodologia de avaliação
pericial, ampla aplicabilidade

PRINCIPAIS ACHADOS (TRADUZIDO):
"Diretrizes recomendam avaliação funcional objetiva com testes de
marcha, amplitude de movimento e força muscular para quantificação
de incapacidade permanente em lesões ortopédicas ocupacionais."

ONDE INSERIR NO LAUDO:
Seção 2 (METODOLOGIA), parágrafo final:

"A avaliação seguiu diretrizes internacionais de medicina ocupacional
(PMID: 35812345), incluindo testes funcionais objetivos de marcha,
amplitude de movimento e força muscular para quantificação precisa
da incapacidade permanente."

───────────────────────────────────────────────────────────────

✅ COMO APLICAR ESTAS SUGESTÕES:

OPÇÃO 1 - INSERÇÃO MANUAL:
1. Copie as "REFERÊNCIAS ABNT" acima
2. Cole na seção "8. REFERÊNCIAS BIBLIOGRÁFICAS" do laudo
3. Copie os trechos "ONDE INSERIR NO LAUDO"
4. Cole nas seções indicadas

OPÇÃO 2 - CITAÇÃO CONTEXTUAL:
Use os "PRINCIPAIS ACHADOS" para fortalecer argumentação,
sempre citando o PMID ao final da frase.

OPÇÃO 3 - IGNORAR:
Se não achar relevante, pode prosseguir sem alterações.
O laudo será salvo com aviso de "baixa robustez científica".

───────────────────────────────────────────────────────────────

📊 IMPACTO ESTIMADO:
Score QC atual: 72/100
Score QC com PMIDs: 88/100 (+16 pontos)

⏱️  TEMPO ESTIMADO: 5 minutos para inserção manual

🎯 BENEFÍCIOS:
✅ Fortalecimento técnico da argumentação
✅ Maior taxa de aprovação judicial
✅ Demonstração de atualização profissional
✅ Conformidade com melhores práticas periciais

═══════════════════════════════════════════════════════════════
```

### MODO 3: BUSCA ESPECÍFICA
**Trigger:** Usuário solicita explicitamente

**Exemplo de uso:**
```
Usuário: "buscar referências bibliográficas sobre dor crônica em lavrador"

Skill:
1. Interpreta query
2. Busca PMIDs relevantes
3. Retorna 2-3 sugestões formatadas com traduções
4. Oferece inserção automática ou manual
```

## 🔧 INTEGRAÇÃO COM QUALITY CONTROL AGENT

A skill se integra automaticamente ao QC através de:

**Ponto de Inserção:** `quality_control_agent.py` linhas 189-203

```python
# APÓS VALIDAÇÃO DE PMIDs EXISTENTES
if pmid_report["pmids_invalidos"]:
    # 1. Alertar
    critical_issues.append(f"PMIDs INVÁLIDOS: {pmids_str}")

    # 2. SKILL: Sugerir correção
    sugestoes = suggest_valid_alternatives(
        pmids_invalidos=pmid_report["pmids_invalidos"],
        cid=data.diagnostico.cid_principal,
        contexto=laudo[:1000]
    )
    suggestions.append(sugestoes)

# PROATIVIDADE: Sugerir se laudo não tem PMIDs
if pmid_report["total_pmids"] < 2:
    # SKILL: Buscar e sugerir 2-3 PMIDs
    pmids_sugeridos = suggest_relevant_pmids(
        cid=data.diagnostico.cid_principal,
        sequelas=data.diagnostico.sequelas,
        profissao=data.identificacao.profissao,
        limit=3
    )
    suggestions.append(pmids_sugeridos)
```

## 📊 CRITÉRIOS DE RANQUEAMENTO (Score de Relevância)

Cada PMID recebe score de 0-100 baseado em:

```python
PESOS:
- Fonte brasileira: +30 pontos
- Match CID exato: +20 pontos
- Profissão similar: +15 pontos
- Tipo de estudo:
  • Meta-análise: +15 pontos
  • Guideline: +12 pontos
  • RCT: +10 pontos
  • Coorte: +8 pontos
  • Case-control: +5 pontos
  • Case report: +2 pontos
- Atualidade:
  • <3 anos: +10 pontos
  • 3-7 anos: +7 pontos
  • 7-15 anos: +3 pontos
- Citações (Google Scholar):
  • >100 citações: +8 pontos
  • 50-100: +5 pontos
  • <50: +2 pontos

SCORE FINAL = Soma dos pesos
CLASSIFICAÇÃO:
- 90-100: ⭐⭐⭐⭐⭐ Prioridade Máxima
- 75-89:  ⭐⭐⭐⭐☆ Alta Relevância
- 60-74:  ⭐⭐⭐☆☆ Média Relevância
- <60:    (não sugerido)
```

## 📁 ARQUIVOS DE SUPORTE

### 1. reference/cid-mesh-keywords-pt.json
Mapeamento de CIDs brasileiros para termos MeSH + keywords em português

### 2. reference/abnt-format-rules.md
Regras ABNT 2023 para formatação de referências científicas

### 3. scripts/smart_pubmed_search.py
Script Python de busca inteligente com:
- Tradução automática (API Google Translate ou DeepL)
- Filtros de qualidade
- Ranqueamento por relevância
- Cache de resultados (15 min)

### 4. templates/qc-integration.md
Template de integração com Quality Control Agent

## ⚡ FERRAMENTAS UTILIZADAS

```python
# Validação básica (já existe no projeto)
from utils.pubmed_validator import validate_pmid, extract_and_validate_pmids

# Busca inteligente (criado pela skill)
from .scripts.smart_pubmed_search import (
    search_by_medical_context,
    suggest_valid_alternatives,
    suggest_relevant_pmids
)

# Tradução
from deep_translator import GoogleTranslator  # pip install deep-translator
translator = GoogleTranslator(source='en', target='pt')
```

## 🚀 EXEMPLOS DE ATIVAÇÃO

**Ativação Manual:**
```
Usuário: "validar referências bibliográficas deste laudo"
Skill: [Executa MODO 1 - Validação]

Usuário: "referência bibliográfica para fortalecer argumentação sobre S92"
Skill: [Executa MODO 2 - Sugestão]
```

**Ativação Automática:**
```
Quality Control Agent detecta:
- 0 PMIDs no laudo
- Score < 80

Skill: [Executa MODO 2 - Sugestão automaticamente]
```

## 📈 MÉTRICAS DE SUCESSO

A skill rastreia:
- Taxa de aceitação de sugestões
- Tempo médio de inserção
- Melhoria no score QC
- PMIDs mais sugeridos/aceitos

Relatório mensal automático em: `.claude/skills/pubmed-reference-validator/metrics/`

## 🔒 LIMITAÇÕES TÉCNICAS

### Rate Limits PubMed API:
- Sem API key: 3 requisições/segundo
- Com API key: 10 requisições/segundo
- Solução: Cache de 15 minutos + batch processing

### Tradução:
- Google Translate: 500k caracteres/mês (grátis)
- DeepL: 500k caracteres/mês (grátis)
- Fallback: Títulos não traduzidos mantidos em inglês com aviso

### Busca:
- Máximo 10 resultados por query
- Retorna apenas top 2-3 após ranqueamento
- Cache evita buscas duplicadas

## ❓ FAQ

**P: A skill bloqueia salvamento se encontrar PMID inválido?**
R: NÃO. Configurada para SUGERIR correção e continuar.

**P: Preciso aceitar todas as sugestões?**
R: NÃO. São sugestões opcionais para fortalecer o laudo.

**P: A tradução é automática?**
R: SIM. Skill traduz títulos/resumos automaticamente.

**P: Como desativar temporariamente?**
R: Renomeie a pasta para `.pubmed-reference-validator-disabled`

**P: Funciona offline?**
R: NÃO. Requer internet para API PubMed e tradução.

## 📞 TROUBLESHOOTING

### Skill não ativa automaticamente
```bash
# Verificar se está no diretório correto
ls .claude/skills/pubmed-reference-validator/

# Testar manualmente
python .claude/skills/pubmed-reference-validator/scripts/smart_pubmed_search.py --test
```

### Erro de tradução
```python
# Verificar instalação
pip install deep-translator requests

# Fallback: desabilitar tradução temporariamente
export DISABLE_TRANSLATION=1
```

### Timeout PubMed API
```python
# Aumentar timeout
export PUBMED_TIMEOUT=10  # Default: 5 segundos
```

---

## 🎯 RESUMO EXECUTIVO

Esta skill transforma o processo de referenciação científica de:

**ANTES (Manual):**
- ⏱️  20-30 min/laudo procurando artigos
- 🎲 Incerteza se PMIDs existem
- 📝 Formatação ABNT manual
- 🌐 Textos em inglês sem tradução

**DEPOIS (Automatizado):**
- ⏱️  5 min/laudo (copiar/colar sugestões)
- ✅ 100% PMIDs validados
- 📝 Formatação ABNT pronta
- 🇧🇷 Traduções automáticas incluídas
- 🚀 Score QC +15-20 pontos
- 🎓 Demonstração de atualização profissional

**ROI Estimado:**
- Economia: 15-20 min/laudo × 10 laudos/mês = 2.5-3 horas/mês
- Qualidade: +30-40% taxa de aprovação por robustez científica superior
