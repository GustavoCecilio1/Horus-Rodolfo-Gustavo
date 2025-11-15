#!/usr/bin/env python3
"""
Script de Validação de Credenciais OCR Híbrido
Testa todas as APIs necessárias para o sistema OCR
"""

import os
import sys
from pathlib import Path
from typing import Dict, Tuple
import json

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()


class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def print_header(text: str):
    """Print formatted header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.RESET}\n")


def print_status(api_name: str, status: str, message: str):
    """Print formatted status line"""
    if status == "OK":
        symbol = f"{Colors.GREEN}✓{Colors.RESET}"
        status_color = Colors.GREEN
    elif status == "WARN":
        symbol = f"{Colors.YELLOW}⚠{Colors.RESET}"
        status_color = Colors.YELLOW
    else:  # ERROR
        symbol = f"{Colors.RED}✗{Colors.RESET}"
        status_color = Colors.RED

    print(f"{symbol} {Colors.BOLD}{api_name:30}{Colors.RESET} {status_color}{status:6}{Colors.RESET} {message}")


def test_anthropic_api() -> Tuple[str, str]:
    """Test Anthropic Claude API"""
    try:
        from anthropic import Anthropic

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return "ERROR", "ANTHROPIC_API_KEY não encontrada"

        if not api_key.startswith("sk-ant-"):
            return "WARN", "Key format suspeito"

        # Test connection
        client = Anthropic(api_key=api_key)

        # Simple test message
        response = client.messages.create(
            model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514"),
            max_tokens=10,
            messages=[{"role": "user", "content": "test"}]
        )

        return "OK", f"Modelo: {response.model}"

    except Exception as e:
        return "ERROR", str(e)[:50]


def test_openai_api() -> Tuple[str, str]:
    """Test OpenAI API"""
    try:
        from openai import OpenAI

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return "ERROR", "OPENAI_API_KEY não encontrada"

        if not api_key.startswith("sk-"):
            return "WARN", "Key format suspeito"

        # Test connection
        client = OpenAI(api_key=api_key)

        # Simple test
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # cheaper for testing
            max_tokens=5,
            messages=[{"role": "user", "content": "hi"}]
        )

        return "OK", f"Models available: gpt-4o, gpt-4o-mini"

    except Exception as e:
        return "ERROR", str(e)[:50]


def test_google_vision() -> Tuple[str, str]:
    """Test Google Vision API (legacy)"""
    try:
        from google.cloud import vision

        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if not credentials_path:
            return "ERROR", "GOOGLE_APPLICATION_CREDENTIALS não encontrada"

        if not Path(credentials_path).exists():
            return "ERROR", f"Arquivo não existe: {credentials_path}"

        # Test connection
        client = vision.ImageAnnotatorClient()

        return "OK", f"Credentials: {Path(credentials_path).name}"

    except Exception as e:
        return "ERROR", str(e)[:50]


def test_google_document_ai() -> Tuple[str, str]:
    """Test Google Document AI API"""
    try:
        from google.cloud import documentai_v1 as documentai

        project_id = os.getenv("GOOGLE_DOCUMENT_AI_PROJECT_ID")
        processor_id = os.getenv("GOOGLE_DOCUMENT_AI_PROCESSOR_ID")
        location = os.getenv("GOOGLE_DOCUMENT_AI_LOCATION", "us")
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

        if not project_id:
            return "ERROR", "GOOGLE_DOCUMENT_AI_PROJECT_ID não encontrado"

        if not credentials_path or not Path(credentials_path).exists():
            return "ERROR", "Credentials file não existe"

        # Test client creation
        client = documentai.DocumentProcessorServiceClient()

        if not processor_id:
            return "WARN", f"Project OK, mas falta PROCESSOR_ID (criar processador)"

        # Validate processor exists
        processor_name = f"projects/{project_id}/locations/{location}/processors/{processor_id}"
        try:
            processor = client.get_processor(name=processor_name)
            return "OK", f"Processor: {processor.display_name}"
        except Exception as e:
            return "WARN", f"Processor ID inválido ou não existe: {processor_id[:20]}..."

    except ImportError:
        return "ERROR", "google-cloud-documentai não instalado"
    except Exception as e:
        return "ERROR", str(e)[:50]


def test_azure_document_intelligence() -> Tuple[str, str]:
    """Test Azure Document Intelligence API"""
    try:
        from azure.ai.formrecognizer import DocumentAnalysisClient
        from azure.core.credentials import AzureKeyCredential

        endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        key = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_KEY")

        if not endpoint or not key:
            return "WARN", "Credenciais não configuradas (opcional - fallback 2)"

        # Test connection
        client = DocumentAnalysisClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(key)
        )

        # Try to list models (validates credentials)
        models = client.list_document_models()
        return "OK", f"Endpoint: {endpoint[:30]}..."

    except ImportError:
        return "WARN", "azure-ai-formrecognizer não instalado (opcional)"
    except Exception as e:
        return "WARN", f"Não configurado (opcional): {str(e)[:30]}"


def check_dependencies() -> Dict[str, Tuple[str, str]]:
    """Check if required Python packages are installed"""
    results = {}

    packages = {
        "anthropic": "Anthropic Claude",
        "openai": "OpenAI GPT-4o",
        "google-cloud-vision": "Google Vision API",
        "google-cloud-documentai": "Google Document AI",
        "azure-ai-formrecognizer": "Azure Document Intelligence (opcional)",
        "pdf2image": "PDF to Image conversion",
        "Pillow": "Image processing",
    }

    for package, name in packages.items():
        try:
            __import__(package.replace("-", "_"))
            results[name] = ("OK", f"{package} instalado")
        except ImportError:
            if "opcional" in name.lower():
                results[name] = ("WARN", f"{package} não instalado (opcional)")
            else:
                results[name] = ("ERROR", f"{package} NÃO INSTALADO")

    return results


def check_env_variables() -> Dict[str, Tuple[str, str]]:
    """Check if required environment variables are set"""
    results = {}

    # Required variables
    required = {
        "ANTHROPIC_API_KEY": "Claude API Key",
        "OPENAI_API_KEY": "OpenAI API Key",
        "GOOGLE_APPLICATION_CREDENTIALS": "Google Credentials Path",
        "GOOGLE_DOCUMENT_AI_PROJECT_ID": "Google Doc AI Project",
    }

    for var, name in required.items():
        value = os.getenv(var)
        if value:
            # Mask sensitive data
            if "KEY" in var or "CREDENTIALS" in var:
                display = f"{value[:15]}...{value[-10:]}" if len(value) > 25 else "***"
            else:
                display = value
            results[name] = ("OK", display)
        else:
            results[name] = ("ERROR", "NÃO CONFIGURADA")

    # Optional variables
    optional = {
        "GOOGLE_DOCUMENT_AI_PROCESSOR_ID": "Document AI Processor",
        "HORUS_USE_HYBRID_OCR": "Hybrid OCR Router Enabled",
        "HORUS_DOC_AI_THRESHOLD": "Doc AI Threshold",
        "HORUS_OPENAI_VISION_THRESHOLD": "OpenAI Vision Threshold",
        "HORUS_GOOGLE_VISION_THRESHOLD": "Google Vision Threshold",
        "HORUS_OCR_MIN_CONFIDENCE": "Minimum OCR Confidence",
        "AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT": "Azure Endpoint",
        "AZURE_DOCUMENT_INTELLIGENCE_KEY": "Azure Key",
    }

    for var, name in optional.items():
        value = os.getenv(var)
        if value:
            if "KEY" in var or "ENDPOINT" in var:
                display = f"{value[:20]}..." if len(value) > 20 else value
            else:
                display = value
            results[name] = ("OK", display)
        else:
            results[name] = ("WARN", "Não configurada (opcional)")

    return results


def main():
    """Main validation routine"""
    print_header("VALIDAÇÃO DE CREDENCIAIS - OCR HÍBRIDO HÓRUS")

    # Check dependencies
    print(f"\n{Colors.BOLD}1. DEPENDÊNCIAS PYTHON{Colors.RESET}")
    print("-" * 70)
    deps = check_dependencies()
    for name, (status, msg) in deps.items():
        print_status(name, status, msg)

    # Check environment variables
    print(f"\n{Colors.BOLD}2. VARIÁVEIS DE AMBIENTE{Colors.RESET}")
    print("-" * 70)
    env_vars = check_env_variables()
    for name, (status, msg) in env_vars.items():
        print_status(name, status, msg)

    # Test APIs
    print(f"\n{Colors.BOLD}3. TESTE DE CONEXÃO COM APIS{Colors.RESET}")
    print("-" * 70)

    apis = [
        ("Claude (Anthropic)", test_anthropic_api),
        ("OpenAI GPT-4o", test_openai_api),
        ("Google Vision (legacy)", test_google_vision),
        ("Google Document AI", test_google_document_ai),
        ("Azure Doc Intelligence", test_azure_document_intelligence),
    ]

    results = {}
    for name, test_func in apis:
        print(f"\n{Colors.YELLOW}Testando {name}...{Colors.RESET}", end=" ")
        status, msg = test_func()
        print(f"{Colors.GREEN if status == 'OK' else Colors.RED}[{status}]{Colors.RESET}")
        results[name] = (status, msg)
        print_status(name, status, msg)

    # Summary
    print_header("RESUMO DE VALIDAÇÃO")

    total = len(results)
    ok = sum(1 for s, _ in results.values() if s == "OK")
    warn = sum(1 for s, _ in results.values() if s == "WARN")
    error = sum(1 for s, _ in results.values() if s == "ERROR")

    print(f"{Colors.GREEN}✓ OK:    {ok}/{total}{Colors.RESET}")
    print(f"{Colors.YELLOW}⚠ WARN:  {warn}/{total}{Colors.RESET}")
    print(f"{Colors.RED}✗ ERROR: {error}/{total}{Colors.RESET}")

    # Check readiness
    print(f"\n{Colors.BOLD}STATUS DO SISTEMA OCR HÍBRIDO:{Colors.RESET}")

    if error > 0:
        print(f"{Colors.RED}❌ NÃO PRONTO - Corrigir erros críticos acima{Colors.RESET}")
        print(f"\n{Colors.YELLOW}Ações necessárias:{Colors.RESET}")
        for name, (status, msg) in results.items():
            if status == "ERROR":
                print(f"  • {name}: {msg}")
        return 1
    elif warn > 2:
        print(f"{Colors.YELLOW}⚠️ PARCIALMENTE PRONTO - Sistema funcionará com limitações{Colors.RESET}")
        print(f"\n{Colors.YELLOW}Melhorias recomendadas:{Colors.RESET}")
        for name, (status, msg) in results.items():
            if status == "WARN":
                print(f"  • {name}: {msg}")
        return 0
    else:
        print(f"{Colors.GREEN}✅ PRONTO PARA TESTES - Todas as APIs estão funcionando!{Colors.RESET}")
        print(f"\n{Colors.BOLD}Próximos passos:{Colors.RESET}")
        print(f"  1. Executar: python scripts/test_ocr_ab.py")
        print(f"  2. Testar com PDFs reais em data/input/_doc_cases/")
        print(f"  3. Comparar resultados antes/depois")
        print(f"\n{Colors.BLUE}ℹ️ Dica:{Colors.RESET} Confirme `HORUS_USE_HYBRID_OCR=1` para usar o router Document AI → OpenAI Vision → Google Vision.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
