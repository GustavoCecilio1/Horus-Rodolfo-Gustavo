# 🎯 FORMULAÇÃO DE QUESITOS ESTRATÉGICOS - SISTEMA HÓRUS V3.2

**Data:** 19/10/2025
**Versão:** 1.0
**Status:** ✅ IMPLEMENTADO E TESTADO

---

## 🎯 OBJETIVO

Gerar automaticamente **5 quesitos técnicos estratégicos** para o advogado do periciando usar contra o perito adversário em processos judiciais de auxílio-acidente.

### Diferença Crucial:

| Agente | Função | Para Quem | Objetivo |
|--------|--------|-----------|----------|
| **QuestionnaireAgent** | RESPONDE quesitos | Laudo pericial | Responder perguntas do juiz |
| **QuestionnaireFormulationAgent** | FORMULA quesitos | Advogado do periciando | Atacar perito adversário |

---

## 📊 O QUE FOI IMPLEMENTADO

### 1. Novo Módulo `agents/questionnaire_formulation_agent.py`

**Classe `QuestionnaireFormulationAgent(BaseAgent)`**

#### ✅ Estratégias Implementadas:

**1. Perguntas Fechadas que Induzam Respostas Favoráveis**
```
"A atividade X requer capacidade Y? Em caso negativo, especifique tecnicamente..."
```
- Se perito responder "NÃO", terá que justificar (armadilha)
- Se responder "SIM", admite ponto favorável ao periciando

**2. Solicitação Expressa de Justificativa**
```
"Em caso negativo, justifique tecnicamente..."
"Se sim, cite estudos que sustentem tal prognóstico..."
```
- Força perito a se expor ou admitir o ponto
- Dificulta respostas evasivas

**3. Progressão Lógica (Geral → Específico)**
```
Q1: Estabelecer premissa geral (demandas da profissão)
Q2: Confirmar agravamento sistêmico das sequelas
Q3: Evidenciar prejuízo objetivo da eficiência laboral
Q4: Estabelecer caráter definitivo (irreversibilidade)
Q5: Forçar reconhecimento do enquadramento legal
```

**4. Fundamentação em Literatura Médica**
- Conceitos consolidados: biomecânica, ergonomia, ortopedia
- NÃO inventa artigos ou autores específicos
- Usa princípios médicos reconhecidos

**5. Eliminação de Redundâncias**
- Evita repetir os 10 quesitos já respondidos no laudo
- Cada quesito adiciona algo NOVO e ESTRATÉGICO

#### ✅ Exemplo de Quesito Gerado:

```
1. "Considerando os princípios da biomecânica ocupacional, a atividade de
agricultor requer integridade funcional da coluna lombar e membros inferiores
para manutenção prolongada da postura ortostática, deambulação em terrenos
irregulares e movimentação de cargas? Em caso negativo, especifique
tecnicamente como um trabalhador rural pode executar suas funções sem estas
capacidades preservadas."

(Objetivo: Estabelecer premissa técnica sobre exigências físicas da
agricultura, criando base para demonstrar incompatibilidade com as sequelas
apresentadas)
```

**Análise da Estratégia:**
- ✅ Pergunta fechada (SIM/NÃO)
- ✅ Base científica (biomecânica ocupacional)
- ✅ Induz resposta favorável (perito dificilmente negará)
- ✅ Armadilha: se negar, terá que explicar como agricultor trabalha sem essas capacidades
- ✅ Progressão: estabelece premissa para quesitos seguintes

### 2. Script `generate_questionnaire_document.py`

**Funcionalidades:**
- Encontra laudo mais recente em `data/output/`
- Extrai dados básicos do periciando
- Gera documento de quesitação separado
- Salva arquivo: `QUESITACAO_[NOME]_[DATA].txt`

**Uso:**
```bash
python3 generate_questionnaire_document.py
```

---

## 🔍 FLUXO DE EXECUÇÃO

