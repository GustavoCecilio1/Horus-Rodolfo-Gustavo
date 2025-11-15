# Template de Integração: PubMed Reference Validator → Quality Control Agent

## Visão Geral

Este template descreve como a skill `pubmed-reference-validator` se integra ao `quality_control_agent.py` para validação automática de referências bibliográficas.

## Pontos de Integração

### 1. Validação de PMIDs Existentes (CHECK 11)

**Localização:** `quality_control_agent.py` linhas 189-203

**Funcionalidade Atual:**
```python
# CHECK 11: Validação de PMIDs (fontes científicas)
from utils.pubmed_validator import get_pmid_validation_report

pmid_report = get_pmid_validation_report(laudo)

if pmid_report["pmids_invalidos"]:
    pmids_str = ", ".join(pmid_report["pmids_invalidos"])
    critical_issues.append(f"PMIDs INVÁLIDOS detectados: {pmids_str}")
    score -= 10  # -10 pontos por PMIDs falsos

if pmid_report["pmids_validos"]:
    warnings.append(f"✅ {len(pmid_report['pmids_validos'])} PMIDs validados com sucesso")
```

**Integração com Skill (PROPOSTA):**
```python
# CHECK 11 MELHORADO: Validação + Sugestão de Correção
from utils.pubmed_validator import get_pmid_validation_report

pmid_report = get_pmid_validation_report(laudo)

if pmid_report["pmids_invalidos"]:
    pmids_str = ", ".join(pmid_report["pmids_invalidos"])
    critical_issues.append(f"PMIDs INVÁLIDOS detectados: {pmids_str}")

    # 🆕 SKILL: Sugerir alternativas válidas
    try:
        from skills.pubmed_reference_validator.scripts.smart_pubmed_search import suggest_valid_alternatives

        sugestoes = suggest_valid_alternatives(
            pmids_invalidos=pmid_report["pmids_invalidos"],
            cid=data.diagnostico.cid_principal,
            contexto=laudo[:1000]  # Primeiro parágrafo para contexto
        )

        suggestions.append(
            f"💡 CORREÇÃO DE PMIDs INVÁLIDOS:\n{sugestoes}"
        )

        score -= 5  # Penalização reduzida (skill ajuda a corrigir)

    except ImportError:
        # Skill não disponível, usar comportamento original
        score -= 10
        suggestions.append("⚠️  Instale a skill pubmed-reference-validator para sugestões automáticas")

if pmid_report["pmids_validos"]:
    bonus_msg = f"✅ {len(pmid_report['pmids_validos'])} PMIDs validados com sucesso"
    warnings.append(bonus_msg)
    # Bônus por usar fontes científicas validadas
    score += min(len(pmid_report['pmids_validos']) * 2, 6)  # +2 pts/PMID, max +6
```

### 2. Sugestão Proativa de PMIDs (CHECK 12 - NOVO)

**Localização:** Adicionar após CHECK 11 em `quality_control_agent.py` ~linha 220

**Código Proposto:**
```python
# CHECK 12 (NOVO): Proatividade - Sugerir PMIDs se laudo não tiver
if pmid_report["total_pmids"] < 2:  # Menos de 2 PMIDs
    try:
        from skills.pubmed_reference_validator.scripts.smart_pubmed_search import suggest_relevant_pmids

        self.logger.info("🔬 Buscando PMIDs relevantes para fortalecer laudo...")

        # Buscar 2-3 PMIDs relevantes
        pmids_sugeridos = suggest_relevant_pmids(
            cid=data.diagnostico.cid_principal,
            sequelas=data.diagnostico.sequelas[:3],  # Top 3 sequelas
            profissao=data.identificacao.profissao,
            limit=3
        )

        if pmids_sugeridos:
            # Formatar sugestão amigável
            sugestao_texto = self._format_pmid_suggestions(pmids_sugeridos, data)

            suggestions.append(
                f"🔬 FORTALECIMENTO CIENTÍFICO:\n\n"
                f"Laudo possui apenas {pmid_report['total_pmids']} PMID(s).\n"
                f"Recomendamos adicionar 2-3 evidências científicas.\n\n"
                f"{sugestao_texto}"
            )

            # Penalização por baixa robustez científica
            if pmid_report["total_pmids"] == 0:
                warnings.append("⚠️  Laudo sem referências científicas (PMIDs)")
                score -= 5

            self.logger.info(f"✅ {len(pmids_sugeridos)} PMIDs relevantes sugeridos")
        else:
            warnings.append("ℹ️  Não foram encontrados PMIDs adicionais relevantes")

    except ImportError:
        self.logger.warning("⚠️  Skill pubmed-reference-validator não disponível")
    except Exception as e:
        self.logger.warning(f"⚠️  Erro ao buscar PMIDs: {e}")
```

