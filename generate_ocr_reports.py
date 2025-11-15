#!/usr/bin/env python3
"""Script para gerar apenas relatórios de OCR sem processar laudo completo."""

import json
import os
import sys
from pathlib import Path
from datetime import datetime

# Configurar credenciais Google Vision
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = '/Users/trkia/.horus_secrets/horus-skills.json'

from utils.document_loader import DocumentLoader


def generate_ocr_report(pdf_path: Path, output_dir: Path):
    """Gera relatório de OCR para um PDF."""

    print(f"\n📄 Processando: {pdf_path.name}")
    print(f"   Tamanho: {pdf_path.stat().st_size / 1024 / 1024:.2f} MB")

    # Processar com OCR
    loader = DocumentLoader()
    doc = loader.load(pdf_path)

    # Estatísticas
    metadata = doc.metadata
    ocr_pages = metadata.get('ocr_pages', 0)
    ocr_cost = metadata.get('ocr_cost_usd', 0.0)
    ocr_provider = metadata.get('ocr_provider', 'N/A')
    confidence = metadata.get('confidence', 'N/A')
    languages = metadata.get('languages', [])
    char_count = len(doc.text)

    print(f"   ✅ OCR concluído!")
    print(f"   Páginas: {ocr_pages}")
    print(f"   Provider: {ocr_provider}")
    print(f"   Confidence: {confidence}")
    print(f"   Custo: ${ocr_cost:.4f} USD")
    print(f"   Caracteres: {char_count:,}")

    # Nome do arquivo de saída
    base_name = pdf_path.stem.upper().replace(' ', '_')
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"OCR_SUMMARY_{base_name}_{timestamp}.txt"

    # Gerar relatório
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('=' * 70 + '\n')
        f.write(f'RELATÓRIO DE OCR - {pdf_path.stem}\n')
        f.write('=' * 70 + '\n\n')
        f.write(f'Arquivo original: {pdf_path.name}\n')
        f.write(f'Data processamento: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}\n')
        f.write(f'Tamanho arquivo: {pdf_path.stat().st_size / 1024 / 1024:.2f} MB\n\n')

        f.write('ESTATÍSTICAS OCR:\n')
        f.write(f'  Páginas processadas: {ocr_pages}\n')
        f.write(f'  Provider: {ocr_provider}\n')
        f.write(f'  Confidence média: {confidence}\n')
        f.write(f'  Custo OCR: ${ocr_cost:.4f} USD\n')
        f.write(f'  Caracteres extraídos: {char_count:,}\n')
        f.write(f'  Idiomas detectados: {", ".join(languages) if languages else "N/A"}\n\n')

        # Campos de questionário
        if 'questionnaire_answers' in metadata:
            f.write('CAMPOS QUESTIONÁRIO IDENTIFICADOS:\n')
            for key, value in metadata['questionnaire_answers'].items():
                f.write(f'  • {key}: {value}\n')
            f.write('\n')

        if 'questionnaire_pages' in metadata:
            pages = metadata['questionnaire_pages']
            f.write(f'Páginas de questionário: {", ".join(map(str, pages))}\n\n')

        # Evidências médicas
        if 'medical_evidence' in metadata:
            f.write('EVIDÊNCIAS MÉDICAS EXTRAÍDAS:\n')
            ev = metadata['medical_evidence']

            if 'cids' in ev:
                f.write(f'  • CIDs encontrados: {", ".join(ev["cids"])}\n')

            if 'professionals' in ev:
                f.write(f'  • Profissionais: {len(ev["professionals"])} identificados\n')
                for i, prof in enumerate(ev['professionals'][:5], 1):  # Primeiros 5
                    f.write(f'    {i}. {prof}\n')
                if len(ev['professionals']) > 5:
                    f.write(f'    ... e mais {len(ev["professionals"]) - 5}\n')

            if 'dates' in ev:
                f.write(f'  • Datas: {len(ev["dates"])} encontradas\n')
                dates_sample = ev['dates'][:10]  # Primeiras 10
                f.write(f'    {", ".join(dates_sample)}\n')
                if len(ev['dates']) > 10:
                    f.write(f'    ... e mais {len(ev["dates"]) - 10}\n')

            if 'documents' in ev:
                f.write(f'  • Documentos: {len(ev["documents"])} identificados\n')

            f.write('\n')

        # Metadata completo
        f.write('=' * 70 + '\n')
        f.write('METADATA COMPLETO (JSON):\n')
        f.write('=' * 70 + '\n')
        f.write(json.dumps(metadata, indent=2, ensure_ascii=False))
        f.write('\n\n')

        # Texto extraído (preview)
        f.write('=' * 70 + '\n')
        f.write('TEXTO EXTRAÍDO (primeiros 8000 caracteres):\n')
        f.write('=' * 70 + '\n\n')
        f.write(doc.text[:8000])
        if len(doc.text) > 8000:
            f.write(f'\n\n... [+{len(doc.text) - 8000:,} caracteres restantes]')

    print(f"   📝 Relatório salvo: {output_file.name}")
    return output_file


def main():
    """Processa PDFs da pasta _doc_cases."""

    # Diretórios
    input_dir = Path("data/input/_doc_cases")
    output_dir = Path("data/output")
    output_dir.mkdir(parents=True, exist_ok=True)

    # PDFs a processar
    pdfs_to_process = [
        "Carlinete da Silva Oliveira.pdf",
        "Gledson Douglas Ferreira.pdf"
    ]

    print("=" * 70)
    print("GERADOR DE RELATÓRIOS OCR - Hórus V3.8")
    print("=" * 70)

    total_cost = 0.0
    total_pages = 0
    reports_generated = []

    for pdf_name in pdfs_to_process:
        pdf_path = input_dir / pdf_name

        if not pdf_path.exists():
            print(f"\n⚠️  PDF não encontrado: {pdf_name}")
            continue

        try:
            report_file = generate_ocr_report(pdf_path, output_dir)
            reports_generated.append(report_file)

            # Acumular estatísticas
            loader = DocumentLoader()
            doc = loader.load(pdf_path)
            total_cost += doc.metadata.get('ocr_cost_usd', 0.0)
            total_pages += doc.metadata.get('ocr_pages', 0)

        except Exception as e:
            print(f"\n❌ Erro ao processar {pdf_name}: {e}")
            import traceback
            traceback.print_exc()

    # Resumo final
    print("\n" + "=" * 70)
    print("RESUMO DO PROCESSAMENTO")
    print("=" * 70)
    print(f"PDFs processados: {len(reports_generated)}/{len(pdfs_to_process)}")
    print(f"Total de páginas: {total_pages}")
    print(f"Custo total OCR: ${total_cost:.4f} USD")
    print(f"\nRelatórios gerados:")
    for report in reports_generated:
        print(f"  • {report.name}")
    print("=" * 70)


if __name__ == "__main__":
    main()
