"""
PIPELINE HÓRUS V3.8 - CONFIGURAÇÃO CENTRAL E REGISTRY DE AGENTES

Última atualização: 05/11/2025
Responsáveis: Rodolfo, Claude Code

HISTÓRICO DE MUDANÇAS:
- 05/11/2025: Refatoramento modular (1.346 → ~950 linhas) - Rodolfo + Claude Code
- 01/11/2025: Adicionado RefinementAgent (V3.8) - Claude Code
- 02/11/2025: OCR Google Vision forçado por padrão - Rodolfo
- 29/10/2025: Correções V3.6 (History, Physical, Conclusion) - Rodolfo

PROPÓSITO:
Este arquivo serve como "fonte da verdade" para o pipeline Hórus.
Centraliza configurações, registro de agentes e metadata para facilitar:
- Rastreabilidade de mudanças
- Colaboração multi-dev
- Validação de integridade
- Documentação autogerada
"""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Type, Optional, Any

# ============================================================================
# METADATA DO PIPELINE
# ============================================================================

PIPELINE_VERSION = "3.8.0"
PIPELINE_LAST_UPDATE = datetime(2025, 11, 5)
PIPELINE_AUTHORS = ["Rodolfo", "Claude Code"]
PIPELINE_DESCRIPTION = "Pipeline híbrido Claude API + Templates para geração de laudos periciais"

# ============================================================================
# PATHS
# ============================================================================

INPUT_DIR = Path("data/input/_doc_cases")
OUTPUT_DIR = Path("data/output")

# ============================================================================
# AGENT REGISTRY (FONTE DA VERDADE)
# ============================================================================

@dataclass
class AgentConfig:
    """
    Configuração de um agente do pipeline.

    Attributes:
        name: Nome identificador único
        agent_class: Nome da classe (importável)
        module: Módulo Python onde está a classe
        stage: Etapa no pipeline (1-extraction, 2-sections, etc)
        enabled: Se o agente está ativo
        required: Se é obrigatório para o laudo
        fallback: Estratégia de fallback se falhar
        version: Versão do agente
        last_update: Data da última modificação
        notes: Observações técnicas
        execution_type: "api" (Claude) ou "template" (estático)
    """
    name: str
    agent_class: str
    module: str
    stage: str
    enabled: bool = True
    required: bool = True
    fallback: Optional[str] = None
    version: str = "1.0"
    last_update: str = ""
    notes: str = ""
    execution_type: str = "template"  # "api" ou "template"


# ============================================================================
# AGENTES REGISTRADOS (ORDEM DE EXECUÇÃO)
# ============================================================================

