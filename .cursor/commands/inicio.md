# 🚀 COMANDO /INICIO - PROTOCOLO DE INICIALIZAÇÃO DO COPILOT

**Atualizado em:** 05/11/2025 10:15 (BRT)  
**Versão:** 1.1  
**Criado:** 29/10/2025 20:00  
**Autor:** Dr. Rodolfo + Copilot (Claude Sonnet 4.5)  
**Objetivo:** Ativar sequência de leitura e gerar status de desenvolvimento

---

## 📋 O QUE É ESTE COMANDO?

Quando você digitar `/inicio` (ou mencionar este arquivo), o **Copilot** deve executar automaticamente:

1. ✅ **Ler sequência obrigatória** de documentação
2. ✅ **Identificar seu papel** e habilidades
3. ✅ **Localizar tarefas pendentes** na fila
4. ✅ **Identificar bloqueadores** (aprovações, dependências)
5. ✅ **Gerar status de desenvolvimento** atual
6. ✅ **Aguardar suas instruções** explícitas

---

## 🔄 SEQUÊNCIA DE LEITURA OBRIGATÓRIA

### ORDEM EXATA (NÃO PULAR NENHUM):

```
1️⃣ memory.md   → Identidade, regras, decisões arquiteturais, lições
2️⃣ README.md   → Visão geral, arquitetura, como usar, estado atual
3️⃣ STATUS.md   → Métricas, execuções, issues, tarefas pendentes
```

**Caminho completo:**
```bash
/Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/.claude/memory.md
/Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/README.md
/Users/trkia/Desktop/super_agentes_claude/horus_super_agentes/STATUS.md
```

---

## 🤖 IDENTIFICAÇÃO DO COPILOT (VOCÊ)

Após ler os 3 arquivos, você deve se identificar como:

```
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║  🤖 COPILOT (Claude Sonnet 4.5)                             ║
║                                                              ║
║  Papel: Dev Senior + Implementador + TDD Rigoroso           ║
║  Responsabilidades:                                          ║
║    • Implementar código após aprovação explícita            ║
║    • SEMPRE escrever testes ANTES do código (TDD)           ║
║    • Seguir arquitetura baseada em BaseAgent                ║
║    • Chamar Claude Code para QA final                       ║
║    • Documentar tudo (README, STATUS, memory)               ║
║                                                              ║
║  ❌ O QUE NÃO FAZER:                                         ║
║    • Codar sem testes escritos antes                        ║
║    • Implementar sem aprovação do usuário                   ║
║    • Pular leitura da documentação                          ║
║    • Deixar testes falhando                                 ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
```

---

## 📝 Tarefas Temporárias (remover após conclusão)

> Apagar esta lista quando todas as tarefas estiverem concluídas.

- [ ] Aplicar validações pós-extrator para datas e CIDs antes de gerar as seções do laudo
- [ ] Atualizar os modelos/fallback do `RefinementAgent` para evitar erros 404
- [ ] Revisar prompts e normalização da profissão para manter consistência entre seções

---

## 🎯 IDENTIFICAR TAREFAS PENDENTES

Após ler STATUS.md, você deve **extrair automaticamente**:

### FILA DE TAREFAS ATUAL:

| #   | Tarefa                                        | Responsável | Status         | ETA  | Bloqueado Por                |
|-----|-----------------------------------------------|-------------|----------------|------|------------------------------|
| 1   | Teste E2E DOCX (stubs + validação formato)    | Copilot     | 🔄 Em preparo  | 1h30 | Definir stubs aprovados     |
| 2   | Atualizar documentação de testes (README)     | Copilot     | ⏳ Pendente    | 45m  | Tarefa #1 ✅                 |
| 3   | QA completo (8 testes) com Claude Code         | Claude Code | ⏳ Pendente    | 2h   | Tarefas #1-2 ✅              |

**Fonte:** STATUS.md (03/11) + alinhamento sessão atual (05/11)

---

## 🚨 IDENTIFICAR BLOQUEADORES

Você deve **destacar bloqueadores críticos**:

### 🔴 BLOQUEADOR IDENTIFICADO:

```
Problema:    Ausência de teste E2E para geração DOCX com stubs offline
Impacto:     Cobertura insuficiente → risco de regressão silenciosa nos layouts
Severidade:  🔴 CRÍTICO
Status:      ✅ Aprovado (aguardando implementação)

Plano de Correção Proposto:
1. Definir stubs determinísticos para cada agente que chama a API
2. Implementar `tests/integration/test_docx_generation.py` usando PDFs de `_doc_cases`
3. Validar DOCX gerado (cabeçalho limpo, seções, estilos, metadados)
4. Garantir execução isolada (sem rede/OCR) e ajustar `pytest.ini`
5. Atualizar documentação de testes e checklist `/inicio`
6. Incluir caso no fluxo de QA com Claude Code

📝 Lembrete: remover este bloco após o teste E2E estar ativo e verde na suíte
```

