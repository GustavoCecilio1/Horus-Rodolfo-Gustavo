#!/usr/bin/env python3
"""
Script de teste do novo LaudoDocxFormatter (V3.7)

Testa refatoração modular com caso real.
"""
from pathlib import Path
from utils.docx_formatter import LaudoDocxFormatter

def test_formatter():
    """Testa novo formatter com laudo real."""

    # Arquivo de entrada (laudo TXT)
    laudo_txt = Path("data/output/LAUDO_JOSÉ_AUGUSTO_DOS_SANTOS_20251031_162638.txt")

    # Arquivo de saída (DOCX)
    output_docx = Path("data/output/TEST_JOSE_AUGUSTO_REFACTORED.docx")

    print("=" * 60)
    print("🧪 TESTE - NOVO LAUDODOCXFORMATTER V3.7")
    print("=" * 60)
    print(f"\n📄 Entrada: {laudo_txt.name}")
    print(f"📝 Saída: {output_docx.name}")

    # Ler laudo TXT
    if not laudo_txt.exists():
        print(f"\n❌ ERRO: Arquivo não encontrado: {laudo_txt}")
        return False

    with open(laudo_txt, 'r', encoding='utf-8') as f:
        laudo_text = f.read()

    print(f"\n✅ Laudo TXT lido ({len(laudo_text)} caracteres)")

    # Formatar DOCX
    print("\n🔄 Formatando DOCX com novo formatter...")
    try:
        formatter = LaudoDocxFormatter()
        formatter.format_laudo(laudo_text, output_docx)
        print(f"\n✅ DOCX gerado com sucesso!")
        print(f"📍 Localização: {output_docx.absolute()}")

        # Verificar tamanho do arquivo
        size_kb = output_docx.stat().st_size / 1024
        print(f"📊 Tamanho: {size_kb:.1f} KB")

        return True

    except Exception as e:
        print(f"\n❌ ERRO ao formatar DOCX:")
        print(f"   {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_formatter()

    print("\n" + "=" * 60)
    if success:
        print("✅ TESTE CONCLUÍDO COM SUCESSO!")
        print("=" * 60)
        exit(0)
    else:
        print("❌ TESTE FALHOU!")
        print("=" * 60)
        exit(1)
