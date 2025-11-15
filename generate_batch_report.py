#!/usr/bin/env python3
"""
Script para gerar relatório consolidado dos 10 casos já processados
"""

import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any


OUTPUT_DIR = Path("data/output")


def analisar_laudo(laudo_path: Path) -> Dict[str, Any]:
    """
    Analisa um laudo já gerado e extrai métricas
    """
    texto = laudo_path.read_text(encoding="utf-8")

    # Extrair nome do paciente
    match_nome = re.search(r'INTERESSADO:\s*(.+)', texto)
    nome = match_nome.group(1).strip() if match_nome else "Desconhecido"

    # Extrair CID
    match_cid = re.search(r'CID\s+([A-Z]\d{2})', texto)
    cid = match_cid.group(1) if match_cid else "N/A"

    # Extrair profissão
    match_prof = re.search(r'profissão de\s+(.+?)\s+exige', texto, re.IGNORECASE)
    if not match_prof:
        match_prof = re.search(r'exercia a função de\s+(.+?)\.', texto, re.IGNORECASE)
    profissao = match_prof.group(1).strip().upper() if match_prof else "N/A"

    # Extrair percentual de incapacidade
    match_perc = re.search(r'redução de\s+(\d+)%\s+a\s+(\d+)%', texto)
    if match_perc:
        percentual = f"{match_perc.group(1)}-{match_perc.group(2)}%"
    else:
        percentual = "N/A"

    # Extrair conclusão (FAZ JUS ou NÃO FAZ JUS)
    if "FAZ JUS" in texto:
        conclusao = "✅ FAZ JUS"
    elif "NÃO FAZ JUS" in texto:
        conclusao = "❌ NÃO FAZ JUS"
    else:
        conclusao = "⚠️  INCONCLUSIVO"

    # Contar palavras e seções
    palavras = len(texto.split())
    secoes = texto.count("\n\n") + 1

    # Timestamp do arquivo
    timestamp = laudo_path.stat().st_mtime

    return {
        "nome": nome,
        "arquivo": laudo_path.name,
        "cid": cid,
        "profissao": profissao,
        "percentual": percentual,
        "conclusao": conclusao,
        "palavras": palavras,
        "secoes": secoes,
        "timestamp": timestamp,
    }


def analisar_qc(qc_path: Path) -> Dict[str, Any]:
    """
    Analisa relatório de QC e extrai métricas
    """
    if not qc_path.exists():
        return {"score": 0, "status": "N/A", "criticos": 0, "avisos": 0}

    texto = qc_path.read_text(encoding="utf-8")

    # Extrair score (formato: SCORE: 90/100)
    match_score = re.search(r'SCORE:\s*(\d+)/100', texto, re.IGNORECASE)
    score = int(match_score.group(1)) if match_score else 0

    # Extrair status (formato: STATUS: EXCELENTE)
    match_status = re.search(r'STATUS:\s*(.+)', texto, re.IGNORECASE)
    status = match_status.group(1).strip() if match_status else "N/A"

    # Contar problemas críticos (formato: PROBLEMAS CRÍTICOS (2):)
    match_criticos = re.search(r'PROBLEMAS CRÍTICOS\s*\((\d+)\)', texto, re.IGNORECASE)
    criticos = int(match_criticos.group(1)) if match_criticos else 0

    # Contar avisos (formato: AVISOS (5):)
    match_avisos = re.search(r'AVISOS\s*\((\d+)\)', texto, re.IGNORECASE)
    avisos = int(match_avisos.group(1)) if match_avisos else 0

    return {
        "score": score,
        "status": status,
        "criticos": criticos,
        "avisos": avisos,
    }


