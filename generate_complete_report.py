#!/usr/bin/env python3
"""
SISTEMA HÓRUS V3.4 - PIPELINE UNIFICADO COM EXPORTAÇÃO DOCX

Pipeline Completo: PDF → Laudo Pericial + Quesitação Estratégica

NOVIDADES V3.4:
- Exportação para DOCX profissional (design moderno)
- Tabelas cronológicas no histórico
- Formatação Arial 12pt padrão
- Espaço para assinatura do perito

ESTRUTURA DE SAÍDA:
TXT (padrão):
1. LAUDO_[NOME]_[DATA].txt
2. QUESITACAO_[NOME]_[DATA].txt
3. QC_REPORT_[NOME]_[DATA].txt

DOCX (com --docx):
1. LAUDO_[NOME]_[DATA].docx (formatado profissionalmente)
2. QUESITACAO_[NOME]_[DATA].docx (1 página, espaço para respostas)

CUSTO TOTAL ESTIMADO: ~$0.20 por caso completo

USO:
    # Modo TXT (padrão)
    python3 generate_complete_report.py

    # Modo DOCX
    python3 generate_complete_report.py --docx

    # Especificar PDF
    python3 generate_complete_report.py data/input/caso.pdf --docx
"""

import sys
from pathlib import Path
from datetime import datetime

# Importa funções dos pipelines existentes
from generate_laudo_v3 import generate_laudo_v3, extract_text_from_pdf

# Importa agentes
from agents.questionnaire_formulation_agent import QuestionnaireFormulationAgent
from agents.questionnaire_agent import QuestionnaireAgent

# Importa formatadores DOCX
from utils.docx_formatter import LaudoDocxFormatter, QuesitacaoDocxFormatter


def generate_questionnaire_from_laudo(
    laudo_text: str,
    medical_data,
    nome_paciente: str
) -> dict:
    """
    Gera quesitação estratégica a partir do laudo já gerado.

    Args:
        laudo_text: Texto completo do laudo
        medical_data: Objeto MedicalData do ClaudeExtractorAgent
        nome_paciente: Nome do paciente para o arquivo

    Returns:
        Dict com resultado da geração
    """
    print("🎯 Gerando quesitação estratégica...")

    # Obter lista de quesitos já respondidos no laudo
    questionnaire_agent = QuestionnaireAgent()
    quesitos_respondidos = questionnaire_agent.get_questionnaire_list()

    # Gerar quesitação estratégica
    formulator = QuestionnaireFormulationAgent()
    result = formulator.execute({
        "medical_data": medical_data,
        "laudo_completo": laudo_text,
        "quesitos_respondidos": quesitos_respondidos
    })

    if not result.success:
        return {"success": False, "error": result.error}

    questionnaire_text = result.data

    print(f"   ✅ Quesitação gerada!")
    print(f"   • Quesitos: {result.metadata.get('num_quesitos', 5)}")
    print(f"   • Palavras: {result.metadata['palavras']}")
    print(f"   • Tokens: {result.metadata['tokens']['input']} input + {result.metadata['tokens']['output']} output")

    # Salvar documento
    output_dir = Path("data/output")
    output_dir.mkdir(exist_ok=True, parents=True)

    nome_arquivo = nome_paciente.replace(' ', '_').replace('/', '_')
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_filename = f"QUESITACAO_{nome_arquivo}_{timestamp}.txt"
    output_path = output_dir / output_filename

    output_path.write_text(questionnaire_text, encoding='utf-8')

    # Calcular custo estimado
    total_tokens = result.metadata['tokens']['input'] + result.metadata['tokens']['output']
    cost_estimate = (total_tokens / 1_000_000) * 9  # ~$9/1M tokens médio

    return {
        'success': True,
        'questionnaire_text': questionnaire_text,
        'output_path': str(output_path),
        'metadata': {
            'num_quesitos': result.metadata.get('num_quesitos', 5),
            'palavras': result.metadata['palavras'],
            'caracteres': result.metadata['caracteres'],
            'tokens_total': total_tokens,
            'cost_estimate_usd': round(cost_estimate, 4)
        }
    }


