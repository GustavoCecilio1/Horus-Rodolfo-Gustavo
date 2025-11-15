#!/usr/bin/env python3
"""
Teste comparativo: Google Document AI vs OpenAI Vision
Testa ambas as APIs em PDFs médicos reais
"""

import os
import sys
import time
from pathlib import Path
from typing import Dict, Any

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load .env
from dotenv import load_dotenv
load_dotenv()

def test_google_document_ai(pdf_path: str) -> Dict[str, Any]:
    """Testa Google Document AI em um PDF"""
    from google.cloud import documentai_v1 as documentai
    from pdf2image import convert_from_path
    import io

    print(f"   📄 Processando com Google Document AI...")
    start_time = time.time()

    try:
        project_id = os.getenv("GOOGLE_DOCUMENT_AI_PROJECT_ID")
        processor_id = os.getenv("GOOGLE_DOCUMENT_AI_PROCESSOR_ID")
        location = os.getenv("GOOGLE_DOCUMENT_AI_LOCATION", "us")

        # Create client
        client = documentai.DocumentProcessorServiceClient()
        processor_name = f"projects/{project_id}/locations/{location}/processors/{processor_id}"

        # Read PDF
        with open(pdf_path, "rb") as pdf_file:
            pdf_content = pdf_file.read()

        # Create request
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

        # Extract text
        text = document.text

        # Calculate metrics
        elapsed = time.time() - start_time
        pages = len(document.pages)
        confidence = sum(page.confidence for page in document.pages) / pages if pages > 0 else 0

        # Estimate cost (Document AI: $0.0015/page)
        cost = pages * 0.0015

        return {
            "success": True,
            "text": text,
            "pages": pages,
            "confidence": confidence,
            "time_seconds": elapsed,
            "cost_usd": cost,
            "char_count": len(text),
            "provider": "Google Document AI"
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "provider": "Google Document AI"
        }


def test_openai_vision(pdf_path: str) -> Dict[str, Any]:
    """Testa OpenAI Vision em um PDF"""
    from pdf2image import convert_from_path
    from openai import OpenAI
    import base64
    import io
    from PIL import Image

    print(f"   🤖 Processando com OpenAI GPT-4o Vision...")
    start_time = time.time()

    try:
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        # Convert PDF to images
        images = convert_from_path(pdf_path, dpi=200)
        pages = len(images)

        all_text = []
        total_tokens = 0

        for i, img in enumerate(images, 1):
            print(f"      Página {i}/{pages}...", end=" ")

            # Convert to base64
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            img_base64 = base64.b64encode(buffer.getvalue()).decode()

            # Call OpenAI Vision
            response = client.chat.completions.create(
                model="gpt-4o-2024-08-06",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Extraia TODO o texto desta imagem de documento médico. Transcreva fielmente incluindo: nomes, datas, diagnósticos, queixas, exames, questionários. Retorne apenas o texto extraído, sem comentários."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{img_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=2000
            )

            page_text = response.choices[0].message.content
            all_text.append(page_text)
            total_tokens += response.usage.total_tokens
            print(f"✓ ({response.usage.total_tokens} tokens)")

        # Combine all text
        text = "\n\n".join(all_text)

        # Calculate metrics
        elapsed = time.time() - start_time

        # Estimate cost (GPT-4o: ~$0.01/page baseado em 1000 tokens médio)
        cost = total_tokens * 0.000015  # $0.015 per 1K tokens (approximate)

        return {
            "success": True,
            "text": text,
            "pages": pages,
            "confidence": 0.85,  # Estimated
            "time_seconds": elapsed,
            "cost_usd": cost,
            "char_count": len(text),
            "tokens": total_tokens,
            "provider": "OpenAI GPT-4o Vision"
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "provider": "OpenAI GPT-4o Vision"
        }