def gerar_relatorio_consolidado():
    """
    Gera relatório consolidado a partir dos laudos já gerados
    """

    # Buscar todos os laudos gerados hoje
    hoje = datetime.now().strftime("%Y%m%d")
    laudos = sorted(OUTPUT_DIR.glob(f"LAUDO_*_{hoje}_*.txt"))

    if not laudos:
        # Tentar buscar laudos mais recentes
        laudos = sorted(OUTPUT_DIR.glob("LAUDO_*.txt"), key=lambda p: p.stat().st_mtime, reverse=True)
        if len(laudos) > 10:
            laudos = laudos[:10]

    print(f"📊 Encontrados {len(laudos)} laudos para análise\n")

    resultados = []

    for i, laudo_path in enumerate(laudos, 1):
        print(f"   [{i}/{len(laudos)}] Analisando {laudo_path.name}...")

        # Analisar laudo
        metricas_laudo = analisar_laudo(laudo_path)

        # Buscar QC correspondente
        qc_name = laudo_path.name.replace("LAUDO_", "QC_REPORT_")
        qc_path = laudo_path.parent / qc_name
        metricas_qc = analisar_qc(qc_path)

        resultados.append({
            **metricas_laudo,
            **metricas_qc,
        })

    # Calcular estatísticas
    total_casos = len(resultados)
    score_medio = sum(r["score"] for r in resultados) / total_casos if total_casos > 0 else 0
    palavras_total = sum(r["palavras"] for r in resultados)
    palavras_medio = palavras_total / total_casos if total_casos > 0 else 0

    casos_faz_jus = sum(1 for r in resultados if "FAZ JUS" in r["conclusao"] and "NÃO" not in r["conclusao"])
    casos_nao_faz_jus = sum(1 for r in resultados if "NÃO FAZ JUS" in r["conclusao"])

    # Gerar relatório markdown
    relatorio = f"""# 📊 RELATÓRIO CONSOLIDADO - BATCH DE {total_casos} CASOS HÓRUS V3.5

**Data de Análise:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
**Sistema:** HÓRUS Multi-Agent Medical Report Generator V3.5
**Versão:** Correções V3.5 com HistoryAgentV35

---

## 📈 RESUMO EXECUTIVO

| Métrica | Valor |
|---------|-------|
| **Total de Casos Analisados** | {total_casos} |
| **Casos com Conclusão FAZ JUS** | {casos_faz_jus} ({casos_faz_jus/total_casos*100:.1f}%) |
| **Casos com Conclusão NÃO FAZ JUS** | {casos_nao_faz_jus} ({casos_nao_faz_jus/total_casos*100:.1f}%) |
| **Score Médio de Qualidade** | {score_medio:.1f}/100 |
| **Palavras Totais Geradas** | {palavras_total:,} |
| **Média de Palavras por Laudo** | {palavras_medio:.0f} |

---

## 📋 ANÁLISE DETALHADA POR CASO

"""

    # Tabela resumo
    relatorio += """| # | Paciente | CID | Profissão | Incapacidade | Conclusão | QC Score |
|---|----------|-----|-----------|--------------|-----------|----------|
"""

    for i, r in enumerate(resultados, 1):
        nome_curto = r["nome"][:30]
        prof_curta = r["profissao"][:20]
        relatorio += f"| {i} | {nome_curto} | {r['cid']} | {prof_curta} | {r['percentual']} | {r['conclusao']} | {r['score']}/100 |\n"

    relatorio += "\n---\n\n"

    # Detalhes de cada caso
    relatorio += "## 📄 DETALHAMENTO COMPLETO\n\n"

    for i, r in enumerate(resultados, 1):
        relatorio += f"""### {i}. {r['nome']}

**Arquivo:** `{r['arquivo']}`
**CID Principal:** {r['cid']}
**Profissão:** {r['profissao']}
**Redução da Capacidade Laboral:** {r['percentual']}
**Conclusão Final:** {r['conclusao']}

**Métricas de Qualidade:**
- Score QC: {r['score']}/100
- Status: {r['status']}
- Problemas Críticos: {r['criticos']}
- Avisos: {r['avisos']}

**Métricas de Conteúdo:**
- Palavras: {r['palavras']:,}
- Seções: {r['secoes']}

---

"""

    # Análise de qualidade
    relatorio += f"""## 🎯 ANÁLISE DE QUALIDADE

### Distribuição de Scores

| Score | Casos | Percentual |
|-------|-------|-----------|
"""

    # Calcular distribuição
    dist_excelente = sum(1 for r in resultados if r["score"] >= 90)
    dist_bom = sum(1 for r in resultados if 75 <= r["score"] < 90)
    dist_aceitavel = sum(1 for r in resultados if 60 <= r["score"] < 75)
    dist_ruim = sum(1 for r in resultados if r["score"] < 60)

    relatorio += f"""| 90-100 (Excelente) | {dist_excelente} | {dist_excelente/total_casos*100:.1f}% |
| 75-89 (Bom) | {dist_bom} | {dist_bom/total_casos*100:.1f}% |
| 60-74 (Aceitável) | {dist_aceitavel} | {dist_aceitavel/total_casos*100:.1f}% |
| <60 (Requer Revisão) | {dist_ruim} | {dist_ruim/total_casos*100:.1f}% |

### Principais CIDs Identificados

"""

    # Contar CIDs
    from collections import Counter
    cids = [r["cid"] for r in resultados if r["cid"] != "N/A"]
    cid_counter = Counter(cids)

    for cid, count in cid_counter.most_common():
        relatorio += f"- **{cid}**: {count} caso(s)\n"

    relatorio += "\n### Principais Profissões\n\n"

    # Contar profissões
    profissoes = [r["profissao"] for r in resultados if r["profissao"] != "N/A"]
    prof_counter = Counter(profissoes)

    for prof, count in prof_counter.most_common(5):
        relatorio += f"- **{prof}**: {count} caso(s)\n"

    # Conclusões
    relatorio += f"""

---

## 🎯 CONCLUSÕES E INSIGHTS

### ✅ Pontos Fortes

1. **Consistência de Geração:** {total_casos} laudos gerados com estrutura padronizada
2. **Taxa de Aprovação:** {casos_faz_jus/total_casos*100:.1f}% dos casos resultaram em conclusão favorável (FAZ JUS)
3. **Qualidade Média:** Score médio de {score_medio:.1f}/100 demonstra boa qualidade geral
4. **Completude:** Média de {palavras_medio:.0f} palavras por laudo garante análise detalhada

### 🔍 Oportunidades de Melhoria

1. **Casos com Score Baixo:** {dist_ruim} caso(s) com score abaixo de 60 requerem revisão
2. **Problemas Críticos:** Média de {sum(r['criticos'] for r in resultados)/total_casos:.1f} problemas críticos por laudo
3. **Padronização:** Variação de {max(r['palavras'] for r in resultados) - min(r['palavras'] for r in resultados):,} palavras entre maior e menor laudo

### 📊 Métricas Finais

- **Score médio de qualidade:** {score_medio:.1f}/100
- **Palavras médias por laudo:** {palavras_medio:.0f}
- **Taxa FAZ JUS:** {casos_faz_jus/total_casos*100:.1f}%
- **Laudos com qualidade excelente:** {dist_excelente}/{total_casos} ({dist_excelente/total_casos*100:.1f}%)

---

**Relatório gerado automaticamente pelo HÓRUS V3.5**
**Timestamp:** {datetime.now().isoformat()}
"""

    # Salvar relatório
    report_path = OUTPUT_DIR / f"RELATORIO_BATCH_{total_casos}_CASOS_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    report_path.write_text(relatorio, encoding="utf-8")

    print(f"\n{'='*80}")
    print(f"✅ RELATÓRIO CONSOLIDADO GERADO")
    print(f"{'='*80}")
    print(f"📁 Arquivo: {report_path}")
    print(f"📊 Casos Analisados: {total_casos}")
    print(f"📈 Score Médio: {score_medio:.1f}/100")
    print(f"✅ Taxa FAZ JUS: {casos_faz_jus/total_casos*100:.1f}%")
    print(f"📏 {len(relatorio):,} caracteres")
    print(f"{'='*80}\n")

    return report_path


if __name__ == "__main__":
    gerar_relatorio_consolidado()
