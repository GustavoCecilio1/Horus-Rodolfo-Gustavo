# 🔧 SETUP GOOGLE DOCUMENT AI - CRIAR PROCESSOR

**Tempo estimado:** 5-10 minutos
**Status atual:** ⚠️ Falta criar PROCESSOR_ID

---

## ✅ JÁ CONFIGURADO

- ✅ Projeto: `horus-skills`
- ✅ Credentials: `/Users/trkia/.horus_secrets/horus-skills-02fa2705e093.json`
- ✅ API habilitada (detectada pelo script de validação)

---

## 🚀 PASSOS PARA CRIAR PROCESSOR

### 1. Acessar Console do Document AI

```
URL: https://console.cloud.google.com/ai/document-ai
Projeto: horus-skills
```

### 2. Criar Processador OCR

1. Clique em **"CREATE PROCESSOR"**

2. Selecione tipo: **"OCR Processor"**
   - Nome: `Horus OCR Processor`
   - Região: `us` (United States)
   - Descrição: `OCR híbrido para documentos médicos processos judiciais`

3. Clique em **"CREATE"**

### 3. Copiar PROCESSOR_ID

Após criar, você verá a página do processador com informações:

```
Processor name: projects/PROJECT_ID/locations/us/processors/PROCESSOR_ID
                                                                ^^^^^^^^^
                                                    Copie este ID
```

**Exemplo:**
```
projects/horus-skills/locations/us/processors/abc123def456789
                                                ^^^^^^^^^^^^^^^^^
                                                PROCESSOR_ID = abc123def456789
```

### 4. Atualizar .env

Abra `.env` e cole o PROCESSOR_ID:

```bash
GOOGLE_DOCUMENT_AI_PROCESSOR_ID=abc123def456789
```

### 5. Validar Configuração

```bash
python3 scripts/validate_ocr_apis.py
```

Deve mostrar:
```
✓ Google Document AI  OK    Processor: Horus OCR Processor
```

---

## 🎯 PROCESSADORES ADICIONAIS (OPCIONAL)

Para casos específicos, você pode criar processadores especializados:

### Formulários Estruturados
```
Tipo: FORM_PARSER_PROCESSOR
Nome: Horus Form Parser
Uso: Formulários INSS, fichas clínicas
```

### Classificação de Documentos
```
Tipo: DOCUMENT_CLASSIFIER_PROCESSOR
Nome: Horus Document Classifier
Uso: Auto-detectar tipo (laudo/exame/receita)
```

Configure via variáveis extras no `.env`:
```bash
GOOGLE_DOCUMENT_AI_FORM_PROCESSOR_ID=xyz789...
GOOGLE_DOCUMENT_AI_CLASSIFIER_ID=def456...
```

---

## 💰 PREÇOS GOOGLE DOCUMENT AI

```
OCR Processor:
- Primeiras 1.000 páginas/mês: GRÁTIS
- Após 1.000 páginas: $1.50/1.000 páginas = $0.0015/página

Form Parser:
- Primeiras 1.000 páginas/mês: GRÁTIS
- Após 1.000 páginas: $10/1.000 páginas = $0.01/página

Estimativa Hórus:
- 100 laudos/mês × 20 páginas = 2.000 páginas
- Custo: (2.000 - 1.000) × $0.0015 = $1.50/mês
- Custo/laudo: $0.015 (vs $0.03 atual Google Vision)
```

---

## 🔍 VERIFICAR SE API ESTÁ HABILITADA

Se der erro "API not enabled":

```bash
# 1. Acesse:
https://console.cloud.google.com/apis/library/documentai.googleapis.com

# 2. Selecione projeto: horus-skills

# 3. Clique em "ENABLE" (se não estiver habilitada)
```

---

## 🆘 TROUBLESHOOTING

### Erro: "Permission denied"
```bash
# Verificar se service account tem roles:
- roles/documentai.admin  (criar processors)
- roles/documentai.apiUser (usar processors)

# Adicionar role via Console:
IAM & Admin > Service Accounts > horus-skills@...iam.gserviceaccount.com
> Add role > Document AI Admin
```

### Erro: "Processor not found"
```bash
# Validar formato do PROCESSOR_ID no .env:
# ❌ ERRADO: projects/horus-skills/locations/us/processors/abc123
# ✅ CORRETO: abc123

# Deve ser APENAS o ID, não o path completo
```

### Erro: "Quota exceeded"
```bash
# Verificar quota em:
https://console.cloud.google.com/apis/api/documentai.googleapis.com/quotas

# Document AI tem limite de:
- 600 requests/min (OCR Processor)
- 5 concurrent requests

# Para Hórus (1-2 laudos/dia), não deve atingir limites
```

---

## ✅ CHECKLIST FINAL

- [ ] Acessei console Document AI
- [ ] Criei OCR Processor (tipo: OCR_PROCESSOR)
- [ ] Copiei PROCESSOR_ID
- [ ] Colei no `.env` (linha 27)
- [ ] Rodei `python3 scripts/validate_ocr_apis.py`
- [ ] Validação retornou: ✅ PRONTO PARA TESTES

---

**Tempo total:** ~10 minutos
**Próximo passo:** Testar OCR híbrido com PDFs reais
