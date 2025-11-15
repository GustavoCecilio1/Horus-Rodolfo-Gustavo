# 🔍 PLANO DE IMPLEMENTAÇÃO - SISTEMA OCR HÍBRIDO V4.0

**Data:** 14/11/2025
**Versão:** 1.0
**Responsável:** Claude Code + Copilot
**ETA Total:** 1-2 semanas
**Status:** 📋 Planejamento Aprovado

---

## 🎯 OBJETIVO

Implementar sistema OCR híbrido de 3 níveis com fallback inteligente para maximizar precisão de extração em documentos médicos complexos (impressos, manuscritos, tabelas, imagens).

**Meta de precisão:** >95% em todos os tipos de documento
**Meta de custo:** <$0.08/laudo
**Meta de latência:** <5s por documento

---

## 🏗️ ARQUITETURA PROPOSTA

```python
┌─────────────────────────────────────────────────────────┐
│  ENTRADA: PDF Processos Judiciais                       │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
    ┌────────────────────────────┐
    │   Document Classification   │ (opcional - v2)
    │   • Tipo: laudo/exame/receita │
    │   • Qualidade: limpo/ruído  │
    └────────────┬───────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────────────┐
│  NÍVEL 1: Google Document AI (Primário)                │
│  • 80% dos casos                                        │
│  • Impresso + tabelas + manuscrito razoável            │
│  • Confidence threshold: >0.85                          │
└────────────┬───────────────────────────────────────────┘
             │ confidence < 0.85?
             ▼
┌────────────────────────────────────────────────────────┐
│  NÍVEL 2: Azure Document Intelligence (Fallback)       │
│  • 10-15% dos casos                                     │
│  • Formulários estruturados complexos                   │
│  • Confidence threshold: >0.75                          │
└────────────┬───────────────────────────────────────────┘
             │ confidence < 0.75?
             ▼
┌────────────────────────────────────────────────────────┐
│  NÍVEL 3: Claude Vision (Casos Extremos)               │
│  • 5-10% dos casos                                      │
│  • Manuscrito impossível                                │
│  • Interpretação contexto médico                        │
│  • FLAG: revisão humana recomendada                     │
└────────────┬───────────────────────────────────────────┘
             │ confidence < 0.60?
             ▼
        [BLOQUEIO]
     Revisão manual
     obrigatória
```

---

## 📋 FASES DE IMPLEMENTAÇÃO

### **FASE 1: Infraestrutura Base (3-4 dias)**

#### 1.1 Configuração de Credenciais
```bash
# Variáveis ambiente necessárias
GOOGLE_DOCUMENT_AI_PROJECT_ID=""
GOOGLE_DOCUMENT_AI_LOCATION="us"
GOOGLE_DOCUMENT_AI_PROCESSOR_ID=""
GOOGLE_APPLICATION_CREDENTIALS="/path/to/doc-ai-creds.json"

AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT=""
AZURE_DOCUMENT_INTELLIGENCE_KEY=""

ANTHROPIC_API_KEY="sk-ant-..."  # já existe
```

**Tasks:**
- [ ] Criar projeto Google Cloud + habilitar Document AI API
- [ ] Criar processador Document AI (tipo: OCR_PROCESSOR)
- [ ] Criar recurso Azure Document Intelligence
- [ ] Atualizar `.env.example` com novas variáveis
- [ ] Atualizar `requirements.txt`:
  ```
  google-cloud-documentai>=2.20.0
  azure-ai-formrecognizer>=3.3.0
  anthropic>=0.18.0  # já existe
  ```

**Testes:**
- [ ] `test_credentials_loading.py` - valida todas as credenciais

**ETA:** 1 dia

---

#### 1.2 Criar Arquitetura Base
```python
# utils/ocr/
├── __init__.py
├── base_ocr_provider.py       # Interface abstrata
├── google_document_ai.py      # Provider Google
├── azure_document_intel.py    # Provider Azure
├── claude_vision.py           # Provider Claude
├── ocr_router.py              # Lógica de roteamento
└── confidence_scorer.py       # Scoring de confiança
```

