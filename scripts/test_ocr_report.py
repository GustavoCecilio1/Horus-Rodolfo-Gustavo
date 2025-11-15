#!/usr/bin/env python3
"""
Script de Teste OCR - Relatório Detalhado
Extrai dados estruturados + transcrição completa usando OpenAI Vision
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import json

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
from pdf2image import convert_from_path
import base64
from io import BytesIO


def pdf_to_images(pdf_path: str, max_pages: int = None) -> List[bytes]:
    """Convert PDF pages to images"""
    print(f"📄 Convertendo PDF em imagens...")

    images = convert_from_path(pdf_path, dpi=200)

    if max_pages:
        images = images[:max_pages]

    image_bytes_list = []
    for i, img in enumerate(images):
        print(f"  └─ Página {i+1}/{len(images)}")
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        image_bytes_list.append(buffered.getvalue())

    return image_bytes_list


def extract_with_openai_vision(pdf_path: str, max_pages: int = None) -> Dict:
    """Extract structured data + full transcription using OpenAI Vision"""

    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    # Convert PDF to images
    images = pdf_to_images(pdf_path, max_pages)

    print(f"\n🧠 Processando com OpenAI GPT-4o Vision ({len(images)} páginas)...")

    # Prepare messages with all images
    messages = [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": """Você é um especialista em OCR de documentos médicos brasileiros.

Analise TODAS as páginas deste processo judicial/médico e extraia:

1. DADOS ESTRUTURADOS (retorne JSON):
{
  "nome_paciente": "nome completo encontrado",
  "data_acidente": "data do acidente/evento (formato DD/MM/AAAA)",
  "cid": "código CID (ex: M54.5)",
  "profissao": "profissão/ocupação do paciente",
  "documentos_avaliados": ["lista de documentos encontrados"],
  "principais_queixas": ["lista de queixas/sintomas"],
  "sequelas": ["lista de sequelas/limitações permanentes"]
}

2. TRANSCRIÇÃO COMPLETA POR TIPO:
   - Questionários: texto completo
   - Relatórios manuscritos: transcrever tudo (mesmo ilegível, tente inferir)
   - Laudos médicos: texto completo
   - Documentos médicos: exames, receitas, atestados

INSTRUÇÕES:
- Se dado não encontrado: use "NÃO IDENTIFICADO"
- Manuscrito ilegível: transcreva o que conseguir + marque [ILEGÍVEL]
- CID: procure por "CID", "M##.#", "G##.#", etc
- Data acidente: procure "acidente", "trauma", "evento", "lesão em"
- Profissão: procure "profissão", "ocupação", "trabalha como"
- Sequelas: procure "sequelas", "limitação", "incapacidade"

