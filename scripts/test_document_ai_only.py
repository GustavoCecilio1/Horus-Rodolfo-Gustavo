#!/usr/bin/env python3
"""
Teste APENAS Google Document AI
OpenAI Vision tem bloqueios éticos problemáticos para conteúdo médico
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any
import time

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load .env
from dotenv import load_dotenv
load_dotenv()

from google.cloud import documentai_v1 as documentai


def test_document_ai_pdf(pdf_path: str) -> Dict[str, Any]:
    """Testa Google Document AI em um PDF médico"""
    print(f"\n{'=' * 80}")
    print(f"TESTANDO: {Path(pdf_path).name}")
    print(f"{'=' * 80}\n")

    try:
        project_id = os.getenv("GOOGLE_DOCUMENT_AI_PROJECT_ID")
        processor_id = os.getenv("GOOGLE_DOCUMENT_AI_PROCESSOR_ID")
        location = os.getenv("GOOGLE_DOCUMENT_AI_LOCATION", "us")

        print(f"1. CONFIGURAÇÃO:")
        print(f"   Project ID: {project_id}")
        print(f"   Processor ID: {processor_id}")
        print(f"   Location: {location}\n")

        # Create client
        print(f"2. CRIANDO CLIENTE...")
        client = documentai.DocumentProcessorServiceClient()
        processor_name = f"projects/{project_id}/locations/{location}/processors/{processor_id}"
        print(f"   ✅ Cliente criado\n")

        # Read PDF
        print(f"3. LENDO PDF...")
        with open(pdf_path, "rb") as pdf_file:
            pdf_content = pdf_file.read()
        pdf_size_mb = len(pdf_content) / (1024 * 1024)
        print(f"   ✅ PDF lido: {pdf_size_mb:.2f} MB\n")

        # Create request
        print(f"4. PROCESSANDO COM DOCUMENT AI...")
        start_time = time.time()

        raw_document = documentai.RawDocument(
            content=pdf_content,
            mime_type="application/pdf"
        )

        request = documentai.ProcessRequest(
            name=processor_name,
            raw_document=raw_document
        )

        # Process document
        result = client.process_document(request=request)
        document = result.document

        elapsed = time.time() - start_time
        print(f"   ✅ Processado em {elapsed:.1f}s\n")

        # Extract info
        text = document.text
        pages = len(document.pages)
        cost = pages * 0.0015

        # Note: confidence per page não existe em OCR_PROCESSOR
        # Apenas em FORM_PARSER e outros tipos especializados

        print(f"5. RESULTADOS:")
        print(f"   Páginas: {pages}")
        print(f"   Caracteres: {len(text):,}")
        print(f"   Tempo: {elapsed:.1f}s")
        print(f"   Custo: ${cost:.4f}\n")

        # Extract key fields
        import re

        fields = {
            "nome": bool(re.search(r"[A-Z]{3,}\s+[A-Z]{3,}", text)),
            "cpf": bool(re.search(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}", text)),
            "data": bool(re.search(r"\d{2}/\d{2}/\d{4}", text)),
            "cid": bool(re.search(r"CID[:\s-]*[A-Z]\d{2}", text, re.IGNORECASE)),
        }

        print(f"6. CAMPOS DETECTADOS:")
        for key, found in fields.items():
            status = "✅" if found else "❌"
            print(f"   {status} {key.upper()}")

        # Save output
        output_dir = Path("data/output/ocr_comparison")
        output_dir.mkdir(exist_ok=True)

        output_file = output_dir / f"{Path(pdf_path).stem}_document_ai.txt"
        output_file.write_text(text, encoding='utf-8')
        print(f"\n💾 Texto salvo: {output_file}")

        # Show sample
        print(f"\n7. AMOSTRA DO TEXTO EXTRAÍDO (primeiras 500 caracteres):")
        print("-" * 80)
        print(text[:500])
        print("-" * 80)

        return {
            "success": True,
            "text": text,
            "pages": pages,
            "time_seconds": elapsed,
            "cost_usd": cost,
            "char_count": len(text),
            "fields": fields
        }

    except Exception as e:
        print(f"\n❌ ERRO: {type(e).__name__}")
        print(f"Mensagem: {str(e)}")

        import traceback
        print(f"\nTraceback completo:")
        traceback.print_exc()

        return {
            "success": False,
            "error": str(e)
        }


def main():
    """Main test routine"""
    print("=" * 80)
    print("TESTE GOOGLE DOCUMENT AI - DOCUMENTOS MÉDICOS")
    print("=" * 80)

    # Test cases
    test_cases = [
        "data/input/_doc_cases/pdf-a_haroldo .pdf",  # Menor (1.5MB, 5 páginas) ✅ OK
        # "data/input/_doc_cases/Teste_HRCA.pdf",    # Maior (9.8MB, 47 páginas) ❌ EXCEDE LIMITE 30 páginas
    ]

    print("\n⚠️  NOTA: PDF Teste_HRCA (47 páginas) excede limite de 30 páginas")
    print("    Será necessário batch processing para PDFs grandes")
    print("    Testando apenas pdf-a_haroldo (5 páginas)\n")

    results = []

    for pdf_path in test_cases:
        if not Path(pdf_path).exists():
            print(f"\n⚠️  PULANDO: {pdf_path} (não encontrado)\n")
            continue

        result = test_document_ai_pdf(pdf_path)
        results.append(result)

    # Summary
    print(f"\n{'=' * 80}")
    print("RESUMO FINAL")
    print("=" * 80)

    success_count = sum(1 for r in results if r.get("success"))
    total = len(results)

    print(f"\n✅ Sucesso: {success_count}/{total}")

    if success_count > 0:
        total_cost = sum(r.get("cost_usd", 0) for r in results if r.get("success"))
        total_pages = sum(r.get("pages", 0) for r in results if r.get("success"))

        print(f"📄 Total páginas: {total_pages}")
        print(f"💰 Custo total: ${total_cost:.4f}")

    print(f"\n🎯 CONCLUSÃO:")
    if success_count == total:
        print("✅ Google Document AI está TOTALMENTE FUNCIONAL!")
        print("✅ Pronto para implementar sistema OCR híbrido")
    else:
        print("❌ Há problemas a resolver antes de prosseguir")

    print("=" * 80)


if __name__ == "__main__":
    main()
