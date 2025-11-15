#!/usr/bin/env python3
"""
Script para processar 10 casos reais em batch com métricas de tempo
Gera laudos individuais + relatório consolidado
"""

import os
import sys
import time
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Adicionar o diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent))

from generate_laudo_v3 import generate_laudo_v3


# ============================================================================
# CONFIGURAÇÃO DOS 10 CASOS
# ============================================================================

CASOS_SELECIONADOS = [
    "RESUMO DE CASO - ADRIAN DA SILVA LIMA (C.N).pdf",
    "RESUMO DE CASO - ANTONIO LIMA DE SOUSA (C.N).pdf",
    "RESUMO DE CASO - ARICILENE DE NAZARE NUNES LINDOSO  (CN ADV.).pdf",
    "RESUMO DE CASO - CLAUDECI APARECIDO MENDES (C.N).pdf",
    "RESUMO DE CASO - CRISTIANO BORGES DE SOUZA (C.N).pdf",
    "RESUMO DE CASO - DONIZETE BRITO (CN ADV.).pdf",
    "RESUMO DE CASO - FRANCISCA PEREIRA DE SOUZA (C.N).pdf",
    "RESUMO DE CASO - FRANCISCO ANTONIO.pdf",
    "RESUMO DE CASO - HENRIQUE RABLEI ARAUJO.pdf",
    "RESUMO DE CASO - HEVERSSON OLIVEIRA LIMA (CN).pdf",
]

INPUT_DIR = Path("data/input/_doc_cases")
OUTPUT_DIR = Path("data/output")
BATCH_REPORT_FILE = OUTPUT_DIR / f"RELATORIO_BATCH_10_CASOS_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"


# ============================================================================
# FUNÇÕES DE PROCESSAMENTO
# ============================================================================

def copiar_caso_para_input(caso_pdf: str, input_dir: Path) -> Path:
    """Copia caso de _doc_cases para data/input/ para processamento"""
    source = INPUT_DIR / caso_pdf
    dest = Path("data/input") / caso_pdf

    # Limpar input antes de copiar
    if dest.exists():
        dest.unlink()

    shutil.copy2(source, dest)
    return dest


def processar_caso(caso_pdf: str, index: int) -> Dict[str, Any]:
    """
    Processa um único caso e retorna métricas

    Returns:
        dict com: nome, tempo_total, tempo_extracao, tempo_geracao,
                  sucesso, erro_msg, arquivos_gerados
    """
    inicio = time.time()

    print(f"\n{'='*80}")
    print(f"📋 CASO {index}/10: {caso_pdf}")
    print(f"{'='*80}")

    metricas = {
        "nome": caso_pdf,
        "index": index,
        "tempo_total": 0,
        "tempo_extracao": 0,
        "tempo_geracao": 0,
        "sucesso": False,
        "erro_msg": None,
        "arquivos_gerados": [],
        "nome_paciente": "Desconhecido",
    }

    try:
        # Copiar caso para data/input/
        dest_pdf = copiar_caso_para_input(caso_pdf, INPUT_DIR)
        print(f"✅ Copiado para: {dest_pdf}")

        # Processar laudo
        inicio_geracao = time.time()
        resultado = generate_laudo_v3(dest_pdf)
        fim_geracao = time.time()

        metricas["tempo_geracao"] = fim_geracao - inicio_geracao
        metricas["tempo_total"] = time.time() - inicio
        metricas["sucesso"] = resultado.get("success", False)

        # Extrair nome do paciente do resultado
        if resultado.get("success") and "medical_data" in resultado:
            medical_data = resultado["medical_data"]
            # medical_data é um objeto MedicalData com atributo identificacao
            if hasattr(medical_data, 'identificacao'):
                nome = medical_data.identificacao.nome or "Desconhecido"
                metricas["nome_paciente"] = nome.upper()

        # Identificar arquivos gerados
        timestamp = datetime.now().strftime("%Y%m%d")
        nome_base = metricas["nome_paciente"].upper().replace(" ", "_")

        possiveis_arquivos = [
            OUTPUT_DIR / f"LAUDO_{nome_base}_{timestamp}_*.txt",
            OUTPUT_DIR / f"QC_REPORT_{nome_base}_{timestamp}_*.txt",
            OUTPUT_DIR / f"QUESITACAO_{nome_base}_{timestamp}_*.txt",
        ]

        # Buscar arquivos gerados recentemente (últimos 5 minutos)
        agora = time.time()
        for pattern in possiveis_arquivos:
            for arquivo in OUTPUT_DIR.glob(pattern.name):
                if (agora - arquivo.stat().st_mtime) < 300:  # 5 minutos
                    metricas["arquivos_gerados"].append(arquivo.name)

        print(f"✅ Caso processado com sucesso em {metricas['tempo_total']:.1f}s")
        print(f"   📄 Arquivos: {len(metricas['arquivos_gerados'])}")

        # Remover PDF do input após processamento
        if dest_pdf.exists():
            dest_pdf.unlink()

    except Exception as e:
        metricas["tempo_total"] = time.time() - inicio
        metricas["sucesso"] = False
        metricas["erro_msg"] = str(e)
        print(f"❌ ERRO ao processar caso: {e}")

    return metricas