Retorne em formato JSON válido com estrutura:
{
  "dados_estruturados": {...},
  "transcricao_completa": {
    "questionarios": "...",
    "relatorios_manuscritos": "...",
    "laudos_medicos": "...",
    "documentos_medicos": "..."
  }
}"""
                }
            ]
        }
    ]

    # Add all images
    for i, img_bytes in enumerate(images):
        base64_image = base64.b64encode(img_bytes).decode('utf-8')
        messages[0]["content"].append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/png;base64,{base64_image}",
                "detail": "high"  # High detail for better OCR
            }
        })

    # Call OpenAI
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=4096,
            temperature=0.2
        )

        result_text = response.choices[0].message.content

        # Try to parse JSON
        # Remove markdown code blocks if present
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()

        result = json.loads(result_text)

        # Add metadata
        result["metadata"] = {
            "provider": "openai_gpt4o_vision",
            "model": response.model,
            "tokens_used": response.usage.total_tokens,
            "cost_usd": response.usage.total_tokens * 0.00001,  # Aproximado
            "pages_processed": len(images)
        }

        print(f"  ✅ Processado com sucesso ({response.usage.total_tokens} tokens)")

        return result

    except json.JSONDecodeError as e:
        print(f"  ⚠️ Erro ao parsear JSON: {e}")
        print(f"  Resposta raw: {result_text[:200]}...")
        return {
            "error": "JSON parse error",
            "raw_response": result_text,
            "metadata": {"provider": "openai_gpt4o_vision"}
        }
    except Exception as e:
        print(f"  ❌ Erro: {e}")
        return {
            "error": str(e),
            "metadata": {"provider": "openai_gpt4o_vision"}
        }


def generate_report(data: Dict, pdf_name: str, output_path: Path) -> str:
    """Generate formatted TXT report"""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_lines = []

    # Header
    report_lines.append("=" * 80)
    report_lines.append("RELATÓRIO DE EXTRAÇÃO OCR - HÓRUS V4.0")
    report_lines.append("=" * 80)
    report_lines.append(f"Arquivo: {pdf_name}")
    report_lines.append(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    report_lines.append(f"Provider: {data.get('metadata', {}).get('provider', 'N/A')}")
    report_lines.append(f"Páginas: {data.get('metadata', {}).get('pages_processed', 'N/A')}")
    report_lines.append("=" * 80)

    # Dados estruturados
    report_lines.append("\n" + "=" * 80)
    report_lines.append("SEÇÃO 1: DADOS ESTRUTURADOS EXTRAÍDOS")
    report_lines.append("=" * 80)

    if "dados_estruturados" in data:
        dados = data["dados_estruturados"]

        report_lines.append(f"\n📋 IDENTIFICAÇÃO:")
        report_lines.append(f"   Nome: {dados.get('nome_paciente', 'NÃO IDENTIFICADO')}")
        report_lines.append(f"   Profissão: {dados.get('profissao', 'NÃO IDENTIFICADO')}")

        report_lines.append(f"\n📅 EVENTO:")
        report_lines.append(f"   Data do Acidente: {dados.get('data_acidente', 'NÃO IDENTIFICADO')}")
        report_lines.append(f"   CID: {dados.get('cid', 'NÃO IDENTIFICADO')}")

        report_lines.append(f"\n📄 DOCUMENTOS AVALIADOS:")
        docs = dados.get('documentos_avaliados', [])
        if docs:
            for doc in docs:
                report_lines.append(f"   • {doc}")
        else:
            report_lines.append("   • Nenhum documento específico identificado")

        report_lines.append(f"\n🩺 PRINCIPAIS QUEIXAS:")
        queixas = dados.get('principais_queixas', [])
        if queixas:
            for queixa in queixas:
                report_lines.append(f"   • {queixa}")
        else:
            report_lines.append("   • Nenhuma queixa específica identificada")

        report_lines.append(f"\n⚠️ SEQUELAS IDENTIFICADAS:")
        sequelas = dados.get('sequelas', [])
        if sequelas:
            for sequela in sequelas:
                report_lines.append(f"   • {sequela}")
        else:
            report_lines.append("   • Nenhuma sequela específica identificada")
    else:
        report_lines.append("\n⚠️ Dados estruturados não extraídos (erro no processamento)")

    # Transcrição completa
    report_lines.append("\n\n" + "=" * 80)
    report_lines.append("SEÇÃO 2: TRANSCRIÇÃO COMPLETA DOS DOCUMENTOS")
    report_lines.append("=" * 80)

    if "transcricao_completa" in data:
        transcricao = data["transcricao_completa"]

        # Questionários
        report_lines.append("\n" + "-" * 80)
        report_lines.append("2.1 QUESTIONÁRIOS")
        report_lines.append("-" * 80)
        report_lines.append(transcricao.get('questionarios', 'Nenhum questionário identificado'))

        # Relatórios manuscritos
        report_lines.append("\n" + "-" * 80)
        report_lines.append("2.2 RELATÓRIOS MANUSCRITOS")
        report_lines.append("-" * 80)
        report_lines.append(transcricao.get('relatorios_manuscritos', 'Nenhum relatório manuscrito identificado'))

        # Laudos médicos
        report_lines.append("\n" + "-" * 80)
        report_lines.append("2.3 LAUDOS MÉDICOS")
        report_lines.append("-" * 80)
        report_lines.append(transcricao.get('laudos_medicos', 'Nenhum laudo médico identificado'))

        # Documentos médicos
        report_lines.append("\n" + "-" * 80)
        report_lines.append("2.4 DOCUMENTOS MÉDICOS (Exames, Receitas, Atestados)")
        report_lines.append("-" * 80)
        report_lines.append(transcricao.get('documentos_medicos', 'Nenhum documento médico adicional identificado'))
    else:
        report_lines.append("\n⚠️ Transcrição completa não disponível (erro no processamento)")

    # Metadata
    report_lines.append("\n\n" + "=" * 80)
    report_lines.append("SEÇÃO 3: METADADOS DO PROCESSAMENTO")
    report_lines.append("=" * 80)

    if "metadata" in data:
        meta = data["metadata"]
        report_lines.append(f"\nProvider: {meta.get('provider', 'N/A')}")
        report_lines.append(f"Modelo: {meta.get('model', 'N/A')}")
        report_lines.append(f"Tokens utilizados: {meta.get('tokens_used', 'N/A')}")
        report_lines.append(f"Custo estimado: ${meta.get('cost_usd', 0):.4f} USD")
        report_lines.append(f"Páginas processadas: {meta.get('pages_processed', 'N/A')}")

    # Error info if any
    if "error" in data:
        report_lines.append("\n\n" + "=" * 80)
        report_lines.append("⚠️ ERROS/AVISOS")
        report_lines.append("=" * 80)
        report_lines.append(f"\nErro: {data['error']}")
        if "raw_response" in data:
            report_lines.append(f"\nResposta raw (primeiros 500 chars):")
            report_lines.append(data['raw_response'][:500])

    # Footer
    report_lines.append("\n" + "=" * 80)
    report_lines.append("FIM DO RELATÓRIO")
    report_lines.append("=" * 80)

    # Write to file
    report_text = "\n".join(report_lines)

    filename = f"OCR_REPORT_{Path(pdf_name).stem}_{timestamp}.txt"
    output_file = output_path / filename

    output_file.write_text(report_text, encoding='utf-8')

    return str(output_file)


def main():
    """Main test routine"""

    print("=" * 80)
    print("🔍 TESTE DE OCR - RELATÓRIO DETALHADO")
    print("=" * 80)

    # Check OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ ERRO: OPENAI_API_KEY não encontrada no .env")
        sys.exit(1)

    # Get PDF path from user
    input_dir = Path("data/input/_doc_cases")

    print(f"\n📁 PDFs disponíveis em {input_dir}:")
    pdfs = list(input_dir.glob("*.pdf"))

    if not pdfs:
        print("❌ Nenhum PDF encontrado em data/input/_doc_cases/")
        sys.exit(1)

    for i, pdf in enumerate(pdfs, 1):
        print(f"  {i}. {pdf.name}")

    # Select PDF
    try:
        choice = input(f"\nEscolha o PDF (1-{len(pdfs)}) ou pressione Enter para o primeiro: ").strip()
        if not choice:
            choice = "1"
        pdf_path = pdfs[int(choice) - 1]
    except (ValueError, IndexError):
        print("❌ Escolha inválida")
        sys.exit(1)

    # Ask for max pages
    try:
        max_pages_input = input("\nLimitar a quantas páginas? (Enter = todas): ").strip()
        max_pages = int(max_pages_input) if max_pages_input else None
    except ValueError:
        max_pages = None

    print(f"\n📄 Processando: {pdf_path.name}")
    if max_pages:
        print(f"   Limite: {max_pages} páginas")

    # Extract with OpenAI
    result = extract_with_openai_vision(str(pdf_path), max_pages)

    # Generate report
    output_dir = Path("data/output")
    output_dir.mkdir(exist_ok=True, parents=True)

    print(f"\n📝 Gerando relatório...")
    report_file = generate_report(result, pdf_path.name, output_dir)

    print(f"\n✅ CONCLUÍDO!")
    print(f"📄 Relatório salvo em: {report_file}")

    # Show summary
    if "dados_estruturados" in result:
        dados = result["dados_estruturados"]
        print(f"\n📋 RESUMO RÁPIDO:")
        print(f"   Nome: {dados.get('nome_paciente', 'N/A')}")
        print(f"   CID: {dados.get('cid', 'N/A')}")
        print(f"   Profissão: {dados.get('profissao', 'N/A')}")
        print(f"   Sequelas: {len(dados.get('sequelas', []))} identificadas")


if __name__ == "__main__":
    main()
