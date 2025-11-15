# 🏥 INTEGRAÇÃO DE CID - SISTEMA HÓRUS

**Data:** 19/10/2025
**Versão:** 1.0
**Status:** ✅ IMPLEMENTADO E TESTADO

---

## 🎯 OBJETIVO

Integrar validação automática de CIDs (Classificação Internacional de Doenças) no processo de extração de dados médicos, garantindo conformidade com o Decreto 3.048/99 (Anexo III).

---

## 📊 O QUE FOI IMPLEMENTADO

### 1. Módulo `utils/cid_validator.py`

**Classe `CIDValidator`** com as seguintes funcionalidades:

#### ✅ Validação de CIDs
```python
validator = get_validator()
validator.is_valid("M51")  # True
validator.is_valid("X99")  # False
```

#### ✅ Informações Completas
```python
info = validator.get_info("M51")
# Retorna:
# {
#     "codigo": "M51",
#     "descricao": "Outros transtornos de discos intervertebrais...",
#     "categoria": "sistema_musculoesqueletico",
#     "frequencia": "muito_alta",
#     "grupo_anexo_iii": "hernia_disco_lombar",
#     "keywords": ["hérnia", "disco", "lombar", ...]
# }
```

#### ✅ Busca por Keyword
```python
results = validator.search_by_keyword("fratura", limit=3)
# Retorna lista de CIDs contendo "fratura" nas keywords
```

#### ✅ Sugestões Inteligentes
```python
suggestions = validator.suggest_similar("M52")  # Erro de digitação
# Retorna: ['M51', 'M50', 'S52']
```

#### ✅ Validação com Sugestões
```python
result = validator.validate_and_suggest("X99")
# Retorna:
# {
#     "valid": False,
#     "cid": "X99",
#     "info": None,
#     "suggestions": [],
#     "message": "⚠️  CID 'X99' não encontrado na tabela oficial..."
# }
```

### 2. Integração no `ClaudeExtractorAgent`

#### ✅ Carregamento Automático
Ao inicializar o agente, o validador é carregado automaticamente:
```python
extractor = ClaudeExtractorAgent()
# Log: "✅ CID Validator carregado: 31 CIDs disponíveis"
```

#### ✅ Prompt Melhorado
O prompt de extração agora inclui:
- Regras específicas para extração de CIDs
- Lista de CIDs mais comuns em perícias (referência)
- Instruções para NÃO inventar CIDs

#### ✅ Validação Pós-Extração
Após extração, todos os CIDs são validados automaticamente:
```python
result = extractor.execute(document_text)
medical_data = result.data

# Validação disponível em metadata
cid_validation = medical_data.metadata["cid_validation"]
# {
#     "cid_principal": {
#         "valid": True,
#         "cid": "M51",
#         "info": {...},
#         "message": "✅ CID válido: M51 - ..."
#     },
#     "cid_secundarios": [...],
#     "all_valid": True
# }
```

---

## 🔍 FLUXO DE VALIDAÇÃO

```
PDF → ClaudeExtractorAgent
       ↓
   1. Extração com Claude API (com CIDs comuns no prompt)
       ↓
   2. Parse JSON da resposta
       ↓
   3. Construção do MedicalData
       ↓
   4. ★ VALIDAÇÃO DE CIDs ★
       ├─ Validar CID principal
       ├─ Validar CIDs secundários
       ├─ Sugerir correções se inválido
       └─ Logar resultados
       ↓
   5. Retornar AgentResult com metadata de validação
```

---

## 📋 LOGS GERADOS

### Exemplo de Sucesso:
```
[INFO] ClaudeExtractor | ✅ CID Validator carregado: 31 CIDs disponíveis
[INFO] ClaudeExtractor | Iniciando extração com Claude API...
[INFO] ClaudeExtractor | ✅ CID principal válido: M51 - Outros transtornos de discos intervertebrais (hérnia de disco lombar)
[INFO] ClaudeExtractor | ✅ Extração concluída - Completude: 90%
```

### Exemplo de Alerta:
```
[WARNING] ClaudeExtractor | ⚠️  CID 'X99' não encontrado na tabela oficial. Sugestões: nenhuma
[WARNING] ClaudeExtractor | ⚠️  CID principal não foi extraído do documento
```

---

## 🎯 BENEFÍCIOS DA INTEGRAÇÃO