**Código base:**
```python
# base_ocr_provider.py
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class OCRResult:
    text: str
    confidence: float
    provider: str
    metadata: Dict
    page_results: List[Dict]
    cost_usd: float
    processing_time_ms: int

class BaseOCRProvider(ABC):
    @abstractmethod
    def process_document(self, file_path: str) -> OCRResult:
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check credentials/connection"""
        pass
```

**Tasks:**
- [ ] Criar estrutura de pastas `utils/ocr/`
- [ ] Implementar `BaseOCRProvider` (interface)
- [ ] Implementar `OCRResult` dataclass
- [ ] Criar `OCRRouter` com lógica de fallback

**Testes:**
- [ ] `test_base_ocr_provider.py` - interface
- [ ] `test_ocr_result_dataclass.py` - serialização

**ETA:** 2 dias

---

### **FASE 2: Implementar Providers (4-5 dias)**

#### 2.1 Google Document AI Provider
```python
# google_document_ai.py
from google.cloud import documentai_v1 as documentai
from utils.ocr.base_ocr_provider import BaseOCRProvider, OCRResult

class GoogleDocumentAIProvider(BaseOCRProvider):
    def __init__(self):
        self.project_id = os.getenv("GOOGLE_DOCUMENT_AI_PROJECT_ID")
        self.location = os.getenv("GOOGLE_DOCUMENT_AI_LOCATION", "us")
        self.processor_id = os.getenv("GOOGLE_DOCUMENT_AI_PROCESSOR_ID")
        self.client = documentai.DocumentProcessorServiceClient()

    def process_document(self, file_path: str) -> OCRResult:
        # Implementação Document AI
        # - Batch processing para PDFs multipáginas
        # - Extração de tabelas, formulários, texto
        # - Cálculo de confidence médio
        pass

    def _calculate_confidence(self, document: documentai.Document) -> float:
        """Calcula confidence média ponderada por página"""
        pass
```

**Tasks:**
- [ ] Implementar `GoogleDocumentAIProvider`
- [ ] Suporte a PDF multipáginas
- [ ] Extração de layout (tabelas, parágrafos)
- [ ] Cálculo de confidence ponderado
- [ ] Tratamento de erros (quotas, timeout)
- [ ] Cache de resultados (hash do arquivo)

**Testes TDD:**
- [ ] `test_google_doc_ai_simple_pdf.py` - PDF texto limpo
- [ ] `test_google_doc_ai_multipage.py` - 50+ páginas
- [ ] `test_google_doc_ai_tables.py` - extração tabelas
- [ ] `test_google_doc_ai_handwriting.py` - manuscrito
- [ ] `test_google_doc_ai_low_confidence.py` - trigger fallback
- [ ] `test_google_doc_ai_error_handling.py` - quotas/timeout

**ETA:** 2 dias

---

#### 2.2 Azure Document Intelligence Provider
```python
# azure_document_intel.py
from azure.ai.formrecognizer import DocumentAnalysisClient
from utils.ocr.base_ocr_provider import BaseOCRProvider, OCRResult

class AzureDocumentIntelProvider(BaseOCRProvider):
    def __init__(self):
        self.endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        self.key = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_KEY")
        self.client = DocumentAnalysisClient(
            endpoint=self.endpoint,
            credential=AzureKeyCredential(self.key)
        )

    def process_document(self, file_path: str) -> OCRResult:
        # Implementação Azure
        # - prebuilt-read model para OCR geral
        # - prebuilt-layout para tabelas/estrutura
        # - Confidence via analyze_result.pages[].confidence
        pass
```

**Tasks:**
- [ ] Implementar `AzureDocumentIntelProvider`
- [ ] Usar modelo `prebuilt-read` (OCR geral)
- [ ] Fallback para `prebuilt-layout` (formulários)
- [ ] Extração de key-value pairs (campos)
- [ ] Normalização de confidence (compatível Google)

