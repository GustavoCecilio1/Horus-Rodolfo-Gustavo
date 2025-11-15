# 🦅 HÓRUS - Laudos Periciais Automáticos

**Versão:** 3.8-dev (OCR Híbrido V4.0) | **Status:** 🟡 Evolução Contínua | **Última:** 15/11/2025 11:50 BRT

Sistema multi-agente que reduz produção de laudos de **8 horas para 2 minutos** (+ revisão médica).

---

## 🎯 Sobre o Projeto

### Problema
- ⏰ **Produção manual:** 8 horas por laudo médico pericial
- 💰 **Custo elevado:** R$ 240,00 por documento
- 🔁 **Repetitividade:** Tarefas manuais propensas a erro
- 📈 **Escalabilidade:** Limitada pelo número de médicos disponíveis

### Solução
Sistema inteligente que **automatiza completamente** a geração de laudos periciais, mantendo qualidade técnica e conformidade legal.

**Resultado:** Custo reduzido para **R$ 0,43** por laudo (99,8% de economia) com qualidade profissional.

---

## 🚀 Quick Start (30 segundos)

```bash
# 1. Coloque PDF em data/input/
# 2. Execute
python3 generate_laudo_v3.py

# 3. Resultado em data/output/
# ✅ Laudo TXT + DOCX + Quesitação + Relatório QC
```

---

## 🏗️ Arquitetura

```
Hórus v3.6 - Pipeline de 9 Agentes
├── 📥 EXTRAÇÃO: PDF → Dados estruturados + CID
├── 🧠 HISTÓRICO: Narrativa cronológica pericial
├── 🩺 EXAME: Achados clínicos objetivos
├── 📝 TÉCNICO: Discussão pró-periciando
├── ❓ QUESITOS: 10 respostas + 5-8 formulações
├── 📋 CONCLUSÃO: Enquadramento legal + sequelas
├── 🔍 QC: Validação 0-100 automática
└── 📄 OUTPUT: TXT + DOCX profissional
```

---

## 📊 Métricas Atuais

| Métrica | Valor | Status |
|---------|-------|--------|
| **Custo/Laudo** | $0.13-0.17 | ✅ 83% abaixo meta |
| **Tempo/Laudo** | ~1.2 min | ✅ 76% abaixo meta |
| **Qualidade QC** | 70-75/100 | ⚠️ Bom (meta: 90+ pós-OCR híbrido) |
| **OCR Confidence** | 93.74% | ✅ Google Vision atual |
| **Taxa Sucesso** | 85% | ✅ |
| **Testes TDD** | 132 | ✅ 100% passando |

**📈 Progresso DOCX:** 95% (Fases 1-3 ✅ + automações em produção)

**🚀 OCR Híbrido V4.0:** APIs validadas (Document AI + OpenAI + Vision) → implementação em andamento

---

## 📋 Como Usar

### Pré-requisitos

#### Sistema Base
```bash
python3 --version  # 3.12+
pip install -r requirements.txt

# Para OCR de PDFs (obrigatório)
brew install poppler            # Necessário pelo pdf2image
```

#### OCR Híbrido V4.0 (Configuração Atual)
```bash
# Dependências Python instaladas:
# - google-cloud-documentai==3.7.0
# - openai==2.8.0
# - google-cloud-vision (legacy)
# - Pillow, pdf2image

# Configurar credenciais Google Cloud
export GOOGLE_APPLICATION_CREDENTIALS="/Users/trkia/.horus_secrets/horus-skills.json"

# APIs disponíveis (após implementação do router):
# 1. Google Document AI (prioritário) - manuscrito + tabelas
# 2. OpenAI GPT-4o Vision (fallback) - interpretação contextual
# 3. Google Vision (fallback final) - OCR básico
```

**Configurações OCR:**
- `HORUS_USE_HYBRID_OCR=1` – Ativa o router híbrido (Document AI → OpenAI Vision → Google Vision)
- `GOOGLE_VISION_OCR_FORCE=1` – Mantém OCR legado como fallback quando router desativado
- `HORUS_OCR_CACHE_DIR` – Diretório cache (padrão: `data/cache/google_vision`)
- Thresholds ajustáveis via:
  - `HORUS_DOC_AI_THRESHOLD` (default 0.85)
  - `HORUS_OPENAI_VISION_THRESHOLD` (default 0.75)
  - `HORUS_GOOGLE_VISION_THRESHOLD` (default 0.65)
  - `HORUS_OCR_MIN_CONFIDENCE` (default 0.60)

**Status APIs (router híbrido):**
- ✅ **Google Document AI** (prioritário) – Processor `826104eb86a55a13`
- ✅ **OpenAI GPT-4o Vision** – fallback interpretativo (modelo `gpt-4o-mini` por padrão)
- ✅ **Google Vision** – fallback final, reutilizando cache local

### Geração de Laudo
```bash
# Laudo completo (gera DOCX e quesitação por padrão)
python3 generate_laudo_v3.py

# Desativar quesitação automática
python3 generate_laudo_v3.py --no-quesitos

# Apenas quesitação estratégica (último laudo gerado)
python3 generate_questionnaire_document.py
```