def generate_complete_report(pdf_path: Path) -> dict:
    """
    Pipeline completo V3.3: PDF → Laudo + Quesitação

    Executa em sequência:
    1. Geração do laudo pericial completo (7 seções + sumário)
    2. Geração da quesitação estratégica (5-8 quesitos)
    3. Controle de qualidade

    Args:
        pdf_path: Caminho para o PDF do caso

    Returns:
        Dict com todos os resultados e metadados
    """
    print("\n" + "="*70)
    print("🦅 SISTEMA HÓRUS V3.3 - PIPELINE UNIFICADO COMPLETO")
    print("="*70)
    print(f"\n📂 Processando: {pdf_path.name}\n")

    # PARTE 1: Gerar Laudo Pericial
    print("┌" + "─"*68 + "┐")
    print("│ PARTE 1/2: LAUDO PERICIAL                                         │")
    print("└" + "─"*68 + "┘\n")

    result_laudo = generate_laudo_v3(pdf_path)

    if not result_laudo['success']:
        return {
            'success': False,
            'error': f"Erro na geração do laudo: {result_laudo.get('error')}",
            'laudo_result': result_laudo
        }

    print("\n✅ Laudo pericial gerado com sucesso!\n")

    # PARTE 2: Gerar Quesitação Estratégica
    print("┌" + "─"*68 + "┐")
    print("│ PARTE 2/2: QUESITAÇÃO ESTRATÉGICA                                 │")
    print("└" + "─"*68 + "┘\n")

    result_questionnaire = generate_questionnaire_from_laudo(
        laudo_text=result_laudo['laudo_text'],
        medical_data=result_laudo['medical_data'],
        nome_paciente=result_laudo['medical_data'].identificacao.nome or "PACIENTE"
    )

    if not result_questionnaire['success']:
        print(f"\n⚠️  Aviso: Quesitação não gerada - {result_questionnaire.get('error')}")
        print("   (Laudo pericial foi gerado com sucesso)\n")
        return {
            'success': True,  # Laudo foi gerado
            'partial': True,
            'laudo_result': result_laudo,
            'questionnaire_result': result_questionnaire
        }

    print("\n✅ Quesitação estratégica gerada com sucesso!\n")

    # Calcular custos totais
    total_cost = (
        result_laudo['metadata']['cost_estimate_usd'] +
        result_questionnaire['metadata']['cost_estimate_usd']
    )

    total_tokens = (
        result_laudo['metadata']['tokens_total'] +
        result_questionnaire['metadata']['tokens_total']
    )

    return {
        'success': True,
        'laudo_result': result_laudo,
        'questionnaire_result': result_questionnaire,
        'combined_metadata': {
            'paciente': result_laudo['medical_data'].identificacao.nome,
            'completeness': result_laudo['metadata']['completeness'],
            'eventos_cronologicos': result_laudo['metadata']['eventos_cronologicos'],
            'palavras_laudo': result_laudo['metadata']['palavras_total'],
            'palavras_quesitacao': result_questionnaire['metadata']['palavras'],
            'palavras_total': result_laudo['metadata']['palavras_total'] + result_questionnaire['metadata']['palavras'],
            'tokens_total': total_tokens,
            'cost_total_usd': round(total_cost, 4),
            'quality_score': result_laudo['metadata'].get('quality_score'),
            'quality_status': result_laudo['metadata'].get('quality_status'),
            'num_quesitos_formulados': result_questionnaire['metadata']['num_quesitos']
        }
    }