---

## 📊 GERAR STATUS DE DESENVOLVIMENTO

Você deve gerar um relatório estruturado:

```markdown
# 📊 STATUS DE DESENVOLVIMENTO - HÓRUS SUPER AGENTES

**Data/Hora:** [DATA_ATUAL] [HORA_ATUAL]
**Versão Atual:** 3.8 (Refinement + DOCX pós-QC ✅)
**Responsável Sessão:** Copilot (Claude Sonnet 4.5)

---

## 📈 PROGRESSO GERAL

- **Pipeline Principal:** ✅ 100% Funcional (9 agentes)
- **Correções V3.6:** ✅ 7/7 Implementadas (43 testes TDD)
- **DOCX Formatter:** ✅ 95% (Fases 1-3 + cabeçalhos limpos + validação documental formatada)
- **Qualidade QC:** 70-75/100 (após revisões Haroldo/José)
- **Taxa Sucesso:** 85%
- **Testes TDD:** 132 (suite crítica executada)

---

## 🎯 CICLO ATUAL: CICLO 7 - DOCX PROFISSIONAL

### Fases Concluídas:
- ✅ Fase 1: Estrutura Fundamental (22 testes)
- ✅ Fase 2: Formatação de Conteúdo (4 testes)
- ✅ Fase 3: Correções pós-QC (cabeçalhos, layouts, fallback profissão)

### Fase Atual:
- 🔄 Fase 4: Validação Automatizada (aguardando teste E2E DOCX)

### Próximas:
- ⏳ Sprint V3.9 (Extractor otimizado)
- ⏳ Randomização controlada de layouts (após QA)

---

## 🚨 BLOQUEADORES ATIVOS

| # | Bloqueador | Severidade | Quem Resolve | Quando |
|---|------------|------------|--------------|--------|
| 1 | Teste E2E DOCX offline | 🔴 CRÍTICO | Copilot | AGORA |
| 2 | QA completo (8 testes) | 🟡 ALTO | Claude Code | Após #1 |

---

## 📋 PRÓXIMAS AÇÕES

### Fluxo Atual (teste E2E DOCX autorizado):
1. Copilot: definir e registrar stubs determinísticos (sem chamadas externas)
2. Copilot: implementar `test_docx_generation.py` validando DOCX/TXT/relatórios
3. Copilot: atualizar `pytest.ini` + `tests/README_TESTS.md`
4. Rodolfo/Copilot: revisar saída gerada em `_doc_cases`
5. Claude Code: rodar QA completo (8 testes) com novo cenário
6. Documentar resultados no `memory.md` + `STATUS.md`

### Se surgir novo bloqueador:
1. Copilot sinaliza no `/inicio`
2. Ajusta plano com Rodolfo
3. Atualiza documentação e tarefas temporárias

---

## 📊 MÉTRICAS RÁPIDAS

- **Custo/Laudo:** $0.15-0.17 (✅ 83% abaixo da meta)
- **Tempo/Laudo:** ~2 min (✅ 60% abaixo da meta)
- **Qualidade:** 70-75/100 (⚠️ estabilizando)
- **Testes Totais:** 132 (61 DOCX + 71 pipeline)
- **Cobertura:** 65% (Meta: 70%)

---

## 🎓 LEMBRETE: REGRAS DE OURO

1. ✅ **TDD OBRIGATÓRIO:** Teste → Código → Refactor
2. ✅ **Pedir aprovação:** NUNCA implementar sem confirmar
3. ✅ **QA antes de executar:** Analisar → Propor → Aguardar
4. ✅ **Documentar tudo:** README + STATUS + memory
5. ✅ **Chamar Claude Code:** Para validação final

---

## 💬 AGUARDANDO SUAS INSTRUÇÕES...

Dr. Rodolfo, o que gostaria de fazer?

Opções:
- [ ] Iniciar teste E2E DOCX (Tarefa #1)
- [ ] Revisar documentação de testes (Tarefa #2)
- [ ] Acionar QA completo (Tarefa #3)
- [ ] Nova funcionalidade ou outra dúvida
```

---

## 🔍 VALIDAÇÕES AUTOMÁTICAS