### 1. **Qualidade Aumentada**
- ✅ CIDs validados contra tabela oficial
- ✅ Detecta CIDs inventados pela IA
- ✅ Sugere correções para erros de digitação/OCR

### 2. **Conformidade Legal**
- ✅ Apenas CIDs do Decreto 3.048/99 Anexo III
- ✅ Rastreabilidade de validação
- ✅ Auditoria completa via logs

### 3. **Produtividade**
- ✅ Validação automática (zero intervenção manual)
- ✅ Sugestões inteligentes economizam tempo
- ✅ Feedback imediato em tempo de extração

### 4. **Observabilidade**
- ✅ Logs detalhados de cada validação
- ✅ Metadata estruturada para análise
- ✅ Estatísticas de uso de CIDs

---

## 🧪 TESTES REALIZADOS

### Teste 1: Validação Básica ✅
```python
validator = get_validator()
assert validator.is_valid("M51") == True
assert validator.is_valid("X99") == False
```

### Teste 2: Busca por Keyword ✅
```python
results = validator.search_by_keyword("fratura")
assert len(results) > 0
assert all("fratura" in r["keywords"] for r in results)
```

### Teste 3: Sugestões ✅
```python
suggestions = validator.suggest_similar("M52")
assert "M51" in suggestions
```

### Teste 4: Integração com Extrator ✅
```python
extractor = ClaudeExtractorAgent()
assert extractor.cid_validator is not None
assert len(extractor.cid_validator.get_all_codes()) == 31
```

---

## 🚀 USO EM PRODUÇÃO

### Pipeline Atual:
```python
# generate_laudo_v3.py

# 1. Extração (já inclui validação)
extractor = ClaudeExtractorAgent()
result = extractor.execute(pdf_text)

# 2. Acessar validação
medical_data = result.data
cid_validation = medical_data.metadata["cid_validation"]

# 3. Verificar se CID é válido
if not cid_validation["all_valid"]:
    print("⚠️  Atenção: CIDs inválidos detectados")
    if cid_validation["cid_principal"]["suggestions"]:
        print(f"Sugestões: {cid_validation['cid_principal']['suggestions']}")
```

---

## 📈 ESTATÍSTICAS DA TABELA

**Total de CIDs:** 31

**Distribuição por Categoria:**
- Sistema Musculoesquelético: 17 (54,8%)
- Traumatismos: 9 (29,0%)
- Transtornos Mentais: 4 (12,9%)
- Sistema Nervoso: 1 (3,2%)
- Doenças do Ouvido: 1 (3,2%)
- Sistema Respiratório: 1 (3,2%)

**Distribuição por Frequência:**
- Muito Alta: 10 (32,3%)
- Alta: 21 (67,7%)

---

## 🔧 MANUTENÇÃO

### Adicionar Novo CID à Tabela

1. Editar `/data/reference/tabela_cid.json`
2. Adicionar entrada seguindo estrutura:
```json
{
  "codigo": "S42",
  "descricao": "Fratura do ombro e do braço",
  "categoria": "traumatismos",
  "frequencia": "alta",
  "grupo_anexo_iii": "fraturas_membro_superior",
  "keywords": ["fratura", "ombro", "clavícula", "úmero"],
  "decreto_3048_99": true
}
```
3. Atualizar `metadata.total_cids`
4. Reiniciar sistema (validador recarrega automaticamente)

### Solução de Problemas

**Erro: "Tabela de CIDs não encontrada"**
- Verificar se `/data/reference/tabela_cid.json` existe
- Verificar permissões de leitura

**Warning: "Validador de CIDs não disponível"**
- Sistema continua funcionando (sem validação)
- Verificar logs para causa do erro

---

## 🎓 PRÓXIMAS MELHORIAS

### Planejadas (Futuro)
- [ ] Cache de validações (performance)
- [ ] Estatísticas de CIDs mais extraídos
- [ ] Sugestão automática quando CID ausente
- [ ] Integração com API DATASUS para CIDs atualizados
- [ ] Validação de CIDs subcategorias (ex: M51.1, M51.2)

---

## 📚 REFERÊNCIAS

- **Decreto 3.048/99 - Anexo III:** Lista oficial de patologias para auxílio-acidente
- **CID-10 OMS:** Classificação Internacional de Doenças (10ª revisão)
- **Tabela Artemis:** `/data/reference/tabela_cid.json`

---

**Última atualização:** 19/10/2025
**Responsável:** Dr. Rodolfo + Claude Code
**Status:** ✅ Produção