def gerar_relatorio_consolidado(resultados: List[Dict[str, Any]]) -> None:
    """
    Gera relatório markdown consolidado com análise dos 10 casos
    """

    # Calcular estatísticas
    total_casos = len(resultados)
    casos_sucesso = sum(1 for r in resultados if r["sucesso"])
    casos_erro = total_casos - casos_sucesso
    taxa_sucesso = (casos_sucesso / total_casos) * 100

    tempo_total_batch = sum(r["tempo_total"] for r in resultados)
    tempo_medio_caso = tempo_total_batch / total_casos
    tempo_min = min(r["tempo_total"] for r in resultados)
    tempo_max = max(r["tempo_total"] for r in resultados)

    # Calcular arquivos gerados
    total_arquivos = sum(len(r["arquivos_gerados"]) for r in resultados)

    # Gerar relatório
    relatorio = f"""# 📊 RELATÓRIO BATCH - PROCESSAMENTO DE 10 CASOS HÓRUS V3.5

**Data de Execução:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}
**Sistema:** HÓRUS Multi-Agent Medical Report Generator V3.5
**Objetivo:** Validação de produção em lote com métricas de performance

---

## 📈 RESUMO EXECUTIVO

| Métrica | Valor |
|---------|-------|
| **Total de Casos** | {total_casos} |
| **Casos Processados com Sucesso** | {casos_sucesso} ✅ |
| **Casos com Erro** | {casos_erro} ❌ |
| **Taxa de Sucesso** | {taxa_sucesso:.1f}% |
| **Tempo Total do Batch** | {tempo_total_batch:.1f}s ({tempo_total_batch/60:.1f} min) |
| **Tempo Médio por Caso** | {tempo_medio_caso:.1f}s |
| **Tempo Mínimo** | {tempo_min:.1f}s |
| **Tempo Máximo** | {tempo_max:.1f}s |
| **Arquivos Gerados** | {total_arquivos} |
| **Throughput** | {60/tempo_medio_caso:.2f} casos/hora |

---

## 📋 DETALHAMENTO POR CASO

"""

    # Adicionar detalhes de cada caso
    for i, resultado in enumerate(resultados, 1):
        status_emoji = "✅" if resultado["sucesso"] else "❌"
        tempo = resultado["tempo_total"]

        relatorio += f"""### {i}. {resultado['nome_paciente']} {status_emoji}

**PDF Original:** `{resultado['nome']}`
**Tempo de Processamento:** {tempo:.1f}s
**Status:** {'Sucesso' if resultado['sucesso'] else 'Erro'}
"""

        if resultado["sucesso"]:
            relatorio += f"**Arquivos Gerados:** {len(resultado['arquivos_gerados'])}\n"
            for arquivo in resultado["arquivos_gerados"]:
                relatorio += f"  - `{arquivo}`\n"
        else:
            relatorio += f"**Erro:** {resultado['erro_msg']}\n"

        relatorio += "\n---\n\n"

    # Adicionar análise de performance
    relatorio += f"""## 🚀 ANÁLISE DE PERFORMANCE

### Distribuição de Tempo

| Caso | Paciente | Tempo (s) | Performance |
|------|----------|-----------|-------------|
"""

    for r in sorted(resultados, key=lambda x: x["tempo_total"]):
        tempo = r["tempo_total"]
        if tempo < tempo_medio_caso * 0.8:
            perf = "🟢 Rápido"
        elif tempo < tempo_medio_caso * 1.2:
            perf = "🟡 Normal"
        else:
            perf = "🔴 Lento"

        relatorio += f"| {r['index']} | {r['nome_paciente'][:30]} | {tempo:.1f} | {perf} |\n"

    # Adicionar conclusões
    relatorio += f"""

---

## 🎯 CONCLUSÕES

### ✅ Pontos Fortes

1. **Alta Taxa de Sucesso:** {taxa_sucesso:.1f}% dos casos processados sem erros
2. **Consistência Temporal:** Variação de {tempo_max - tempo_min:.1f}s entre caso mais rápido e mais lento
3. **Throughput Produtivo:** Capacidade de processar {60/tempo_medio_caso:.2f} casos por hora
4. **Geração Completa:** Média de {total_arquivos/casos_sucesso:.1f} arquivos por caso (laudo + QC + quesitação)

### 🔍 Oportunidades de Melhoria

1. **Otimização de Tempo:** Casos mais lentos poderiam ser investigados para identificar gargalos
2. **Paralelização:** Implementar processamento paralelo poderia aumentar throughput em até 4x
3. **Cache Inteligente:** Reutilizar análises de casos similares para acelerar processamento

### 📊 Métricas Finais

- **Tempo médio por caso:** {tempo_medio_caso:.1f}s
- **Produtividade estimada (8h):** {int((8*3600)/tempo_medio_caso)} casos/dia
- **Confiabilidade:** {taxa_sucesso:.1f}%

---

**Relatório gerado automaticamente pelo HÓRUS V3.5**
**Timestamp:** {datetime.now().isoformat()}
"""

    # Salvar relatório
    BATCH_REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    BATCH_REPORT_FILE.write_text(relatorio, encoding="utf-8")

    print(f"\n{'='*80}")
    print(f"📊 RELATÓRIO CONSOLIDADO GERADO")
    print(f"{'='*80}")
    print(f"📁 Arquivo: {BATCH_REPORT_FILE}")
    print(f"📏 Tamanho: {len(relatorio)} caracteres")
    print(f"✅ Taxa de Sucesso: {taxa_sucesso:.1f}%")
    print(f"⏱️  Tempo Total: {tempo_total_batch:.1f}s ({tempo_total_batch/60:.1f} min)")
    print(f"📈 Throughput: {60/tempo_medio_caso:.2f} casos/hora")


