# ⚡ QUICKSTART - HÓRUS V3.1

**Seu primeiro laudo pericial em 2 minutos!**

**Versão:** 3.1 (Produção)
**Última Atualização:** 25/10/2025 15:50

---

> ⚠️ **AVISO DE MANUTENÇÃO**
>
> Este é o **guia de início rápido** e deve refletir o sistema **atual em produção**.
>
> **Atualizar sempre que:**
> - ✅ Comandos principais mudarem
> - ✅ Estrutura de pastas mudar
> - ✅ Processo de instalação mudar
> - ✅ Nova versão alterar o fluxo básico
>
> **Responsabilidade:** Quem modificar o pipeline principal

---

## 🚀 INÍCIO RÁPIDO (2 MINUTOS)

### Passo 1: Preparar o Ambiente (30 segundos)

```bash
# Entrar no projeto
cd /Users/trkia/Desktop/super_agentes_claude/horus_super_agentes

# Verificar Python (necessário: 3.12+)
python3 --version

# Instalar dependências (primeira vez apenas)
pip3 install -r requirements.txt
```

---

### Passo 2: Configurar API Key (30 segundos)

```bash
# Criar arquivo .env (se não existir)
touch .env

# Adicionar sua chave API
echo "ANTHROPIC_API_KEY=sua-chave-aqui" >> .env

# Configurar limites (opcional)
echo "CLAUDE_MAX_TOKENS_EXTRACTION=8192" >> .env
echo "CLAUDE_MAX_TOKENS_GENERATION=8192" >> .env
```

**Onde obter a API Key:** https://console.anthropic.com/settings/keys

---

### Passo 3: Colocar PDF na Pasta de Entrada (10 segundos)

```bash
# Copiar seu PDF para a pasta input
cp /caminho/do/seu/arquivo.pdf data/input/

# Verificar se foi copiado
ls -lh data/input/
```

**Nota:** O sistema processa automaticamente o PDF mais recente em `data/input/`.

---

### Passo 4: Gerar o Laudo (1 minuto)

```bash
# Rodar o pipeline completo
python3 generate_laudo_v3.py
```

**Output esperado:**

```
🦅 SISTEMA HÓRUS V3 - GERAÇÃO DE LAUDO PERICIAL
======================================================================

📖 ETAPA 1: Lendo PDF...
   ✅ Encontrado: RESUMO_CASO_NOME_PACIENTE.pdf
   ✅ Extraído: 12,802 caracteres

🧠 ETAPA 2: Extração avançada com Claude API...
   ✅ Nome: JOSÉ AUGUSTO DOS SANTOS
   ✅ Profissão: agricultor
   ✅ CID Principal: M51 (válido ✓)
   ✅ Completude: 90%
   📊 Tokens: 9,122

📝 ETAPA 3: Gerando seções do laudo...
   🤖 [1/8] Sumário Executivo... ✅ 186 palavras
   ✍️  [2/8] Introdução... ✅ 86 palavras
   ✍️  [3/8] Metodologia... ✅ 92 palavras
   ✍️  [4/8] Histórico... ✅ 3 eventos cronológicos
   🤖 [5/8] Exame Físico... ✅ 210 palavras
   🤖 [6/8] Discussão Técnica... ✅ 312 palavras
   🤖 [7/8] Quesitos (10)... ✅ 529 palavras
   ✍️  [8/8] Conclusão... ✅ Concluído

🔍 ETAPA 4: Controle de qualidade...
   📊 Status: BOM
   📈 Score: 85/100

💾 ETAPA 5: Salvando laudo...
   ✅ Laudo salvo: data/output/LAUDO_JOSÉ_AUGUSTO_20251025_155000.txt
   ✅ QC salvo: data/output/QC_REPORT_JOSÉ_AUGUSTO_20251025_155000.txt

======================================================================
✅ PROCESSAMENTO CONCLUÍDO COM SUCESSO!
======================================================================

📊 RESUMO:
   • Paciente: JOSÉ AUGUSTO DOS SANTOS
   • Completude: 90%
   • Palavras: 1,614
   • Tokens: 18,573
   • Custo: $0.17
   • Qualidade: 85/100 (BOM)
   • Tempo: 1m 52s

📄 ARQUIVOS GERADOS:
   • data/output/LAUDO_JOSÉ_AUGUSTO_20251025_155000.txt
   • data/output/QC_REPORT_JOSÉ_AUGUSTO_20251025_155000.txt
```

---

### Passo 5: Verificar Resultado (10 segundos)

```bash
# Ver laudos gerados
ls -lh data/output/

# Abrir laudo no editor
open data/output/LAUDO_*.txt

# Ou visualizar no terminal
cat data/output/LAUDO_*.txt | head -50
```

---

## 📄 ESTRUTURA DO LAUDO GERADO

O laudo completo contém:

