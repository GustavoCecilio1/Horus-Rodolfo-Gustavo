"""
Configuração de Fixtures para Pytest - HÓRUS

Fixtures compartilhadas entre todos os testes.
"""

import sys
from pathlib import Path
import pytest

# Adiciona raiz do projeto ao PYTHONPATH
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================================
# FIXTURES DE CAMINHOS
# ============================================================================

@pytest.fixture
def project_root() -> Path:
    """Retorna caminho raiz do projeto."""
    return PROJECT_ROOT


@pytest.fixture
def data_dir(project_root) -> Path:
    """Retorna diretório data/."""
    return project_root / "data"


@pytest.fixture
def input_dir(data_dir) -> Path:
    """Retorna diretório data/input/."""
    return data_dir / "input"


@pytest.fixture
def output_dir(data_dir) -> Path:
    """Retorna diretório data/output/."""
    return data_dir / "output"


@pytest.fixture
def laudos_path() -> Path:
    """Retorna caminho para PDFs de teste (fora do repo)."""
    return Path("/Users/trkia/Desktop/super_agentes_claude/Laudos modelo")


@pytest.fixture
def pdf_path(laudos_path: Path) -> Path:
    """Retorna um PDF disponível ou pula testes se não houver."""

    pdfs = list(laudos_path.glob("*.pdf"))
    if not pdfs:
        pytest.skip(f"Nenhum PDF encontrado em {laudos_path}")
    return pdfs[0]


# ============================================================================
# FIXTURES DE AGENTES
# ============================================================================

@pytest.fixture
def text_analyzer_agent():
    """Retorna instância do TextAnalyzerAgent."""
    from agents.text_analyzer_agent import TextAnalyzerAgent
    return TextAnalyzerAgent()


# ============================================================================
# FIXTURES DE DADOS DE TESTE
# ============================================================================

@pytest.fixture
def sample_medical_text() -> str:
    """Retorna texto médico de exemplo para testes."""
    return """
    Paciente ANTONIO LIMA DE SOUSA, 40 anos,
    profissão lavrador, sofreu acidente em 12/03/2020.
    Apresenta sequelas compatíveis com lesão traumática.
    """


@pytest.fixture
def sample_empty_text() -> str:
    """Retorna texto vazio para testes de erro."""
    return ""


# ============================================================================
# CONFIGURAÇÃO DE MARKERS
# ============================================================================

def pytest_configure(config):
    """Configura pytest com markers customizados."""
    config.addinivalue_line(
        "markers", "integration: marca teste como integração"
    )
    config.addinivalue_line(
        "markers", "unit: marca teste como unitário"
    )
    config.addinivalue_line(
        "markers", "slow: marca teste como lento (>5s)"
    )
    config.addinivalue_line(
        "markers", "pdf: marca teste que usa PDFs reais"
    )
    config.addinivalue_line(
        "markers", "api: marca teste que usa API externa"
    )