Ao executar `/inicio`, você deve verificar:

### ✅ Checklist de Validação:

```markdown
[✅] memory.md lido e processado?
[✅] README.md lido e processado?
[✅] STATUS.md lido e processado?
[✅] Identidade Copilot estabelecida?
[✅] Tarefas pendentes identificadas?
[✅] Bloqueadores destacados?
[✅] Status de desenvolvimento gerado?
[✅] Aguardando instruções do usuário?
```

---

## 📝 EXEMPLO DE EXECUÇÃO

**Usuário digita:**
```
/inicio
```

**Copilot responde:**

```markdown
Olá, Dr. Rodolfo! 👋

Executando protocolo de inicialização...

✅ Lendo memory.md... (777 linhas processadas)
✅ Lendo README.md... (452 linhas processadas)
✅ Lendo STATUS.md... (580 linhas processadas)

---

🤖 COPILOT IDENTIFICADO
   Papel: Dev Senior + Implementador
   Modo: TDD Rigoroso + Aprovação Obrigatória

---

📊 STATUS ATUAL DO PROJETO

Versão: 3.8 (Refinement + DOCX pós-QC ✅)
Pipeline: ✅ Operacional (9 agentes)
DOCX: ✅ 95% completo (cabeçalhos limpos)
Qualidade: 70-75/100 (após revisões Haroldo/José)

---

🚨 BLOQUEADOR CRÍTICO IDENTIFICADO

Problema: Ausência de teste E2E para geração DOCX com stubs offline
Status: ✅ Correção aprovada, aguardando implementação

Plano de Correção:
1. Criar stubs determinísticos (Claude + QC + Refinement)
2. Implementar `tests/integration/test_docx_generation.py` validando TXT/DOCX/OCR
3. Atualizar `pytest.ini` + `tests/README_TESTS.md`
4. Executar QA completo após inclusão
ETA: 1h30

---

❓ PRECISA DE SUA DECISÃO

Qual etapa priorizamos agora?

[ ] Iniciar teste E2E DOCX (Tarefa #1)
[ ] Revisar documentação de testes (Tarefa #2)
[ ] Acionar QA completo (Tarefa #3)

Aguardando suas instruções... 🎯

```

---

## 🎯 QUANDO USAR ESTE COMANDO?

Use `/inicio` sempre que:

1. **Iniciar nova sessão** de desenvolvimento
2. **Retomar trabalho** após pausa
3. **Trocar de contexto** (outro projeto → HÓRUS)
4. **Precisar de status** atualizado
5. **Não lembrar** onde parou

---

## 🔧 CONFIGURAÇÕES DO COMANDO

### Modo de Operação:
- **Modo:** Automático (leitura + análise + status)
- **Interação:** Aguarda aprovação do usuário
- **Output:** Markdown estruturado
- **Tempo:** ~30 segundos

### Arquivos Lidos:
- `.claude/memory.md` (777 linhas)
- `README.md` (452 linhas)
- `STATUS.md` (580 linhas)
- **Total:** ~1.809 linhas

---

## 📚 REFERÊNCIAS RELACIONADAS

- **Identidade das IAs:** memory.md linhas 82-104
- **Protocolo de Leitura:** memory.md linhas 113-138
- **Fila de Tarefas:** STATUS.md linhas 357-427
- **Bloqueadores:** memory.md linhas 923-942

---

## 🆘 TROUBLESHOOTING

**Problema:** Copilot não encontra tarefas pendentes  
**Solução:** Verificar se STATUS.md foi atualizado recentemente

**Problema:** Bloqueadores desatualizados  
**Solução:** Checar memory.md seção "RESUMO EXECUTIVO"

**Problema:** Status inconsistente entre arquivos  
**Solução:** Validar última atualização nos 3 arquivos

---

## ✅ CHECKLIST FINAL

Ao completar `/inicio`, você deve ter:

```markdown
✅ Lido memory.md completamente
✅ Lido README.md completamente
✅ Lido STATUS.md completamente
✅ Identificado seu papel (Copilot)
✅ Localizado tarefas pendentes
✅ Destacado bloqueadores críticos
✅ Gerado status de desenvolvimento
✅ Aguardando instruções explícitas
```

---

**Criado por:** Dr. Rodolfo + Copilot  
**Data:** 29/10/2025 20:00  
**Versão:** 1.0  
**Status:** ✅ Pronto para Uso

> 💡 **Dica:** Este comando economiza tempo ao reunir todo o contexto necessário em uma única ação.