REGISTERED_AGENTS = [
    # ========== ETAPA 1: EXTRAÇÃO ==========
    AgentConfig(
        name="ClaudeExtractor",
        agent_class="ClaudeExtractorAgent",
        module="agents.claude_extractor_agent",
        stage="1-extraction",
        enabled=True,
        required=True,
        execution_type="api",
        version="3.2",
        last_update="02/11/2025",
        notes="Extração estruturada + validação CID automática. OCR Google Vision forçado."
    ),

    # ========== ETAPA 2: SEÇÕES DO LAUDO ==========
    AgentConfig(
        name="Introduction",
        agent_class="IntroductionAgent",
        module="agents.introduction_agent",
        stage="2-sections",
        enabled=True,
        required=True,
        execution_type="template",
        version="1.0",
        last_update="29/10/2025",
        notes="Template estático. Gera identificação do periciando."
    ),

    AgentConfig(
        name="Methodology",
        agent_class="MethodologyAgent",
        module="agents.methodology_agent",
        stage="2-sections",
        enabled=True,
        required=True,
        execution_type="template",
        version="2.1",
        last_update="29/10/2025",
        notes="Template com sub-bullets ○ (padrão Ártemis)"
    ),

    AgentConfig(
        name="History",
        agent_class="HistoryAgentV35",
        module="agents.history_agent_v3_5",
        stage="2-sections",
        enabled=True,
        required=True,
        execution_type="template",
        version="3.5.1",
        last_update="04/11/2025",
        notes="Refatorado modular (agents/history/). Narrativa 5-6 parágrafos pro-periciando."
    ),

    AgentConfig(
        name="PhysicalExam",
        agent_class="PhysicalExamAgent",
        module="agents.physical_exam_agent",
        stage="2-sections",
        enabled=True,
        required=True,
        fallback="placeholder",
        execution_type="api",
        version="3.6",
        last_update="29/10/2025",
        notes="Claude API. Força muscular 0-5 (NUNCA Romano III/V). Bullets ● sem hierarquia."
    ),

    AgentConfig(
        name="TechnicalDiscussion",
        agent_class="TechnicalDiscussionAgentV2",
        module="agents.technical_discussion_agent_v2",
        stage="2-sections",
        enabled=True,
        required=True,
        fallback="template",
        execution_type="api",
        version="2.0",
        last_update="29/10/2025",
        notes="Claude API pró-periciando. 2-4 parágrafos SEM SUBTÍTULOS."
    ),

    AgentConfig(
        name="Questionnaire",
        agent_class="QuestionnaireAgent",
        module="agents.questionnaire_agent",
        stage="2-sections",
        enabled=True,
        required=False,
        execution_type="api",
        version="1.0",
        last_update="29/10/2025",
        notes="Claude API. Quesitos CNJ estratégicos pró-periciando."
    ),

    AgentConfig(
        name="Conclusion",
        agent_class="ConclusionAgent",
        module="agents.conclusion_agent",
        stage="2-sections",
        enabled=True,
        required=True,
        fallback="basic_conclusion",
        execution_type="template",
        version="3.8.1",
        last_update="04/11/2025",
        notes="Refatorado modular (agents/conclusion/). EXATAMENTE 3 parágrafos (Lei 8.213/91)."
    ),

    AgentConfig(
        name="References",
        agent_class="ReferencesAgent",
        module="agents.references_agent",
        stage="2-sections",
        enabled=True,
        required=True,
        execution_type="template",
        version="1.0",
        last_update="29/10/2025",
        notes="Template. 2 científicas + 2 legais (ABNT)."
    ),

    # ========== ETAPA 3: VALIDAÇÃO ==========
    AgentConfig(
        name="QualityControl",
        agent_class="QualityControlAgent",
        module="agents.quality_control_agent",
        stage="3-validation",
        enabled=True,
        required=False,
        execution_type="api",
        version="1.0",
        last_update="29/10/2025",
        notes="Supervisão inteligente. Score 0-100. Identifica problemas críticos."
    ),

    # ========== ETAPA 4: REFINAMENTO ==========
    AgentConfig(
        name="Refinement",
        agent_class="RefinementAgent",
        module="agents.refinement_agent",
        stage="4-refinement",
        enabled=True,
        required=False,
        execution_type="api",
        version="3.8",
        last_update="01/11/2025",
        notes="Pós-QC. Corrige problemas detectados. Valida não-invenção de dados (CRÍTICO)."
    ),
]


# ============================================================================
# FUNÇÕES DE GOVERNANÇA
# ============================================================================

def get_active_agents() -> list[AgentConfig]:
    """Retorna apenas agentes ativos (enabled=True)."""
    return [a for a in REGISTERED_AGENTS if a.enabled]


def get_required_agents() -> list[AgentConfig]:
    """Retorna agentes obrigatórios (required=True)."""
    return [a for a in REGISTERED_AGENTS if a.required]


def get_agents_by_stage(stage: str) -> list[AgentConfig]:
    """Retorna agentes de uma etapa específica."""
    return [a for a in REGISTERED_AGENTS if a.stage == stage and a.enabled]


def get_agent_by_name(name: str) -> Optional[AgentConfig]:
    """Busca agente pelo nome."""
    for agent in REGISTERED_AGENTS:
        if agent.name == name:
            return agent
    return None


def validate_agent_registry() -> dict[str, Any]:
    """
    Valida integridade do registry de agentes.

    Verifica:
    - Todos agentes têm módulos importáveis
    - Não há nomes duplicados
    - Agentes obrigatórios estão ativos
    - Fallbacks configurados para agentes API críticos

    Returns:
        dict com status de validação e problemas encontrados
    """
    results = {
        "valid": True,
        "total": len(REGISTERED_AGENTS),
        "enabled": len(get_active_agents()),
        "required": len(get_required_agents()),
        "api_agents": len([a for a in REGISTERED_AGENTS if a.execution_type == "api"]),
        "template_agents": len([a for a in REGISTERED_AGENTS if a.execution_type == "template"]),
        "problems": []
    }

    # Verifica nomes duplicados
    names = [a.name for a in REGISTERED_AGENTS]
    if len(names) != len(set(names)):
        results["valid"] = False
        results["problems"].append("❌ Nomes duplicados encontrados no registry")

    # Verifica agentes obrigatórios desabilitados
    for agent in REGISTERED_AGENTS:
        if agent.required and not agent.enabled:
            results["valid"] = False
            results["problems"].append(f"❌ Agente obrigatório '{agent.name}' está desabilitado")

    # Verifica fallbacks para agentes API críticos
    for agent in REGISTERED_AGENTS:
        if agent.execution_type == "api" and agent.required and not agent.fallback:
            results["problems"].append(
                f"⚠️  Agente API crítico '{agent.name}' sem fallback configurado"
            )

    # Tenta importar classes
    import importlib
    for agent in get_active_agents():
        try:
            module = importlib.import_module(agent.module)
            if not hasattr(module, agent.agent_class):
                results["valid"] = False
                results["problems"].append(
                    f"❌ Classe '{agent.agent_class}' não encontrada em '{agent.module}'"
                )
        except ImportError as e:
            results["valid"] = False
            results["problems"].append(
                f"❌ Não foi possível importar '{agent.module}': {e}"
            )

    return results