```
Laudo Gerado (V3.1)
       ↓
   ┌────────────────────────────────────────┐
   │ generate_questionnaire_document.py     │
   │                                        │
   │ 1. Encontra laudo mais recente         │
   │ 2. Extrai dados do periciando          │
   │ 3. Obtém lista de quesitos já          │
   │    respondidos (evitar redundância)    │
   └────────────────────────────────────────┘
       ↓
   ┌────────────────────────────────────────┐
   │ QuestionnaireFormulationAgent          │
   │                                        │
   │ Input:                                 │
   │ - medical_data                         │
   │ - laudo_completo (11K caracteres)      │
   │ - quesitos_respondidos (lista de 10)   │
   │                                        │
   │ Prompt Estratégico:                    │
   │ - Contexto completo do caso            │
   │ - Instruções para formulação           │
   │ - Exemplos de quesitos estratégicos    │
   │ - Critérios de qualidade               │
   │                                        │
   │ Output: 5 quesitos formulados          │
   └────────────────────────────────────────┘
       ↓
   Documento TXT (copy/paste friendly)
   - QUESITAÇÃO - [NOME DO PERICIANDO]
   - 5 quesitos numerados
   - Cada quesito com explicação "(Objetivo: ...)"
   - Formatação simples (sem estilos)
```

---

## 📋 LOGS GERADOS

### Exemplo de Execução Completa:

```
🎯 Laudo encontrado: LAUDO_JOSÉ_AUGUSTO_DOS_SANTOS_20251019_144444.txt
   Paciente: JOSÉ AUGUSTO DOS SANTOS

======================================================================
📋 GERADOR DE DOCUMENTO DE QUESITAÇÃO ESTRATÉGICA
======================================================================

📖 Lendo laudo: LAUDO_JOSÉ_AUGUSTO_DOS_SANTOS_20251019_144444.txt
   ✅ Laudo lido: 11,827 caracteres

🧠 Extraindo dados do periciando...
   • Nome: JOSÉ AUGUSTO DOS SANTOS
   • Profissão: agricultor
   • Data acidente: 10/02/2004

🎯 Gerando quesitação estratégica (5 quesitos)...

   ✅ Quesitação gerada!
   • Palavras: 311
   • Caracteres: 2345
   • 📊 Tokens: 2958 input + 657 output

💾 Salvando documento de quesitação...
   ✅ Documento salvo: data/output/QUESITACAO_JOSÉ_AUGUSTO_DOS_SANTOS_20251019_150415.txt

======================================================================
✅ QUESITAÇÃO GERADA COM SUCESSO!
======================================================================

📊 RESUMO:
   • Paciente: JOSÉ AUGUSTO DOS SANTOS
   • Palavras: 311
   • Tokens: 3615
   • 💰 Custo estimado: $0.0325

📄 ARQUIVO GERADO:
   data/output/QUESITACAO_JOSÉ_AUGUSTO_DOS_SANTOS_20251019_150415.txt
```

---

## 🎯 ESTRATÉGIAS DE FORMULAÇÃO

### 1. Pergunta Reversa (Forçar Admissão)

**Técnica:** Perguntar o OPOSTO do que queremos provar, forçando justificativa.

**Exemplo:**
```
"Existe evidência científica que sustente possibilidade de REVERSÃO das
alterações biomecânicas já consolidadas? Em caso positivo, cite estudos..."
```

**Por que funciona:**
- Perito dificilmente encontrará estudos (não existem)
- Se responder "NÃO", admite irreversibilidade (favorável)
- Se responder "SIM", terá que citar estudos inexistentes (se expõe)

### 2. Progressão em Cascata

**Técnica:** Cada quesito constrói sobre o anterior, criando narrativa lógica.

**Exemplo de Progressão:**
```
Q1: Profissão X exige capacidades A, B, C?
  ↓ (Se SIM)
Q2: Sequelas afetam capacidades A, B, C?
  ↓ (Se SIM)
Q3: Logo, há prejuízo objetivo?
  ↓ (Se SIM)
Q4: Prejuízo é permanente?
  ↓ (Se SIM)
Q5: Enquadra-se no Anexo III?
```

**Por que funciona:**
- Perito fica "preso" na lógica (cada "SIM" força o próximo)
- Difícil negar sem se contradizer
- Construção narrativa favorável ao periciando

### 3. Armadilha da Especificação

**Técnica:** Pedir detalhes técnicos em caso de resposta negativa.

**Exemplo:**
```
"A marcha claudicante provoca compensação postural? Em caso negativo,
fundamente cientificamente como NÃO haveria esta correlação biomecânica."
```

**Por que funciona:**
- Princípio biomecânico é consolidado (marcha claudicante SEMPRE causa compensação)
- Perito que negar terá que inventar justificativa impossível
- Expõe incompetência ou má-fé do perito

### 4. Fundamentação Genérica (Sem Inventar Fontes)

**Técnica:** Usar conceitos médicos consolidados sem citar artigos específicos.