```
PARECER TÉCNICO MÉDICO PERICIAL

SUMÁRIO EXECUTIVO
├─ Identificação do Periciando
├─ Síntese do Caso
├─ Índice de Seções
└─ Conclusão Antecipada Favorável

1. INTRODUÇÃO (~86 palavras)
2. METODOLOGIA UTILIZADA (~92 palavras)
3. HISTÓRICO DO CASO (~400 palavras)
4. EXAME FÍSICO ATUAL (~210 palavras)
5. DISCUSSÃO TÉCNICA (~312 palavras)
6. RESPOSTAS AOS QUESITOS MÉDICO-PERICIAIS (~529 palavras)
   • 10 quesitos judiciais padrão respondidos
   • Tom pró-periciando (favorável ao paciente)
7. CONCLUSÃO (~100 palavras)

TOTAL: ~1.600 palavras | 7 seções + sumário
```

---

## 🎯 FUNCIONALIDADES EXTRAS

### Gerar Quesitação Estratégica (Opcional)

Após gerar o laudo, você pode criar documento de quesitação para o advogado:

```bash
# Gerar quesitos estratégicos
python3 generate_questionnaire_document.py
```

**Output:**
```
📋 GERADOR DE DOCUMENTO DE QUESITAÇÃO ESTRATÉGICA
======================================================================

🎯 Laudo encontrado: LAUDO_JOSÉ_AUGUSTO_20251025_155000.txt
   Paciente: JOSÉ AUGUSTO DOS SANTOS

🧠 Gerando quesitação estratégica (5-8 quesitos)...
   ✅ 6 quesitos gerados (caso médio)
   • Palavras: 311
   • Custo: $0.03

💾 Salvando documento...
   ✅ data/output/QUESITACAO_JOSÉ_AUGUSTO_20251025_155030.txt

======================================================================
✅ QUESITAÇÃO GERADA COM SUCESSO!
======================================================================
```

**Arquivo gerado:**
- `QUESITACAO_[NOME]_[DATA].txt` - 5-8 quesitos para advogado usar contra perito adversário

---

## 🗂️ ESTRUTURA DE PASTAS

```
data/
├── input/           ← COLOQUE SEUS PDFs AQUI
│   └── caso_001.pdf
│
├── output/          ← LAUDOS GERADOS FICAM AQUI
│   ├── LAUDO_[NOME]_[DATA].txt
│   ├── QC_REPORT_[NOME]_[DATA].txt
│   └── QUESITACAO_[NOME]_[DATA].txt
│
├── processed/       ← Cache (normalmente vazio)
│
└── reference/       ← Validadores (não mexer)
    └── tabela_cid.json
```

---

## 💰 CUSTOS

### Por Laudo Completo

| Componente | Custo Médio |
|------------|-------------|
| Extração de Dados | $0.08 |
| Sumário Executivo | $0.01 |
| Exame Físico | $0.02 |
| Discussão Técnica | $0.02 |
| Quesitos (10) | $0.04 |
| **TOTAL LAUDO** | **$0.17** |
| Quesitação (opcional) | +$0.03 |
| **TOTAL COMPLETO** | **$0.20** |

**Orçamento disponível:** $1.00/caso
**Margem:** 80%

---

## 🐛 PROBLEMAS COMUNS

### 1. Erro: "No module named 'anthropic'"

**Causa:** Dependências não instaladas

**Solução:**
```bash
pip3 install -r requirements.txt
```

---

### 2. Erro: "ANTHROPIC_API_KEY not found"

**Causa:** Arquivo `.env` não configurado

**Solução:**
```bash
# Criar .env
echo "ANTHROPIC_API_KEY=sua-chave-aqui" > .env

# Verificar
cat .env
```

---

### 3. Erro: "No PDF files found in data/input/"

**Causa:** Pasta `data/input/` vazia

**Solução:**
```bash
# Copiar PDF
cp /caminho/do/arquivo.pdf data/input/

# Verificar
ls data/input/
```

---

### 4. Score de Qualidade Baixo (< 70)

**Causa:** PDF com poucos dados ou ilegível

**Solução:**
1. Verificar se PDF tem texto (não é só imagem)
2. Ver relatório QC: `cat data/output/QC_REPORT_*.txt`
3. Melhorar qualidade do PDF de entrada

---

### 5. Laudo com Apenas 3 Eventos Cronológicos

**Causa:** ⚠️ Issue conhecido - HistoryAgent precisa melhorar

**Solução Temporária:** Revisar manualmente o histórico e adicionar eventos

**Solução Permanente:** Aguardar melhoria do HistoryAgent (planejada)

---

### 6. Conclusão Sem Data de Consolidação

**Causa:** ⚠️ Issue conhecido - ConclusionAgent precisa melhorar

**Solução Temporária:** Adicionar manualmente:
- Data da consolidação da lesão
- Lista explícita das sequelas principais

**Solução Permanente:** Aguardar melhoria do ConclusionAgent (planejada)

---

## 📊 ENTENDENDO O RELATÓRIO DE QUALIDADE (QC)