#### Dicas avançadas
- `CLAUDE_MAX_TOKENS_EXTRACTION`: controla o limite máximo de tokens de entrada (padrão 16384).
- O extractor aceita arquivos múltiplos (PDF, DOCX, TXT, JPG/PNG) — cada documento é convertido em texto pelo `DocumentLoader` antes de chamar a API da Anthropic.
- `GOOGLE_VISION_OCR_FORCE=0` desativa o OCR forçado caso deseje usar apenas texto nativo.

### Output
- **LAUDO_*.txt** - Laudo completo (7 seções)
- **LAUDO_*.docx** - Formatação profissional
- **QUESITACAO_*.txt** - 5 quesitos estratégicos para o perito judicial
- **QC_REPORT_*.txt** - Validação de qualidade

### Layouts DOCX (Beta – aguardando aprovação)
- `LaudoDocxFormatter.format_laudo(..., layout_variant='modern')` → aplica azul metálico (Calibri, espaçamento 1.6).
- `layout_variant='minimal'` → versão minimalista (Garamond + cinza grafite).
- `randomize_layout=True` → sorteia entre os perfis disponíveis (use apenas em testes controlados).
- Logs opcionais de limpeza de cabeçalho: `add_header_for_remaining_pages(doc, enable_cleanup_logging=True)`.
- Metodologia (seção 2) preserva bullets ○ com recuo oficial e remove títulos duplicados do agente.
- Histórico (seção 3) identifica automaticamente o parágrafo de validação documental, renderizando-o em itálico sem duplicar o heading enviado pelo agente.
- **Padrão do pipeline permanece `classic`** até liberação do Dr. Rodolfo.

---

## 🧪 Testes

```bash
# Todos os testes
python3 -m pytest tests/ -v

# Suites principais
python3 -m pytest tests/unit/ocr -v                # Stack OCR híbrido
python3 -m pytest tests/unit/test_document_loader.py -v

# Com cobertura
python3 -m pytest tests/ --cov=agents
```

**Cobertura:** 65% (Meta: 70%) | **147 testes TDD** ✅ (novas suites do router OCR incluídas)

---

## 📚 Documentação

| Documento | Conteúdo | Status |
|-----------|----------|--------|
| [STATUS.md](STATUS.md) | Estado atual + métricas | ✅ Atualizado |
| [.claude/memory.md](.claude/memory.md) | Workflow IA + decisões | ✅ Refatorado |
| [docs/](docs/) | Documentação técnica | 📝 Em andamento |

### Principais Features
- ✅ **Extração Inteligente:** PDF → dados estruturados
- ✅ **Ingestão Multiformato:** PDF, DOCX, TXT e imagens (OCR Google Vision automático)
- ✅ **Validação CID:** Contra Decreto 3.048/99
- ✅ **Tom Pró-Periciando:** Sempre favorável ao paciente
- ✅ **Quesitação Completa:** 10 respostas + formulação estratégica
- ✅ **Quesitação Automática:** Documento com 5 quesitos estratégicos após cada laudo
- ✅ **DOCX Profissional:** Alinhado com modelo Ártemis (cabeçalho interno sem duplicações)
- ✅ **Qualidade Garantida:** QC automático + testes TDD

---

## 👥 Time & Contato

**Product Owner:** Dr. Rodolfo Cecílio Filho
**Tech Lead:** Dr. Rodolfo + Claude Sonnet 4.5
**Empresa:** Artemis Perícias Médicas Especializadas

---

## 📊 Estado Atual

**📋 Ver [STATUS.md](STATUS.md) para dashboard completo**

- ✅ **V3.6:** 7/7 correções do perito implementadas
- ✅ **DOCX:** Fase 1-3 completo + automações (95%)
- ✅ **OCR Híbrido:** Router ativo (Document AI → OpenAI Vision → Google Vision)
- 🎯 **Foco Atual:** V3.8 (Refinement pós-QC) e V3.9 (Extractor otimizado)

---

## 🔒 Compliance & Segurança

- ✅ **LGPD:** Dados hasheados, processamento local
- ✅ **Lei 8.213/91:** Conformidade previdenciária
- ✅ **Decreto 3.048/99:** Validação de CIDs
- ✅ **Perícia Médica:** Tom técnico-profissional

---

## 📝 Licença

**© 2025 Artemis Perícias Médicas - Todos os direitos reservados**

---

## 🚀 Próximos Passos

1. ✅ **Automação de quesitos** integrada ao pipeline (01/11/2025)
2. 🔄 **V3.8** – RefinementAgent pós-QC (aumentar score +20 pts)
3. 🔄 **V3.9** – ClaudeExtractor otimizado (completude +25%)
4. ⏳ **Validação visual** final dos modelos DOCX
5. 🎯 **Escala**: liberar fluxo para 600 laudos/dia após QA final

**Última Atualização:** 01/11/2025 21:20 BRT
**Mantenedor:** Dr. Rodolfo Cecílio Filho