def export_to_docx(result: dict) -> dict:
    """
    Exporta laudos TXT para DOCX profissional.

    Args:
        result: Resultado do generate_complete_report()

    Returns:
        Dict com caminhos dos arquivos DOCX gerados
    """
    if not result['success']:
        return {'success': False, 'error': 'Laudo não foi gerado'}

    print("\n┌" + "─"*68 + "┐")
    print("│ PARTE 3/3: EXPORTAÇÃO DOCX (DESIGN PROFISSIONAL)                  │")
    print("└" + "─"*68 + "┘\n")

    laudo_res = result['laudo_result']
    quest_res = result['questionnaire_result']

    output_dir = Path("data/output")
    nome_paciente = result['combined_metadata']['paciente'].replace(' ', '_').replace('/', '_')
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    docx_paths = {}

    # 1. Exportar LAUDO.docx
    print("📝 Exportando laudo para DOCX...")
    try:
        laudo_formatter = LaudoDocxFormatter()
        laudo_docx_path = output_dir / f"LAUDO_{nome_paciente}_{timestamp}.docx"
        laudo_formatter.format_laudo(laudo_res['laudo_text'], laudo_docx_path)
        docx_paths['laudo'] = str(laudo_docx_path)
        print(f"   ✅ Laudo DOCX salvo: {laudo_docx_path.name}\n")
    except Exception as e:
        print(f"   ⚠️  Erro ao exportar laudo: {e}\n")
        docx_paths['laudo'] = None

    # 2. Exportar QUESITACAO.docx
    print("📝 Exportando quesitação para DOCX...")
    try:
        quest_formatter = QuesitacaoDocxFormatter()
        quest_docx_path = output_dir / f"QUESITACAO_{nome_paciente}_{timestamp}.docx"
        quest_formatter.format_quesitacao(quest_res['questionnaire_text'], quest_docx_path)
        docx_paths['quesitacao'] = str(quest_docx_path)
        print(f"   ✅ Quesitação DOCX salva: {quest_docx_path.name}\n")
    except Exception as e:
        print(f"   ⚠️  Erro ao exportar quesitação: {e}\n")
        docx_paths['quesitacao'] = None

    return {
        'success': True,
        'docx_paths': docx_paths
    }