O arquivo `QC_REPORT_*.txt` contém:

```
=== RELATÓRIO DE CONTROLE DE QUALIDADE ===

SCORE GERAL: 85/100 (BOM)

COMPLETUDE DE DADOS:
✅ Nome do paciente: PRESENTE
✅ Idade: PRESENTE
✅ Profissão: PRESENTE
✅ CID Principal: M51 (VÁLIDO)
⚠️  Data de consolidação: AUSENTE
⚠️  Eventos cronológicos: 3 (BAIXO - esperado 5+)

QUALIDADE DAS SEÇÕES:
✅ Introdução: COMPLETA
✅ Histórico: ACEITÁVEL (poderia ter mais detalhes)
✅ Exame Físico: COMPLETO
✅ Discussão Técnica: EXCELENTE
✅ Quesitos: COMPLETOS
⚠️  Conclusão: PARCIAL (falta lista de sequelas)

RECOMENDAÇÕES:
1. Adicionar data de consolidação na conclusão
2. Listar sequelas principais explicitamente
3. Expandir histórico cronológico
```

---

## 🎓 PRÓXIMOS PASSOS

### Usar o Sistema Regularmente

```bash
# Workflow padrão (repetir para cada caso)
1. Colocar PDF em data/input/
2. Rodar: python3 generate_laudo_v3.py
3. Revisar: data/output/LAUDO_*.txt
4. Ajustar manualmente se necessário
5. (Opcional) python3 generate_questionnaire_document.py
```

---

### Melhorar o Sistema

**Issues conhecidos para corrigir (prioridade alta):**

1. **HistoryAgent:**
   - Extrair 5-10 eventos (atual: 3)
   - Incluir datas de tratamentos automaticamente

2. **ConclusionAgent:**
   - Incluir data de consolidação
   - Listar sequelas principais

**Ver detalhes em:** [STATUS.md](STATUS.md) seção "Issues Conhecidos"

---

### Aprender Mais

| Documento | Para Que Serve |
|-----------|----------------|
| [README.md](README.md) | Visão geral completa do sistema |
| [STATUS.md](STATUS.md) | Estado atual, métricas, issues |
| [docs/](docs/) | Documentação técnica detalhada |

---

## 🔄 FLUXO DE DADOS SIMPLIFICADO

```
1. PDF (data/input/)
   ↓
2. Extração (ClaudeExtractorAgent)
   ↓
3. Validação CID (31 códigos Decreto 3.048/99)
   ↓
4. Geração de 8 Seções (7 agentes + QC)
   ↓
5. Laudo TXT (data/output/)
   ↓
6. [Opcional] Quesitação (data/output/)
```

---

## 💡 DICAS PRO

### 1. Processar Múltiplos PDFs

```bash
# Processar todos PDFs em sequência
for pdf in data/input/*.pdf; do
    python3 generate_laudo_v3.py
    sleep 5  # Evitar rate limit da API
done
```

---

### 2. Ver Apenas Resumo

```bash
# Ver só o sumário executivo do laudo
cat data/output/LAUDO_*.txt | head -30
```

---

### 3. Comparar Custos

```bash
# Ver custos de todas execuções
grep "Custo:" data/output/LAUDO_*.txt
```

---

### 4. Verificar Qualidade Média

```bash
# Ver scores de qualidade
grep "Score:" data/output/QC_REPORT_*.txt
```

---

## 📞 SUPORTE

**Dúvidas?**
1. Consulte [STATUS.md](STATUS.md) para ver issues conhecidos
2. Leia [README.md](README.md) para entender arquitetura
3. Verifique logs do sistema para erros específicos

**Reportar Bug:**
1. Documentar em `.claude/memory.md`
2. Adicionar em [STATUS.md](STATUS.md) seção "Issues Conhecidos"

---

## ✅ CHECKLIST DE SUCESSO

Você dominou o Hórus quando conseguir:

- [x] Instalar dependências sem erro
- [x] Configurar API key corretamente
- [x] Gerar primeiro laudo completo
- [x] Entender estrutura do laudo (7 seções + sumário)
- [x] Interpretar relatório QC
- [x] Gerar quesitação estratégica (opcional)
- [x] Identificar issues conhecidos (HistoryAgent + ConclusionAgent)

**Se marcou todos:** 🎉 Você está pronto para uso em produção!

---

## 🚀 COMANDOS MAIS USADOS

```bash
# Gerar laudo
python3 generate_laudo_v3.py

# Gerar quesitação
python3 generate_questionnaire_document.py

# Ver laudos gerados
ls -lh data/output/

# Ver relatório QC
cat data/output/QC_REPORT_*.txt

# Rodar testes
pytest tests/ -v

# Limpar outputs antigos
rm data/output/LAUDO_* data/output/QC_*
```

---

**Última Atualização:** 25/10/2025 15:50
**Versão:** 3.1 (Produção)
**Tempo de Leitura:** 5 minutos
**Tempo de Execução:** 2 minutos