### 3. Método Auxiliar de Formatação

**Localização:** Adicionar como método privado na classe `QualityControlAgent`

```python
def _format_pmid_suggestions(self, pmids: List[Dict], data: MedicalData) -> str:
    """
    Formata sugestões de PMIDs de forma legível para relatório QC.

    Args:
        pmids: Lista de dicionários com PMIDs formatados
        data: MedicalData do caso

    Returns:
        String formatada com sugestões
    """
    output = []

    for i, pmid in enumerate(pmids, 1):
        output.append(f"\n{'─' * 60}")
        output.append(f"SUGESTÃO {i} - {pmid['stars']} {pmid['priority']}")
        output.append(f"{'─' * 60}\n")

        output.append(f"PMID: {pmid['pmid']} (Score: {pmid['relevance_score']}/100)")

        if pmid['is_brazilian']:
            output.append("🇧🇷 FONTE BRASILEIRA")

        output.append(f"\nREFERÊNCIA ABNT:")
        output.append(pmid['referencia_abnt'])

        if pmid['titulo_original'] != pmid['titulo_pt']:
            output.append(f"\nTÍTULO ORIGINAL:")
            output.append(pmid['titulo_original'])

        if pmid['resumo_pt']:
            output.append(f"\nPRINCIPAIS ACHADOS:")
            output.append(pmid['resumo_pt'][:200] + "...")

        output.append(f"\nONDE INSERIR:")
        output.append(f"Seção 5 (DISCUSSÃO TÉCNICA) ou Seção 8 (REFERÊNCIAS BIBLIOGRÁFICAS)")

    output.append(f"\n{'═' * 60}")
    output.append("\n💡 INSTRUÇÕES:")
    output.append("1. Copie as REFERÊNCIAS ABNT para seção 8 do laudo")
    output.append("2. Cite os PMIDs na Discussão Técnica para fundamentar argumentação")
    output.append("3. Formato de citação no texto: '...conforme estudo (PMID: 12345678)...'")
    output.append(f"{'═' * 60}\n")

    return "\n".join(output)
```

## Exemplo de Saída no Relatório QC

### Cenário 1: PMID Inválido Detectado

```
══════════════════════════════════════════════════════════════
📊 RELATÓRIO DE QUALIDADE - ADRIAN DA SILVA LIMA
══════════════════════════════════════════════════════════════

STATUS: BOM
SCORE: 83/100

🔴 PROBLEMAS CRÍTICOS (1):
• PMIDs INVÁLIDOS detectados: 99999999

💡 SUGESTÕES (2):
• 💡 CORREÇÃO DE PMIDs INVÁLIDOS:

  Substitua PMID: 99999999 por alternativa válida:

  PMID: 38169319 (Score: 92/100)
  SMITH, J. et al. Resultados funcionais de longo prazo após
  fraturas tibiais em trabalhadores manuais. Journal of
  Orthopaedic Trauma, v. 38, n. 2, p. 145-152, 2024.
  PMID: 38169319.

  TÍTULO ORIGINAL:
  "Long-term functional outcomes after tibial fractures in
  manual laborers"

  USO NO TEXTO:
  "Estudos demonstram redução de 35-45% na capacidade laboral
  de trabalhadores manuais pós-fratura de membros inferiores
  (PMID: 38169319), confirmando os achados periciais."

══════════════════════════════════════════════════════════════
```

### Cenário 2: Laudo Sem PMIDs (Sugestão Proativa)