**Exemplo:**
```
"Conforme estabelecido na literatura ortopédica..."
"Segundo os princípios da biomecânica ocupacional..."
"Do ponto de vista da ergonomia..."
```

**Por que funciona:**
- Fundamentação científica legítima
- NÃO inventa autores ou artigos (evita fraude)
- Conceitos consolidados = difícil contestar

### 5. Enquadramento Legal Direto

**Técnica:** Quesito final força reconhecimento do direito ao benefício.

**Exemplo:**
```
"A necessidade comprovada de adaptação da técnica de trabalho, maior dispêndio
de tempo e energia para mesmas tarefas, e presença de dor crônica aos esforços
enquadram-se nos critérios do Anexo III do Decreto 3.048/99 para redução da
capacidade laboral em grau mínimo de 25%? Se negativo, especifique quais
critérios do referido anexo não foram atendidos."
```

**Por que funciona:**
- Cita legislação específica (Decreto 3.048/99)
- Lista fatos documentados no laudo
- Força perito a admitir enquadramento ou especificar o que falta (difícil)

---

## 🧪 TESTE REALIZADO

**Comando:**
```bash
python3 generate_questionnaire_document.py
```

**Resultado:**
- ✅ Laudo encontrado automaticamente
- ✅ Dados extraídos corretamente
- ✅ 5 quesitos formulados (311 palavras)
- ✅ Documento salvo: `QUESITACAO_JOSÉ_AUGUSTO_DOS_SANTOS_20251019_150415.txt`
- ✅ Custo: $0.0325
- ✅ Tempo: ~12 segundos

### Quesitos Gerados (Análise de Qualidade):

**Q1:** ✅ Estabelece premissa geral (demandas da agricultura)
**Q2:** ✅ Forçar reconhecimento de agravamento sistêmico
**Q3:** ✅ Evidenciar prejuízo objetivo da eficiência laboral
**Q4:** ✅ Estabelecer caráter definitivo (21 anos sem reversão)
**Q5:** ✅ Forçar reconhecimento do enquadramento legal (Anexo III)

**Progressão Lógica:** ✅ Perfeita (geral → específico → legal)
**Tom Estratégico:** ✅ Todos os quesitos têm "armadilhas"
**Fundamentação:** ✅ Biomecânica, ergonomia, ortopedia (conceitos consolidados)
**Redundância:** ✅ Zero overlap com os 10 quesitos já respondidos no laudo

---

## 💰 ANÁLISE DE CUSTO

### Custo Total do Sistema (Laudo + Quesitação):

| Componente | Custo | % Total |
|------------|-------|---------|
| **Laudo V3.1** (7 seções + sumário + 10 quesitos) | $0.17 | 84% |
| **Quesitação** (5 quesitos formulados) | $0.03 | 16% |
| **TOTAL** | **$0.20** | **100%** |

**Orçamento disponível:** $1.00/caso
**Margem restante:** $0.80 (80%)

**Conclusão:** Implementação de formulação de quesitos adiciona apenas **3 centavos** por caso, mantendo **80% de margem**.

---

## 🚀 USO EM PRODUÇÃO

### Fluxo Completo de Trabalho:

**1. Gerar Laudo Pericial:**
```bash
python3 generate_laudo_v3.py
```
**Saída:**
- `LAUDO_[NOME]_[DATA].txt` (completo com 7 seções + sumário + 10 quesitos respondidos)

**2. Gerar Documento de Quesitação:**
```bash
python3 generate_questionnaire_document.py
```
**Saída:**
- `QUESITACAO_[NOME]_[DATA].txt` (5 quesitos estratégicos para advogado)

**3. Entregar ao Advogado:**
- Advogado abre `QUESITACAO_[NOME]_[DATA].txt`
- Copia os 5 quesitos
- Cola na petição judicial
- Quesitos foram formulados para FORÇAR respostas favoráveis ao periciando

---

## 📈 BENEFÍCIOS DA IMPLEMENTAÇÃO

### 1. **Estratégia Ofensiva**
- ✅ Advogado do periciando agora tem arma para atacar perito adversário
- ✅ Quesitos formulados para induzir admissões favoráveis
- ✅ Armadilhas que expõem incompetência/má-fé do perito

### 2. **Produtividade Jurídica**
- ✅ Eliminação de trabalho manual de formulação de quesitos
- ✅ Geração automática em ~12 segundos
- ✅ 311 palavras de quesitos técnicos estratégicos
- ✅ Custo adicional: apenas $0.03/caso