def extract_key_fields(text: str) -> Dict[str, Any]:
    """Extrai campos-chave do texto para comparação"""
    import re

    fields = {
        "nome_encontrado": bool(re.search(r"[A-Z]{3,}\s+[A-Z]{3,}", text)),
        "cpf_encontrado": bool(re.search(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}", text)),
        "data_encontrada": bool(re.search(r"\d{2}/\d{2}/\d{4}", text)),
        "cid_encontrado": bool(re.search(r"CID[:\s-]*[A-Z]\d{2}", text, re.IGNORECASE)),
        "profissao_encontrada": bool(re.search(r"(profiss[aã]o|ocupação)[\s:]+\w+", text, re.IGNORECASE)),
    }

    # Count occurrences of medical terms
    medical_terms = ["dor", "fratura", "lesão", "sequela", "incapacidade", "tratamento"]
    fields["termos_medicos"] = sum(1 for term in medical_terms if term in text.lower())

    return fields


def print_comparison(pdf_name: str, result_docai: Dict, result_openai: Dict):
    """Imprime comparação formatada"""
    print("\n" + "=" * 80)
    print(f"COMPARAÇÃO: {pdf_name}")
    print("=" * 80)

    # Table header
    print(f"\n{'Métrica':<30} {'Document AI':>20} {'OpenAI Vision':>20}")
    print("-" * 80)

    # Success
    docai_ok = "✅ OK" if result_docai.get("success") else "❌ ERRO"
    openai_ok = "✅ OK" if result_openai.get("success") else "❌ ERRO"
    print(f"{'Status':<30} {docai_ok:>20} {openai_ok:>20}")

    if not result_docai.get("success") or not result_openai.get("success"):
        if not result_docai.get("success"):
            print(f"\n❌ Document AI erro: {result_docai.get('error')}")
        if not result_openai.get("success"):
            print(f"\n❌ OpenAI Vision erro: {result_openai.get('error')}")
        return

    # Metrics
    print(f"{'Páginas processadas':<30} {result_docai['pages']:>20} {result_openai['pages']:>20}")
    print(f"{'Tempo (segundos)':<30} {result_docai['time_seconds']:>19.1f}s {result_openai['time_seconds']:>19.1f}s")
    print(f"{'Custo (USD)':<30} ${result_docai['cost_usd']:>18.4f} ${result_openai['cost_usd']:>18.4f}")
    print(f"{'Caracteres extraídos':<30} {result_docai['char_count']:>20,} {result_openai['char_count']:>20,}")
    print(f"{'Confiança média':<30} {result_docai['confidence']:>19.1%} {result_openai['confidence']:>19.1%}")

    if 'tokens' in result_openai:
        print(f"{'Tokens (OpenAI)':<30} {'-':>20} {result_openai['tokens']:>20,}")

    # Extract fields
    print(f"\n{'Campo detectado':<30} {'Document AI':>20} {'OpenAI Vision':>20}")
    print("-" * 80)

    fields_docai = extract_key_fields(result_docai['text'])
    fields_openai = extract_key_fields(result_openai['text'])

    for key in fields_docai:
        val_docai = "✓" if fields_docai[key] else "✗"
        val_openai = "✓" if fields_openai[key] else "✗"

        if key == "termos_medicos":
            label = "Termos médicos (count)"
            val_docai = f"{fields_docai[key]}"
            val_openai = f"{fields_openai[key]}"
        else:
            label = key.replace("_", " ").title()

        print(f"{label:<30} {val_docai:>20} {val_openai:>20}")

    # Winner
    print("\n" + "-" * 80)

    # Score calculation
    score_docai = (
        fields_docai['nome_encontrado'] * 20 +
        fields_docai['cpf_encontrado'] * 20 +
        fields_docai['data_encontrada'] * 15 +
        fields_docai['cid_encontrado'] * 15 +
        fields_docai['profissao_encontrada'] * 10 +
        fields_docai['termos_medicos'] * 2
    )

    score_openai = (
        fields_openai['nome_encontrado'] * 20 +
        fields_openai['cpf_encontrado'] * 20 +
        fields_openai['data_encontrada'] * 15 +
        fields_openai['cid_encontrado'] * 15 +
        fields_openai['profissao_encontrada'] * 10 +
        fields_openai['termos_medicos'] * 2
    )

    print(f"{'Score de completude':<30} {score_docai:>20} {score_openai:>20}")

    if score_docai > score_openai:
        winner = "🏆 Google Document AI"
        delta = score_docai - score_openai
    elif score_openai > score_docai:
        winner = "🏆 OpenAI Vision"
        delta = score_openai - score_docai
    else:
        winner = "🤝 Empate"
        delta = 0

    print(f"\nVENCEDOR: {winner}" + (f" (+{delta} pontos)" if delta > 0 else ""))


def main():
    """Main test routine"""
    print("=" * 80)
    print("TESTE COMPARATIVO: GOOGLE DOCUMENT AI vs OPENAI VISION")
    print("=" * 80)

    # Test cases
    test_cases = [
        "data/input/_doc_cases/Teste_HRCA.pdf",
        "data/input/_doc_cases/pdf-a_haroldo .pdf"  # Note: há espaço antes de .pdf
    ]

    for pdf_path in test_cases:
        if not Path(pdf_path).exists():
            print(f"\n⚠️  PULANDO: {pdf_path} (não encontrado)")
            continue

        pdf_name = Path(pdf_path).name
        print(f"\n{'=' * 80}")
        print(f"TESTANDO: {pdf_name}")
        print(f"{'=' * 80}\n")

        # Test Document AI
        print("1. GOOGLE DOCUMENT AI:")
        result_docai = test_google_document_ai(pdf_path)

        # Test OpenAI Vision
        print("\n2. OPENAI VISION:")
        result_openai = test_openai_vision(pdf_path)

        # Print comparison
        print_comparison(pdf_name, result_docai, result_openai)

        # Save results
        output_dir = Path("data/output/ocr_comparison")
        output_dir.mkdir(exist_ok=True)

        if result_docai.get("success"):
            output_file = output_dir / f"{Path(pdf_name).stem}_document_ai.txt"
            output_file.write_text(result_docai['text'], encoding='utf-8')
            print(f"\n💾 Document AI texto salvo: {output_file}")

        if result_openai.get("success"):
            output_file = output_dir / f"{Path(pdf_name).stem}_openai_vision.txt"
            output_file.write_text(result_openai['text'], encoding='utf-8')
            print(f"💾 OpenAI Vision texto salvo: {output_file}")

    print("\n" + "=" * 80)
    print("TESTE COMPLETO!")
    print("=" * 80)


if __name__ == "__main__":
    main()