**Testes TDD:**
- [ ] `test_azure_simple_pdf.py`
- [ ] `test_azure_forms.py` - formulários estruturados
- [ ] `test_azure_key_value_extraction.py`
- [ ] `test_azure_confidence_scoring.py`
- [ ] `test_azure_error_handling.py`

**ETA:** 2 dias

---

#### 2.3 Claude Vision Provider
```python
# claude_vision.py
from anthropic import Anthropic
from utils.ocr.base_ocr_provider import BaseOCRProvider, OCRResult

class ClaudeVisionProvider(BaseOCRProvider):
    def __init__(self):
        self.client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def process_document(self, file_path: str) -> OCRResult:
        # Converte PDF → imagens (pdf2image)
        # Envia para Claude Vision com prompt médico
        # Extrai confidence de resposta estruturada

        prompt = """
        Você é um assistente médico especializado em OCR.
        Extraia TODO o texto desta imagem médica, incluindo:
        - Texto impresso e manuscrito
        - Tabelas (preserve estrutura)
        - Carimbos e assinaturas (transcreva se legível)
        - Datas, CIDs, nomes completos

        Retorne JSON:
        {
          "text": "texto completo extraído",
          "confidence": 0.0-1.0,
          "notes": "observações sobre legibilidade"
        }
        """
        pass
```

**Tasks:**
- [ ] Implementar `ClaudeVisionProvider`
- [ ] Conversão PDF → imagens (pdf2image)
- [ ] Prompt especializado para documentos médicos
- [ ] Parsing de resposta JSON estruturada
- [ ] Batching de páginas (máx 5 imagens/request)

**Testes TDD:**
- [ ] `test_claude_vision_handwriting.py` - manuscrito cursivo
- [ ] `test_claude_vision_medical_context.py` - interpreta CIDs
- [ ] `test_claude_vision_structured_output.py` - JSON parsing
- [ ] `test_claude_vision_multipage.py` - batching

**ETA:** 1 dia

---

### **FASE 3: Sistema de Roteamento (2-3 dias)**

#### 3.1 Implementar OCR Router
```python
# ocr_router.py
class OCRRouter:
    def __init__(self):
        self.providers = [
            GoogleDocumentAIProvider(),
            AzureDocumentIntelProvider(),
            ClaudeVisionProvider()
        ]
        self.confidence_thresholds = {
            "google": 0.85,
            "azure": 0.75,
            "claude": 0.60
        }

    def process_with_fallback(self, file_path: str) -> OCRResult:
        """
        Tenta providers em ordem até confidence satisfatório
        """
        results = []

        for provider in self.providers:
            if not provider.is_available():
                continue

            try:
                result = provider.process_document(file_path)
                results.append(result)

                threshold = self.confidence_thresholds[result.provider]

                if result.confidence >= threshold:
                    logger.info(f"✅ {result.provider} confidence {result.confidence:.2f} >= {threshold}")
                    return result
                else:
                    logger.warning(f"⚠️ {result.provider} confidence {result.confidence:.2f} < {threshold}, trying next...")

            except Exception as e:
                logger.error(f"❌ {provider.get_provider_name()} failed: {e}")
                continue

        # Nenhum provider atingiu threshold
        if results:
            best = max(results, key=lambda r: r.confidence)
            if best.confidence < 0.60:
                raise OCRQualityError(f"Best confidence {best.confidence:.2f} < 0.60 - manual review required")
            return best

        raise OCRProviderError("All OCR providers failed")
```

**Tasks:**
- [ ] Implementar `OCRRouter` com fallback em cascata
- [ ] Logging detalhado de cada tentativa
- [ ] Agregação de metadados (custo total, tempo total)
- [ ] Flag de revisão manual (`needs_human_review`)
- [ ] Exceções customizadas (`OCRQualityError`, `OCRProviderError`)