### 3. **Consistência com o Laudo**
- ✅ Quesitos baseados nos dados documentados no laudo
- ✅ Evita contradições entre laudo e quesitação
- ✅ Progressão lógica alinhada com argumentação do laudo

### 4. **Fundamentação Científica**
- ✅ Todos os quesitos têm base em conceitos médicos consolidados
- ✅ Terminologia técnica precisa (biomecânica, ergonomia, ortopedia)
- ✅ Referências a legislação específica (Decreto 3.048/99)

### 5. **Eliminação de Redundâncias**
- ✅ NÃO repete os 10 quesitos já respondidos no laudo
- ✅ Cada quesito adiciona algo NOVO e ESTRATÉGICO
- ✅ Maximiza valor para o advogado

---

## 🎓 EXEMPLOS DE QUESITOS ESTRATÉGICOS

### Exemplo 1: Pergunta com Armadilha
```
"A marcha claudicante documentada, associada à dor crônica em membro inferior
esquerdo, provoca compensação postural e sobrecarga biomecânica na coluna
lombar durante a deambulação, conforme estabelecido na literatura ortopédica?
Em caso negativo, fundamente cientificamente como não haveria esta correlação
biomecânica."
```

**Análise:**
- Conceito médico consolidado: marcha claudicante SEMPRE causa compensação
- Se perito responder "NÃO", terá que inventar justificativa impossível
- Se responder "SIM", admite agravamento sistêmico (favorável)

### Exemplo 2: Progressão Lógica
```
"Do ponto de vista da ergonomia ocupacional, a necessidade de maior tempo e
esforço para execução das mesmas tarefas, em decorrência da marcha claudicante
e lombalgia aos esforços, caracteriza prejuízo objetivo da eficiência laboral
do trabalhador rural? Se negativo, justifique tecnicamente."
```

**Análise:**
- Constrói sobre quesitos anteriores (marcha claudicante + lombalgia)
- Força reconhecimento de prejuízo OBJETIVO (não subjetivo)
- Usa termo técnico "eficiência laboral" (difícil contestar)

### Exemplo 3: Enquadramento Legal
```
"A necessidade comprovada de adaptação da técnica de trabalho, maior dispêndio
de tempo e energia para mesmas tarefas, e presença de dor crônica aos esforços
enquadram-se nos critérios do Anexo III do Decreto 3.048/99 para redução da
capacidade laboral em grau mínimo de 25%? Se negativo, especifique quais
critérios do referido anexo não foram atendidos."
```

**Análise:**
- Cita legislação específica (Decreto 3.048/99 Anexo III)
- Lista fatos documentados no laudo (não especula)
- Força perito a admitir enquadramento ou especificar o que falta (difícil)

---

## 🔧 MANUTENÇÃO

### Modificar Número de Quesitos:
Editar `/agents/questionnaire_formulation_agent.py`:
```python
# No prompt:
SUA MISSÃO: FORMULAR 7 QUESITOS ESTRATÉGICOS  # era 5
```

### Ajustar Tom (Mais/Menos Agressivo):
Modificar prompt em `questionnaire_formulation_agent.py:_build_prompt()`:
```python
**3. FOCO EM EVIDENCIAR PONTOS FAVORÁVEIS**
- Cada quesito deve empurrar o perito a confirmar algo favorável ao periciando
- Se o perito responder "NÃO", ele terá que justificar (armadilha)  # ← ajustar aqui
```

### Solução de Problemas:

**Erro: "Laudo não encontrado"**
- Verificar se há laudo em `data/output/LAUDO_*.txt`
- Executar primeiro: `python3 generate_laudo_v3.py`

**Warning: "Quesitos redundantes"**
- Sistema já evita automaticamente redundância
- Se necessário, modificar lista `get_default_questions_to_avoid()`

**Erro: API Overloaded (529)**
- Aguardar 30-60 segundos e tentar novamente
- Sistema já implementa retry automático

---

## 📚 REFERÊNCIAS

- **Lei 8.213/91 - Art. 86:** Base legal do auxílio-acidente
- **Decreto 3.048/99 - Anexo III:** Lista de patologias elegíveis
- **Biomecânica Ocupacional:** Princípios de análise ergonômica do trabalho
- **Estratégia Processual:** Formulação de quesitos para perícias judiciais

---

**Última atualização:** 19/10/2025 - 15:05h
**Responsável:** Dr. Rodolfo + Claude Code
**Status:** ✅ PRODUÇÃO V3.2 ATIVA