def print_summary(result: dict, docx_result: dict = None):
    """Imprime sumário executivo dos resultados."""

    if not result['success']:
        print("="*70)
        print("❌ PROCESSAMENTO FALHOU")
        print("="*70 + "\n")
        print(f"Erro: {result.get('error', 'Erro desconhecido')}\n")
        return

    print("="*70)
    print("✅ PROCESSAMENTO COMPLETO CONCLUÍDO COM SUCESSO!")
    print("="*70 + "\n")

    meta = result['combined_metadata']
    laudo_res = result['laudo_result']
    quest_res = result['questionnaire_result']

    print("👤 PACIENTE:")
    print(f"   Nome: {meta['paciente']}")
    print(f"   Completude dos dados: {meta['completeness']}")
    print(f"   Eventos cronológicos: {meta['eventos_cronologicos']}\n")

    print("📊 ESTATÍSTICAS:")
    print(f"   Palavras do laudo: {meta['palavras_laudo']:,}")
    print(f"   Palavras da quesitação: {meta['palavras_quesitacao']:,}")
    print(f"   Palavras totais: {meta['palavras_total']:,}")
    print(f"   Tokens API usados: {meta['tokens_total']:,}")
    print(f"   Quesitos formulados: {meta['num_quesitos_formulados']}\n")

    print("💰 CUSTO:")
    print(f"   Laudo: ${laudo_res['metadata']['cost_estimate_usd']:.4f}")
    print(f"   Quesitação: ${quest_res['metadata']['cost_estimate_usd']:.4f}")
    print(f"   TOTAL: ${meta['cost_total_usd']:.4f}")
    print(f"   Orçamento disponível: $1.0000")
    print(f"   Margem restante: ${1.0 - meta['cost_total_usd']:.4f} ({(1.0 - meta['cost_total_usd']) * 100:.1f}%)\n")

    if meta.get('quality_score'):
        status_emoji = "✅" if meta['quality_score'] >= 85 else "⚠️"
        print(f"🎯 QUALIDADE: {status_emoji}")
        print(f"   Score: {meta['quality_score']}/100")
        print(f"   Status: {meta['quality_status']}\n")

    print("📄 ARQUIVOS GERADOS:")

    # Arquivos TXT
    print(f"   📝 TXT:")
    print(f"      • Laudo: {Path(laudo_res['output_path']).name}")
    print(f"      • Quesitação: {Path(quest_res['output_path']).name}")
    if laudo_res.get('qc_path'):
        print(f"      • QC Report: {Path(laudo_res['qc_path']).name}")

    # Arquivos DOCX (se gerados)
    if docx_result and docx_result.get('success'):
        print(f"\n   📄 DOCX (Design Profissional):")
        if docx_result['docx_paths'].get('laudo'):
            print(f"      • Laudo: {Path(docx_result['docx_paths']['laudo']).name}")
        if docx_result['docx_paths'].get('quesitacao'):
            print(f"      • Quesitação: {Path(docx_result['docx_paths']['quesitacao']).name}")

    print("\n" + "─"*70)
    print("\n💡 PRÓXIMOS PASSOS:\n")
    print("   1. Revisar laudo pericial")
    print("   2. Ajustar se necessário baseado no relatório QC")
    print("   3. Entregar quesitação ao advogado")
    print("   4. Assinar laudo digitalmente\n")

    # Preview do laudo (primeiras 30 linhas)
    print("📄 PREVIEW DO LAUDO (primeiras 30 linhas):")
    print("─"*70)
    lines = laudo_res['laudo_text'].split('\n')
    for line in lines[:30]:
        print(line)
    if len(lines) > 30:
        print("   ...")
        print(f"   [+ {len(lines) - 30} linhas]")
    print("─"*70 + "\n")


def main():
    """Processa PDFs da pasta input ou arquivo especificado."""

    INPUT_DIR = Path("data/input")

    # Processar argumentos
    args = sys.argv[1:]
    export_docx = '--docx' in args
    pdf_path = None

    # Remover flag --docx da lista de argumentos
    args = [arg for arg in args if arg != '--docx']

    # Verificar se PDF foi especificado
    if args:
        pdf_path = Path(args[0])
        if not pdf_path.exists():
            print(f"❌ Arquivo não encontrado: {pdf_path}")
            return
    else:
        # Buscar PDFs na pasta input
        pdfs = list(INPUT_DIR.glob("*.pdf"))

        if not pdfs:
            print("❌ Nenhum PDF encontrado em data/input/")
            print("\n💡 OPÇÕES:\n")
            print("   1. Coloque seus PDFs em:")
            print(f"      {INPUT_DIR.absolute()}\n")
            print("   2. Ou especifique o caminho:")
            print("      python3 generate_complete_report.py caminho/para/arquivo.pdf\n")
            print("\n   Adicione --docx para exportar em Word:")
            print("      python3 generate_complete_report.py --docx\n")
            return

        print(f"\n📂 Encontrados {len(pdfs)} PDF(s):\n")
        for i, pdf in enumerate(pdfs, 1):
            print(f"   {i}. {pdf.name}")

        print()
        pdf_path = pdfs[0]

    # Indicar modo de exportação
    if export_docx:
        print(f"📄 Modo: TXT + DOCX (Design Profissional)\n")
    else:
        print(f"📝 Modo: TXT (Padrão) - Use --docx para exportar Word\n")

    # Processar PDF
    result = generate_complete_report(pdf_path)

    # Exportar para DOCX se solicitado
    docx_result = None
    if export_docx and result['success']:
        docx_result = export_to_docx(result)

    # Exibir sumário
    print_summary(result, docx_result)


if __name__ == "__main__":
    main()