**Testes TDD:**
- [ ] `test_router_primary_success.py` - Google passa no threshold
- [ ] `test_router_fallback_azure.py` - Google falha, Azure sucede
- [ ] `test_router_fallback_claude.py` - Google+Azure falham
- [ ] `test_router_all_providers_fail.py` - exceção
- [ ] `test_router_confidence_too_low.py` - manual review flag
- [ ] `test_router_cost_tracking.py` - soma custos

**ETA:** 2 dias

---

### **FASE 4: Integração com DocumentLoader (2 dias)**

#### 4.1 Atualizar DocumentLoader
```python
# utils/document_loader.py (modificar)
class DocumentLoader:
    def __init__(self):
        # Providers antigos (deprecated)
        self.google_vision = GoogleVisionOCR()  # fallback legacy

        # Novo sistema híbrido
        self.ocr_router = OCRRouter()
        self.use_hybrid_ocr = os.getenv("HORUS_USE_HYBRID_OCR", "1") == "1"

    def load_pdf(self, file_path: str) -> Dict:
        # Extração texto nativo
        native_text = self._extract_native_text(file_path)

        # OCR (novo sistema híbrido)
        if self.use_hybrid_ocr:
            ocr_result = self.ocr_router.process_with_fallback(file_path)

            metadata = {
                "ocr_provider": ocr_result.provider,
                "ocr_confidence": ocr_result.confidence,
                "ocr_cost_usd": ocr_result.cost_usd,
                "ocr_time_ms": ocr_result.processing_time_ms,
                "needs_human_review": ocr_result.confidence < 0.75
            }
        else:
            # Fallback legacy Google Vision
            ocr_result = self.google_vision.process(file_path)
            metadata = {...}

        # Merge texto nativo + OCR
        full_text = self._merge_texts(native_text, ocr_result.text)

        return {
            "text": full_text,
            "metadata": metadata,
            "pages": ocr_result.page_results
        }
```

**Tasks:**
- [ ] Adicionar flag `HORUS_USE_HYBRID_OCR` (default ON)
- [ ] Integrar `OCRRouter` no `DocumentLoader`
- [ ] Manter compatibilidade com Google Vision legacy
- [ ] Merge inteligente texto nativo + OCR
- [ ] Propagar metadados para `generate_laudo_v3.py`

**Testes TDD:**
- [ ] `test_document_loader_hybrid_enabled.py`
- [ ] `test_document_loader_hybrid_disabled.py`
- [ ] `test_document_loader_metadata_propagation.py`
- [ ] `test_document_loader_merge_texts.py`
- [ ] `test_document_loader_backward_compat.py`

**ETA:** 2 dias

---

### **FASE 5: Validação e Otimização (2-3 dias)**

#### 5.1 Testes A/B com Casos Reais
```bash
# Script de validação
python scripts/ocr_ab_test.py \
    --input data/input/_doc_cases/*.pdf \
    --providers google,azure,claude \
    --output reports/ocr_comparison.json
```

**Tasks:**
- [ ] Criar script `scripts/ocr_ab_test.py`
- [ ] Testar 10-20 PDFs variados (limpos, manuscritos, mistos)
- [ ] Comparar resultados:
  - Taxa de extração CPF/CID/datas
  - Confidence médio por provider
  - Custo/latência por provider
  - Taxa de fallback
- [ ] Ajustar thresholds de confidence

**Métricas esperadas:**
```json
{
  "google_document_ai": {
    "success_rate": 85,
    "avg_confidence": 0.92,
    "avg_cost_usd": 0.03,
    "avg_time_ms": 2100
  },
  "azure_fallback_rate": 12,
  "claude_fallback_rate": 3,
  "manual_review_rate": 2
}
```

**ETA:** 2 dias

---

