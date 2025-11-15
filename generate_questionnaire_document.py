#!/usr/bin/env python3
"""
GERADOR DE DOCUMENTO DE QUESITAÇÃO ESTRATÉGICA

Gera documento separado com 5 quesitos formulados estrategicamente
para o advogado do periciando usar contra o perito adversário.

USO:
    python3 generate_questionnaire_document.py

ENTRADA:
    Usa o último laudo gerado em data/output/

SAÍDA:
    data/output/QUESITACAO_[NOME]_[DATA].txt
"""

import sys
from pathlib import Path

# Importa agentes
from utils.questionnaire_generation import StrategicQuestionnaireGenerator
from utils.text_sanitization import resolve_profession


def find_latest_laudo() -> tuple[Path | None, str | None]:
    """
    Encontra o laudo mais recente em data/output/.

    Returns:
        Tupla (caminho_laudo, nome_paciente)
    """
    output_dir = Path("data/output")
    if not output_dir.exists():
        return None, None

    # Buscar laudos (arquivos LAUDO_*.txt)
    laudos = sorted(output_dir.glob("LAUDO_*.txt"), key=lambda p: p.stat().st_mtime, reverse=True)

    if not laudos:
        return None, None

    latest = laudos[0]

    # Extrair nome do paciente do arquivo
    # Formato: LAUDO_NOME_PACIENTE_20251019_144444.txt
    parts = latest.stem.split("_")
    if len(parts) >= 2:
        # Remover "LAUDO" e timestamp final
        nome_parts = parts[1:-2] if parts[-1].isdigit() and parts[-2].isdigit() else parts[1:]
        nome_paciente = " ".join(nome_parts)
    else:
        nome_paciente = "PACIENTE"

    return latest, nome_paciente


def extract_medical_data_from_laudo(laudo_text: str):
    """
    Extrai MedicalData básico do texto do laudo.

    NOTA: Esta é uma implementação simplificada.
    Em produção, seria melhor armazenar o MedicalData original.
    """
    from agents.claude_extractor_agent import MedicalData, PatientIdentification, AccidentInfo, MedicalDiagnosis

    # Extrair dados básicos do cabeçalho
    lines = laudo_text.split('\n')

    nome = None
    cpf = None
    profissao = None
    data_acidente = None

    for line in lines[:30]:  # Verificar primeiras 30 linhas
        if "INTERESSADO:" in line:
            nome = line.split("INTERESSADO:")[-1].strip()
        elif "CPF:" in line:
            cpf = line.split("CPF:")[-1].strip()
        elif "Profissão:" in line.lower():
            profissao = line.split(":")[-1].strip()
        elif "Data do Acidente:" in line:
            data_acidente = line.split(":")[-1].strip()

    profissao_resolvida = resolve_profession(profissao)

    # Criar MedicalData básico
    return MedicalData(
        identificacao=PatientIdentification(
            nome=nome or "PACIENTE",
            cpf=cpf or "",
            profissao=profissao_resolvida,
            idade_atual=None,
            idade_epoca_acidente=None
        ),
        acidente=AccidentInfo(
            data=data_acidente,
            tipo="",
            local="",
            circunstancias="",
            boletim_ocorrencia=""
        ),
        diagnostico=MedicalDiagnosis(
            cid_principal=None,
            cid_secundarios=[],
            descricao_diagnostico="",
            sequelas=[]
        ),
        cronologia=[],
        tratamentos=[],
        exames_complementares=[],
        limitacoes_funcionais=[],
        metadata={}
    )


