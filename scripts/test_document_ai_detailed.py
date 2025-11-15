#!/usr/bin/env python3
"""
Teste detalhado do Google Document AI
Mostra erro completo para diagnóstico
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load .env
from dotenv import load_dotenv
load_dotenv()

def test_document_ai_detailed():
    """Teste detalhado com todos os erros"""
    print("=" * 70)
    print("TESTE DETALHADO - GOOGLE DOCUMENT AI")
    print("=" * 70)

    # 1. Check env variables
    print("\n1. VARIÁVEIS DE AMBIENTE:")
    project_id = os.getenv("GOOGLE_DOCUMENT_AI_PROJECT_ID")
    processor_id = os.getenv("GOOGLE_DOCUMENT_AI_PROCESSOR_ID")
    location = os.getenv("GOOGLE_DOCUMENT_AI_LOCATION", "us")
    credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    print(f"   Project ID: {project_id}")
    print(f"   Processor ID: {processor_id}")
    print(f"   Location: {location}")
    print(f"   Credentials: {credentials_path}")

    if not all([project_id, processor_id, credentials_path]):
        print("\n❌ FALTAM VARIÁVEIS DE AMBIENTE")
        return

    # 2. Check credentials file
    print(f"\n2. ARQUIVO DE CREDENCIAIS:")
    if Path(credentials_path).exists():
        print(f"   ✅ Arquivo existe: {credentials_path}")
    else:
        print(f"   ❌ Arquivo NÃO existe: {credentials_path}")
        return

    # 3. Try to import library
    print(f"\n3. BIBLIOTECA:")
    try:
        from google.cloud import documentai_v1 as documentai
        print(f"   ✅ google-cloud-documentai importado com sucesso")
    except ImportError as e:
        print(f"   ❌ Erro ao importar: {e}")
        return

    # 4. Try to create client
    print(f"\n4. CLIENTE:")
    try:
        client = documentai.DocumentProcessorServiceClient()
        print(f"   ✅ Cliente criado com sucesso")
    except Exception as e:
        print(f"   ❌ Erro ao criar cliente: {e}")
        return

    # 5. Try to get processor
    print(f"\n5. VALIDAR PROCESSOR:")
    processor_name = f"projects/{project_id}/locations/{location}/processors/{processor_id}"
    print(f"   Nome completo: {processor_name}")

    try:
        print(f"   Tentando obter processor...")
        processor = client.get_processor(name=processor_name)
        print(f"   ✅ SUCESSO!")
        print(f"   Display Name: {processor.display_name}")
        print(f"   Type: {processor.type_}")
        print(f"   State: {processor.state}")

    except Exception as e:
        print(f"   ❌ ERRO: {type(e).__name__}")
        print(f"   Mensagem: {str(e)}")

        # Check if it's a permission error
        if "403" in str(e) or "Permission" in str(e):
            print(f"\n   🔍 DIAGNÓSTICO: Problema de permissão IAM")
            print(f"   Solução:")
            print(f"   1. Acesse: https://console.cloud.google.com/iam-admin/iam?project={project_id}")
            print(f"   2. Encontre service account: vision-api-service@{project_id}.iam.gserviceaccount.com")
            print(f"   3. Adicione role: Document AI API User (roles/documentai.apiUser)")

        elif "404" in str(e) or "not found" in str(e).lower():
            print(f"\n   🔍 DIAGNÓSTICO: Processor não existe")
            print(f"   Solução:")
            print(f"   1. Acesse: https://console.cloud.google.com/ai/document-ai?project={project_id}")
            print(f"   2. Crie um OCR Processor")
            print(f"   3. Copie o PROCESSOR_ID e atualize .env")

        else:
            print(f"\n   🔍 DIAGNÓSTICO: Erro desconhecido")
            print(f"   Detalhes completos:")
            import traceback
            traceback.print_exc()

    print("\n" + "=" * 70)

if __name__ == "__main__":
    test_document_ai_detailed()