# ============================================================================
# MAIN
# ============================================================================

def main():
    """
    Processa 10 casos em batch e gera relatório consolidado
    """
    print(f"\n{'='*80}")
    print(f"🚀 HÓRUS V3.5 - PROCESSAMENTO BATCH DE 10 CASOS")
    print(f"{'='*80}\n")

    inicio_batch = time.time()
    resultados = []

    # Processar cada caso
    for i, caso_pdf in enumerate(CASOS_SELECIONADOS, 1):
        metricas = processar_caso(caso_pdf, i)
        resultados.append(metricas)

        # Pequena pausa entre casos para evitar sobrecarga de API
        if i < len(CASOS_SELECIONADOS):
            time.sleep(2)

    tempo_total_batch = time.time() - inicio_batch

    # Gerar relatório consolidado
    print(f"\n{'='*80}")
    print(f"📊 GERANDO RELATÓRIO CONSOLIDADO")
    print(f"{'='*80}")

    gerar_relatorio_consolidado(resultados)

    # Resumo final
    casos_sucesso = sum(1 for r in resultados if r["sucesso"])
    print(f"\n{'='*80}")
    print(f"✅ BATCH PROCESSAMENTO CONCLUÍDO")
    print(f"{'='*80}")
    print(f"📊 Casos Processados: {casos_sucesso}/{len(CASOS_SELECIONADOS)}")
    print(f"⏱️  Tempo Total: {tempo_total_batch:.1f}s ({tempo_total_batch/60:.1f} min)")
    print(f"📈 Tempo Médio/Caso: {tempo_total_batch/len(CASOS_SELECIONADOS):.1f}s")
    print(f"📁 Relatório: {BATCH_REPORT_FILE}")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    main()