```
══════════════════════════════════════════════════════════════
📊 RELATÓRIO DE QUALIDADE - ADRIAN DA SILVA LIMA
══════════════════════════════════════════════════════════════

STATUS: ACEITÁVEL
SCORE: 72/100

⚠️  AVISOS (3):
• ⚠️  Laudo sem referências científicas (PMIDs)
• Lei 8.213/91 citada ✓
• Decreto 3.048/99 citado ✓

💡 SUGESTÕES (1):
• 🔬 FORTALECIMENTO CIENTÍFICO:

  Laudo possui apenas 0 PMID(s).
  Recomendamos adicionar 2-3 evidências científicas.

  ────────────────────────────────────────────────────────────
  SUGESTÃO 1 - ⭐⭐⭐⭐⭐ PRIORIDADE MÁXIMA
  ────────────────────────────────────────────────────────────

  PMID: 36428915 (Score: 95/100)
  🇧🇷 FONTE BRASILEIRA

  REFERÊNCIA ABNT:
  OLIVEIRA, P. R. et al. Avaliação funcional de trabalhadores
  rurais após fraturas de membros inferiores: estudo
  prospectivo de 5 anos. Acta Ortopédica Brasileira, v. 30,
  n. 4, p. e245801, 2022. PMID: 36428915.

  PRINCIPAIS ACHADOS:
  "O estudo demonstrou redução média de 42% na capacidade
  laboral de trabalhadores rurais após fraturas de membros
  inferiores tratadas cirurgicamente, com dor residual
  presente em 78% dos casos após consolidação óssea."

  ONDE INSERIR:
  Seção 5 (DISCUSSÃO TÉCNICA) ou Seção 8 (REFERÊNCIAS
  BIBLIOGRÁFICAS)

  [... mais 2 sugestões similares ...]

  ════════════════════════════════════════════════════════════

  💡 INSTRUÇÕES:
  1. Copie as REFERÊNCIAS ABNT para seção 8 do laudo
  2. Cite os PMIDs na Discussão Técnica para fundamentar
     argumentação
  3. Formato de citação no texto: '...conforme estudo
     (PMID: 12345678)...'
  ════════════════════════════════════════════════════════════

══════════════════════════════════════════════════════════════
IMPACTO ESTIMADO: +15-18 pontos no score QC ao adicionar PMIDs
══════════════════════════════════════════════════════════════
```

## Configuração de Instalação

### Dependências Python

Adicionar ao `requirements.txt`:
```
requests>=2.31.0
deep-translator>=1.11.4
```

Instalar:
```bash
pip install requests deep-translator
```

### Teste de Funcionamento

```bash
# Testar skill isoladamente
cd .claude/skills/pubmed-reference-validator
python scripts/smart_pubmed_search.py --test

# Testar integração com QC
python -c "
from agents.quality_control_agent import QualityControlAgent
from agents.claude_extractor_agent import MedicalData

qc = QualityControlAgent()
# ... teste de integração ...
"
```

## Flags de Controle

Adicionar variáveis de ambiente para controle:

```bash
# Desabilitar sugestões proativas temporariamente
export DISABLE_PMID_SUGGESTIONS=1

# Desabilitar tradução (usar títulos originais)
export DISABLE_TRANSLATION=1

# Aumentar timeout PubMed API
export PUBMED_TIMEOUT=15

# Aumentar limite de PMIDs sugeridos
export PMID_SUGGESTION_LIMIT=5
```

## Métricas e Monitoramento

A skill gera arquivo de métricas em:
```
.claude/skills/pubmed-reference-validator/metrics/monthly_report.json
```

Conteúdo:
```json
{
  "period": "2025-10",
  "total_validations": 45,
  "invalid_pmids_detected": 3,
  "suggestions_generated": 38,
  "suggestions_accepted": 24,
  "acceptance_rate": 0.63,
  "avg_score_improvement": 16.5,
  "most_suggested_pmids": [
    {"pmid": "38169319", "count": 12},
    {"pmid": "36428915", "count": 8}
  ]
}
```

## Troubleshooting

### Skill não ativa automaticamente
```bash
# Verificar se arquivos existem
ls -la .claude/skills/pubmed-reference-validator/

# Verificar logs
tail -f logs/quality_control.log | grep -i pubmed
```

### Erro de importação
```python
# No quality_control_agent.py, usar try/except robusto
try:
    from skills.pubmed_reference_validator.scripts import smart_pubmed_search
except ImportError as e:
    logger.warning(f"Skill pubmed-reference-validator não disponível: {e}")
    # Continuar sem a skill
```

### Timeout PubMed API
```bash
# Aumentar timeout
export PUBMED_TIMEOUT=15

# Usar cache para evitar chamadas repetidas
# Cache automático por 15 minutos em:
# .claude/skills/pubmed-reference-validator/scripts/.cache/
```

## Roadmap de Melhorias Futuras

- [ ] V2.0: Integração com serviço de tradução profissional (DeepL Pro)
- [ ] V2.1: Busca em SciELO para priorizar fontes brasileiras
- [ ] V2.2: Análise de qualidade metodológica (Jadad score)
- [ ] V2.3: Exportação de biblioteca Zotero/Mendeley
- [ ] V2.4: Dashboard web de métricas
- [ ] V2.5: Notificações de novos PMIDs relevantes (email semanal)