#### 5.2 Cache Avançado
```python
# utils/ocr/cache.py
class OCRCache:
    def __init__(self):
        self.cache_dir = Path(os.getenv("HORUS_OCR_CACHE_DIR", "data/cache/ocr_hybrid"))
        self.cache_dir.mkdir(exist_ok=True)

    def get_cache_key(self, file_path: str, provider: str) -> str:
        """Hash conteúdo + provider"""
        with open(file_path, "rb") as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()
        return f"{file_hash}_{provider}.json"

    def get(self, file_path: str, provider: str) -> Optional[OCRResult]:
        cache_key = self.get_cache_key(file_path, provider)
        cache_file = self.cache_dir / cache_key

        if cache_file.exists():
            return OCRResult.from_json(cache_file.read_text())
        return None

    def set(self, file_path: str, result: OCRResult):
        cache_key = self.get_cache_key(file_path, result.provider)
        cache_file = self.cache_dir / cache_key
        cache_file.write_text(result.to_json())
```

**Tasks:**
- [ ] Implementar `OCRCache` com hash de arquivo
- [ ] Cache por provider (permite A/B test)
- [ ] TTL configurável (default: sem expiração)
- [ ] Limpeza automática (LRU com tamanho máximo)

**Testes:**
- [ ] `test_ocr_cache_hit.py`
- [ ] `test_ocr_cache_miss.py`
- [ ] `test_ocr_cache_invalidation.py`

**ETA:** 1 dia

---

### **FASE 6: Documentação e Deploy (1 dia)**

#### 6.1 Documentação
**Tasks:**
- [ ] Atualizar `README.md` seção OCR
- [ ] Criar `docs/OCR_HYBRID_GUIDE.md`
- [ ] Atualizar `.env.example`
- [ ] Documentar APIs necessárias + custos
- [ ] Criar guia de troubleshooting

#### 6.2 Integração CI/CD
**Tasks:**
- [ ] Adicionar testes OCR em `pytest.ini`
- [ ] Configurar secrets no GitHub Actions (opcional)
- [ ] Skip testes OCR se credenciais ausentes
- [ ] Adicionar badge de status OCR no README

**ETA:** 1 dia

---

## 📊 ESTRUTURA DE TESTES (TDD COMPLETO)

```
tests/
├── unit/
│   ├── ocr/
│   │   ├── test_base_ocr_provider.py           (interface)
│   │   ├── test_ocr_result_dataclass.py        (serialização)
│   │   ├── test_google_doc_ai_*.py             (6 testes)
│   │   ├── test_azure_document_intel_*.py      (5 testes)
│   │   ├── test_claude_vision_*.py             (4 testes)
│   │   ├── test_ocr_router_*.py                (6 testes)
│   │   ├── test_ocr_cache_*.py                 (3 testes)
│   │   └── test_confidence_scorer.py
│   └── test_document_loader_hybrid.py          (5 testes)
│
├── integration/
│   ├── test_ocr_end_to_end.py                  (pipeline completo)
│   ├── test_ocr_fallback_cascade.py            (Google→Azure→Claude)
│   └── test_ocr_cost_tracking.py               (billing)
│
└── fixtures/
    ├── pdfs/
    │   ├── clean_text.pdf
    │   ├── handwritten.pdf
    │   ├── mixed_quality.pdf
    │   ├── tables_complex.pdf
    │   └── multipage_50.pdf
    └── expected_results/
        └── *.json
```

**Total de testes novos:** ~40 testes TDD

---

## 🎯 MÉTRICAS DE SUCESSO

### Antes (Google Vision básico):
```
Completude extração:    75-80%
Manuscrito:             60-70%
Tabelas:                70-75%
Custo/laudo:            $0.03
Falsos negativos QC:    20-25%
```

### Depois (Sistema Híbrido):
```
Completude extração:    >95%
Manuscrito:             85-90%
Tabelas:                >95%
Custo/laudo:            $0.04-0.08
Falsos negativos QC:    <5%
ROI:                    +$200-400/laudo (economia tempo perito)
```