def print_pipeline_summary(verbose: bool = False):
    """
    Imprime resumo executivo do pipeline.

    Args:
        verbose: Se True, mostra detalhes de cada agente
    """
    print("=" * 70)
    print(f"PIPELINE HÓRUS V{PIPELINE_VERSION}")
    print(f"Última atualização: {PIPELINE_LAST_UPDATE.strftime('%d/%m/%Y')}")
    print(f"Autores: {', '.join(PIPELINE_AUTHORS)}")
    print("=" * 70)
    print()

    # Validação
    validation = validate_agent_registry()
    status_icon = "✅" if validation["valid"] else "❌"
    print(f"{status_icon} STATUS: {'VÁLIDO' if validation['valid'] else 'PROBLEMAS DETECTADOS'}")
    print(f"   • Total de agentes: {validation['total']}")
    print(f"   • Agentes ativos: {validation['enabled']}")
    print(f"   • Obrigatórios: {validation['required']}")
    print(f"   • API (Claude): {validation['api_agents']}")
    print(f"   • Templates: {validation['template_agents']}")

    if validation["problems"]:
        print(f"\n⚠️  PROBLEMAS ENCONTRADOS:")
        for problem in validation["problems"]:
            print(f"   {problem}")

    print()

    # Agentes por etapa
    if verbose:
        by_stage = {}
        for agent in get_active_agents():
            by_stage.setdefault(agent.stage, []).append(agent)

        for stage, agents in sorted(by_stage.items()):
            print(f"📍 {stage.upper().replace('-', ' ')}")
            for agent in agents:
                type_icon = "🤖" if agent.execution_type == "api" else "📄"
                req_icon = "🔴" if agent.required else "🔵"
                print(f"   {type_icon} {req_icon} {agent.name} (v{agent.version})")
                if agent.notes:
                    print(f"      💡 {agent.notes}")
                if agent.fallback:
                    print(f"      🛡️  Fallback: {agent.fallback}")
            print()


# ============================================================================
# CONSTANTES DE CUSTO
# ============================================================================

# Preços Claude 3.5 Sonnet (USD/1M tokens) - atualizado em 05/11/2025
CLAUDE_PRICE_INPUT = 3.0
CLAUDE_PRICE_OUTPUT = 15.0
CLAUDE_PRICE_AVERAGE = 9.0  # Média simplificada para estimativas

# Google Vision OCR (USD/página) - atualizado em 02/11/2025
GOOGLE_VISION_COST_PER_PAGE = 0.0015

# Meta de custo por laudo
TARGET_COST_PER_LAUDO = 1.0  # USD

# ============================================================================
# CONFIGURAÇÕES DE GERAÇÃO
# ============================================================================

DEFAULT_GENERATE_DOCX = True
DEFAULT_AUTO_QUESITOS = True
DEFAULT_MINIMAL_OUTPUT = False

# Modelo Claude padrão
DEFAULT_CLAUDE_MODEL = "claude-3-5-sonnet-latest"
DEFAULT_MAX_TOKENS = 2048
DEFAULT_TEMPERATURE = 0.3

# ============================================================================
# EXPORTAÇÕES
# ============================================================================

__all__ = [
    # Classes
    "AgentConfig",

    # Constantes
    "PIPELINE_VERSION",
    "PIPELINE_LAST_UPDATE",
    "PIPELINE_AUTHORS",
    "REGISTERED_AGENTS",
    "INPUT_DIR",
    "OUTPUT_DIR",

    # Funções
    "get_active_agents",
    "get_required_agents",
    "get_agents_by_stage",
    "get_agent_by_name",
    "validate_agent_registry",
    "print_pipeline_summary",

    # Constantes de custo
    "CLAUDE_PRICE_INPUT",
    "CLAUDE_PRICE_OUTPUT",
    "CLAUDE_PRICE_AVERAGE",
    "GOOGLE_VISION_COST_PER_PAGE",
    "TARGET_COST_PER_LAUDO",

    # Configurações
    "DEFAULT_GENERATE_DOCX",
    "DEFAULT_AUTO_QUESITOS",
    "DEFAULT_MINIMAL_OUTPUT",
    "DEFAULT_CLAUDE_MODEL",
    "DEFAULT_MAX_TOKENS",
    "DEFAULT_TEMPERATURE",
]