def generate_questionnaire_document(laudo_path: Path) -> dict:
    """
    Gera documento de quesitação estratégica.

    Args:
        laudo_path: Caminho para o arquivo do laudo

    Returns:
        Dict com resultado da geração
    """
    print("\n" + "="*70)
    print("📋 GERADOR DE DOCUMENTO DE QUESITAÇÃO ESTRATÉGICA")
    print("="*70 + "\n")

    # Ler laudo
    print(f"📖 Lendo laudo: {laudo_path.name}")
    laudo_text = laudo_path.read_text(encoding='utf-8')
    print(f"   ✅ Laudo lido: {len(laudo_text):,} caracteres\n")

    # Extrair dados médicos básicos
    print("🧠 Extraindo dados do periciando...")
    medical_data = extract_medical_data_from_laudo(laudo_text)
    medical_data.identificacao.profissao = resolve_profession(medical_data.identificacao.profissao)
    print(f"   • Nome: {medical_data.identificacao.nome}")
    print(f"   • Profissão: {medical_data.identificacao.profissao}")
    print(f"   • Data acidente: {medical_data.acidente.data or 'Não especificada'}\n")

    print("🎯 Gerando quesitação estratégica (5 quesitos)...\n")

    generator = StrategicQuestionnaireGenerator()

    try:
        generated = generator.generate(
            medical_data=medical_data,
            laudo_text=laudo_text,
            laudo_path=laudo_path,
        )
    except RuntimeError as exc:
        print(f"   ❌ ERRO: {exc}")
        return {"success": False, "error": str(exc)}

    questionnaire_text = generated["text"]
    output_path = generated["output_path"]
    metadata = generated.get("metadata") or {}

    print("   ✅ Quesitação gerada!")

    palavras = metadata.get('palavras')
    if palavras is not None:
        print(f"   • Palavras: {palavras}")

    caracteres = metadata.get('caracteres')
    if caracteres is not None:
        print(f"   • Caracteres: {caracteres}")

    tokens_info = metadata.get('tokens') or {}
    if isinstance(tokens_info, dict) and tokens_info:
        print(
            "   • 📊 Tokens: {input_tokens} input + {output_tokens} output".format(
                input_tokens=tokens_info.get('input', 0),
                output_tokens=tokens_info.get('output', 0),
            )
        )

    print(f"   ✅ Documento salvo: {output_path}\n")

    total_tokens = metadata.get('tokens_total')
    if total_tokens is None and isinstance(tokens_info, dict):
        total_tokens = tokens_info.get('input', 0) + tokens_info.get('output', 0)

    cost_estimate = (total_tokens / 1_000_000) * 9 if total_tokens is not None else None

    return {
        'success': True,
        'questionnaire_text': questionnaire_text,
        'output_path': str(output_path),
        'medical_data': medical_data,
        'metadata': {
            'palavras': metadata.get('palavras'),
            'caracteres': metadata.get('caracteres'),
            'tokens_total': total_tokens,
            'cost_estimate_usd': round(cost_estimate, 4) if cost_estimate is not None else None
        }
    }


def main():
    """Processa laudo mais recente e gera quesitação."""

    # Encontrar laudo mais recente
    laudo_path, nome_paciente = find_latest_laudo()

    if not laudo_path:
        print("❌ Nenhum laudo encontrado em data/output/")
        print("\n💡 Primeiro gere um laudo usando:")
        print("   python3 generate_laudo_v3.py")
        return

    print(f"\n🎯 Laudo encontrado: {laudo_path.name}")
    print(f"   Paciente: {nome_paciente}\n")

    # Gerar documento de quesitação
    result = generate_questionnaire_document(laudo_path)

    if result['success']:
        print("="*70)
        print("✅ QUESITAÇÃO GERADA COM SUCESSO!")
        print("="*70 + "\n")

        print("📊 RESUMO:")
        print(f"   • Paciente: {result['medical_data'].identificacao.nome}")
        print(f"   • Palavras: {result['metadata']['palavras']}")
        print(f"   • Tokens: {result['metadata']['tokens_total']}")
        print(f"   • 💰 Custo estimado: ${result['metadata']['cost_estimate_usd']:.4f}")

        print(f"\n📄 ARQUIVO GERADO:")
        print(f"   {result['output_path']}")

        print("\n📄 PREVIEW DO DOCUMENTO:")
        print("─"*70)
        lines = result['questionnaire_text'].split('\n')
        for line in lines[:50]:  # Mostrar primeiras 50 linhas
            print(line)
        if len(lines) > 50:
            print("...")
        print("─"*70)

        print(f"\n💡 Documento completo disponível em:\n   {result['output_path']}\n")

        print("📋 USO DO DOCUMENTO:")
        print("   1. Abrir arquivo .txt gerado")
        print("   2. Copiar os 5 quesitos")
        print("   3. Colar na petição judicial do advogado")
        print("   4. Quesitos foram formulados para FORÇAR respostas favoráveis\n")

    else:
        print(f"❌ ERRO: {result.get('error', 'Erro desconhecido')}")


if __name__ == "__main__":
    main()