---

## 💰 ANÁLISE DE CUSTO DETALHADA

### Por Provider (preços 2025):
```
Google Document AI:     $1.50/1000 páginas = $0.0015/página
Azure Doc Intelligence: $1.00/1000 páginas = $0.001/página
Claude Vision:          ~$0.01/imagem = $0.01/página

Laudo típico: 20 páginas
```

### Cenários de Custo:
```
Cenário 1 (Google só):
20 páginas × $0.0015 = $0.03/laudo

Cenário 2 (Google 80% + Azure 15% + Claude 5%):
0.80 × $0.03 + 0.15 × $0.02 + 0.05 × $0.20 = $0.037/laudo

Cenário 3 (pior caso - tudo vai pro Claude):
20 × $0.01 = $0.20/laudo
```

**Média esperada:** $0.04-0.06/laudo (+33-100% vs atual)

**ROI:** Redução 2-3h revisão manual = R$ 200-600 economizados

---

## ⚠️ RISCOS E MITIGAÇÕES

| Risco | Probabilidade | Impacto | Mitigação |
|-------|--------------|---------|-----------|
| Google Document AI quota limits | Média | Alto | Cache + retry exponencial + Azure fallback |
| Azure lento para PDFs 50+ páginas | Baixa | Médio | Timeout 30s + fallback Claude |
| Claude Vision custo explosivo | Média | Alto | Threshold rígido 0.60 + flag manual review |
| Credenciais expiram | Baixa | Alto | Health check providers + alertas |
| Breaking changes APIs | Baixa | Alto | Pinning de versões + testes regressão |

---

## 📅 CRONOGRAMA REALISTA

```
Semana 1:
├─ Dia 1-2: Fase 1 (Infraestrutura Base)
├─ Dia 3-4: Fase 2.1 (Google Document AI)
└─ Dia 5: Fase 2.2 início (Azure)

Semana 2:
├─ Dia 6: Fase 2.2 fim + 2.3 (Claude Vision)
├─ Dia 7-8: Fase 3 (OCR Router)
├─ Dia 9-10: Fase 4 (Integração DocumentLoader)
└─ Dia 11-12: Fase 5 (Validação A/B)

Semana 3 (buffer):
└─ Dia 13-14: Fase 6 (Docs + ajustes finais)
```

**Total:** 10-14 dias úteis

---

## ✅ CHECKLIST DE DEPLOY

### Pré-requisitos:
- [ ] Credenciais Google Document AI geradas
- [ ] Credenciais Azure Document Intelligence geradas
- [ ] Anthropic API key válida (já existe)
- [ ] `requirements.txt` atualizado
- [ ] `.env` configurado

### Testes:
- [ ] 40+ testes TDD passando (100%)
- [ ] Cobertura >80% novos módulos
- [ ] Validação A/B com 10+ PDFs reais
- [ ] Zero regressões em testes existentes

### Documentação:
- [ ] README.md atualizado
- [ ] `OCR_HYBRID_GUIDE.md` criado
- [ ] Troubleshooting documentado
- [ ] Changelog atualizado

### Validação Final:
- [ ] Regenerar 3 laudos problemáticos (José Pereira, Haroldo, Ricardo)
- [ ] Comparar QC scores antes/depois
- [ ] Validação manual perito (Dr. Rodolfo)
- [ ] Aprovação para produção

---

## 🚀 PRÓXIMOS PASSOS IMEDIATOS

1. **Dr. Rodolfo:** Gerar credenciais Google Document AI + Azure
2. **Claude Code:** Criar estrutura base `utils/ocr/` + testes
3. **Copilot:** Implementar providers em TDD (Red → Green → Refactor)
4. **Validação:** A/B test com 10 PDFs variados

---

**Versão:** 1.0
**Data:** 14/11/2025
**Status:** 📋 Aguardando credenciais para início

> 💡 **Nota:** Plano flexível, ajustável conforme feedback de testes A/B
