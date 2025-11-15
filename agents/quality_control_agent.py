"""
Agente responsável pelo controle de qualidade do laudo completo.
Versão 2.1 - Correção de AttributeError para cid_codes (getattr)
"""

from __future__ import annotations

import json
import os
import textwrap
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence

from anthropic import APIError, Anthropic
from dotenv import load_dotenv

from .base_agent import AgentResult, BaseAgent
from .claude_extractor_agent import MedicalData
# Importações de utilitários refatorados
from utils.consistency_validator import validate_profession_consistency
from utils.pubmed_validator import get_pmid_validation_report
from utils.cid_validator import load_cid_reference
from utils.body_part_extractor import extract_body_parts

load_dotenv()

MAX_PROMPT_CHARS = 8000
DEFAULT_MODEL = "claude-3-5-sonnet-latest"
DEFAULT_MAX_TOKENS = 2048
DEFAULT_TEMPERATURE = 0.3

# CIDs falsos conhecidos por erros de OCR (ex: Carlinete 'LV A32', 'T36,6')
KNOWN_FALSE_POSITIVE_CIDS = {"A32", "T36"}

SECTION_PATTERNS: Dict[str, Sequence[str]] = {
    "1": ("1. INTRODUÇÃO", "1. INTRODUCAO"),
    "2": ("2. METODOLOGIA", "2. METODOLOGIA UTILIZADA"),
    "3": ("3. HISTÓRICO", "3. HISTORICO"),
    "4": ("4. EXAME ATUAL", "4. EXAME FÍSICO", "4. EXAME FISICO"),
    "5": ("5. DISCUSSÃO TÉCNICA", "5. DISCUSSAO TECNICA"),
    "6": (
        "6. RESPOSTAS AOS QUESITOS MÉDICO-PERICIAIS",
        "6. RESPOSTAS AOS QUESITOS",
        "6. QUESTÕES PERTINENTES",
        "6. QUESTOES PERTINENTES",
    ),
    "7": ("7. CONCLUSÃO", "7. CONCLUSAO"),
}


@dataclass
class AutomatedChecks:
    """Estrutura de dados para verificações determinísticas."""
    score: int
    critical_issues: List[str]
    warnings: List[str]
    status: str


@dataclass
class AIAnalysis:
    """Estrutura de dados para a análise de IA (Claude)."""
    critical_issues: List[str]
    warnings: List[str]
    suggestions: List[str]
    overall_assessment: str


@dataclass
class QualityReport:
    """Relatório final de qualidade consolidado."""
    status: str
    score: int
    critical_issues: List[str]
    warnings: List[str]
    suggestions: List[str]
    passes_quality: bool
    timestamp: str
    automated_checks: AutomatedChecks
    ai_analysis: AIAnalysis

    def to_dict(self) -> Dict[str, Any]:
        """Converte o relatório para um dicionário serializável."""
        return {
            "status": self.status,
            "score": self.score,
            "critical_issues": self.critical_issues,
            "warnings": self.warnings,
            "suggestions": self.suggestions,
            "passes_quality": self.passes_quality,
            "timestamp": self.timestamp,
            "automated_checks": asdict(self.automated_checks),
            "ai_analysis": asdict(self.ai_analysis),
        }


def _merge_lists(*lists: Sequence[str]) -> List[str]:
    """Combina múltiplas listas de strings, mantendo a ordem e removendo duplicatas."""
    seen: set[str] = set()
    merged: List[str] = []
    for items in lists:
        for item in items:
            if item and item not in seen:
                merged.append(item)
                seen.add(item)
    return merged


class QualityControlAgent(BaseAgent):
    """
    Supervisor de QA: combina verificações determinísticas robustas
    (incluindo validação de CID e lateralidade) com análise de IA.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None, client: Optional[Any] = None) -> None:
        super().__init__(name="QualityControl", config=config)
        cfg = config or {}

        self.model = cfg.get("model") or os.getenv("CLAUDE_MODEL", DEFAULT_MODEL)
        self.max_tokens = int(
            cfg.get("max_tokens")
            or os.getenv("CLAUDE_MAX_TOKENS_GENERATION", DEFAULT_MAX_TOKENS)
        )
        self.temperature = float(
            cfg.get("temperature") or os.getenv("CLAUDE_TEMPERATURE", DEFAULT_TEMPERATURE)
        )
        self.section_patterns = cfg.get("section_patterns", SECTION_PATTERNS)
        self._client = client

        # Carrega a lista de CIDs permitidos na inicialização
        try:
            self.cid_reference_list = load_cid_reference()
            self.logger.info(
                f"Carregados {len(self.cid_reference_list)} CIDs de referência para validação."
            )
        except Exception as e:
            self.logger.error(f"Falha ao carregar tabela_cid.json: {e}. Validação de CID será desativada.")
            self.cid_reference_list = set()

    # ---------------------------------------------------------------------
    # API pública
    # ---------------------------------------------------------------------
    def process(self, input_data: Dict[str, Any]) -> AgentResult:
        try:
            medical_data: MedicalData = input_data["medical_data"]
            laudo_texto: str = input_data["laudo_completo"]
        except KeyError as exc:  # entrada inválida
            return AgentResult(success=False, data=None, error=f"Entrada inválida: chave ausente {exc!s}")

        self.logger.info("Executando controle de qualidade (V2.1 - Correção getattr)...")

        # 1. Verificações automáticas (mais robustas)
        auto_checks = self._run_automated_checks(medical_data, laudo_texto)
        
        # 2. Análise de IA (com prompt focado)
        ai_analysis = self._run_ai_analysis(medical_data, laudo_texto)

        # 3. Consolidação dos resultados
        combined_critical = _merge_lists(auto_checks.critical_issues, ai_analysis.critical_issues)
        combined_warnings = _merge_lists(auto_checks.warnings, ai_analysis.warnings)

        # Penaliza o score automático com base em problemas críticos da IA
        penalty = min(len(ai_analysis.critical_issues), 3) * 5
        adjusted_score = max(0, auto_checks.score - penalty)
        final_status = self._score_to_status(adjusted_score)
        passes = adjusted_score >= 80 and not combined_critical

        report = QualityReport(
            status=final_status,
            score=adjusted_score,
            critical_issues=combined_critical,
            warnings=combined_warnings,
            suggestions=ai_analysis.suggestions,
            passes_quality=passes,
            timestamp=datetime.now().isoformat(timespec="seconds"),
            automated_checks=auto_checks,
            ai_analysis=ai_analysis,
        )

        self.logger.info(
            "%s Qualidade %s/%s. Críticos: %d, Avisos: %d",
            "✅" if passes else "⚠️",
            adjusted_score,
            100,
            len(combined_critical),
            len(combined_warnings)
        )

        return AgentResult(
            success=True,
            data=report.to_dict(),
            metadata={
                "passes_quality": passes,
                "score": adjusted_score,
                "critical_issues_count": len(combined_critical),
                "warnings_count": len(combined_warnings),
            },
        )

    # ---------------------------------------------------------------------
    # Verificações determinísticas (Refatorado)
    # ---------------------------------------------------------------------
    def _run_automated_checks(self, data: MedicalData, laudo: str) -> AutomatedChecks:
        critical: List[str] = []
        warnings: List[str] = []
        score = 100

        # --- Verificações de Completude (existentes) ---
        if not data.identificacao.nome:
            critical.append("Nome do periciando ausente")
            score -= 20
        elif any(token in data.identificacao.nome for token in ("NOME", "[")):
            critical.append(f"Nome parece placeholder: {data.identificacao.nome}")
            score -= 15

        if not data.identificacao.cpf:
            warnings.append("CPF não informado")
            score -= 5

        if not data.identificacao.profissao:
            critical.append("Profissão ausente")
            score -= 15
        elif "PROFISS" in data.identificacao.profissao.upper():
            critical.append(f"Profissão parece placeholder: {data.identificacao.profissao}")
            score -= 10

        if not data.acidente.data:
            critical.append("Data do acidente ausente")
            score -= 15

        if (
            data.identificacao.idade_atual
            and data.identificacao.idade_epoca_acidente
            and data.identificacao.idade_atual < data.identificacao.idade_epoca_acidente
        ):
            critical.append(
                "Inconsistência de idades: atual inferior à época do acidente"
            )
            score -= 20

        if not data.cronologia:
            warnings.append("Cronologia vazia – narrativa pode soar genérica")
            score -= 10

        # --- NOVA VERIFICAÇÃO DE CIDs (para Falha 1) ---
        if self.cid_reference_list:
            # CORREÇÃO 1 (Linha 248): Usa getattr para acesso seguro
            all_cids = getattr(data.diagnostico, 'cid_codes', []) or []
            
            if not all_cids and data.diagnostico.cid_principal:
                 all_cids = [data.diagnostico.cid_principal]
            
            if not all_cids:
                warnings.append("Nenhum CID principal identificado")
                score -= 5
            
            false_cids = []
            for cid in all_cids:
                cid_base = cid.split('.')[0].upper() # Normaliza (ex: S42.2 -> S42)
                if cid_base in KNOWN_FALSE_POSITIVE_CIDS:
                    critical.append(f"CID Falso detectado: {cid} (provável erro de OCR de 'LV A32' ou 'T36,6')")
                    score -= 10
                elif cid_base not in self.cid_reference_list:
                    false_cids.append(cid)
            
            if false_cids:
                warnings.append(f"CIDs extraídos não-padrão detectados: {', '.join(false_cids)}")
                score -= 5
        else:
            warnings.append("Validação de CID desativada (lista de referência não carregada).")

        # --- NOVA VERIFICAÇÃO DE CONTRADIÇÃO (para Falha 2) ---
        body_parts = extract_body_parts(laudo)
        if body_parts.get("direito", 0) > 0 and body_parts.get("esquerdo", 0) > 0:
            critical.append("Contradição de Lateralidade: Documento menciona lesões em AMBOS os lados (Direito e Esquerdo).")
            score -= 20
        
        if body_parts.get("membros_superiores", 0) > 0 and body_parts.get("membros_inferiores", 0) > 0:
            warnings.append("Aviso de Membros: Documento menciona lesões em membros superiores E inferiores.")
            score -= 10

        # --- Verificações de Estrutura e Legais (existentes) ---
        normalized_laudo = laudo.upper()
        for label, patterns in self.section_patterns.items():
            if not any(pattern.upper() in normalized_laudo for pattern in patterns):
                # A Seção 4 (Exame Físico) é opcional
                if label == "4":
                    warnings.append("Seção 4 (Exame Físico) ausente ou fora do padrão.")
                    score -= 5
                else:
                    critical.append(f"Seção {label} ausente ou fora do padrão")
                    score -= 10

        if "LEI 8.213/91" not in normalized_laudo:
            warnings.append("Lei 8.213/91 não citada")
            score -= 3
        if "DECRETO 3.048/99" not in normalized_laudo:
            warnings.append("Decreto 3.048/99 não citado")
            score -= 3

        has_conclusion = any(marker in normalized_laudo for marker in ("FAZ JUS", "NÃO FAZ JUS", "NAO FAZ JUS"))
        if not has_conclusion:
            warnings.append("Conclusão não explicita o direito ao benefício")
            score -= 5

        # --- Verificações de Validação Externa (existentes) ---
        pmid_report = get_pmid_validation_report(laudo)
        if pmid_report["pmids_invalidos"]:
            invalid = ", ".join(pmid_report["pmids_invalidos"])
            critical.append(f"PMIDs inválidos detectados: {invalid}")
            score -= 10
        if pmid_report["pmids_validos"]:
            warnings.append(
                f"✅ {len(pmid_report['pmids_validos'])} referências PMIDs validadas"
            )

        history_section = self._extract_section(laudo, "3. HISTÓRICO", "4. EXAME")
        discussion_section = self._extract_section(laudo, "5. DISCUSSÃO", "6. RESPOSTAS")
        conclusion_section = self._extract_section(laudo, "7. CONCLUSÃO", "")

        consistency_result = validate_profession_consistency(
            history_section,
            discussion_section,
            conclusion_section
        )

        if not consistency_result["is_valid"]:
            if consistency_result["severity"] == "BLOQUEANTE":
                for error in consistency_result["errors"]:
                    critical.append(error)
                score -= 20  # Penalidade alta para inconsistência
            else:
                for error in consistency_result["errors"]:
                    warnings.append(error)
                score -= 10

        status = self._score_to_status(score)
        return AutomatedChecks(
            score=max(0, score),
            critical_issues=critical,
            warnings=warnings,
            status=status,
        )

    # ---------------------------------------------------------------------
    # Análise com Claude (Refatorado)
    # ---------------------------------------------------------------------
    def _run_ai_analysis(self, data: MedicalData, laudo: str) -> AIAnalysis:
        """Executa a análise de qualidade profunda usando a API Claude."""
        if not laudo.strip():
            return AIAnalysis(
                critical_issues=["Laudo vazio – análise AI não executada"],
                warnings=[],
                suggestions=[],
                overall_assessment="Documento não disponível para avaliação.",
            )

        prompt = self._build_ai_prompt(data, laudo)

        try:
            client = self._ensure_client()
            message = client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}],
            )

            response_text = message.content[0].text if message.content else ""
            analysis_payload = self._parse_ai_payload(response_text)

            return AIAnalysis(
                critical_issues=analysis_payload.get("critical_issues", []),
                warnings=analysis_payload.get("warnings", []),
                suggestions=analysis_payload.get("suggestions", []),
                overall_assessment=analysis_payload.get(
                    "overall_assessment", "Avaliação não fornecida"
                ),
            )
        except (APIError, ValueError, KeyError) as exc:
            self.logger.warning(
                "Análise AI indisponível (%s) – seguimos apenas com verificações automáticas",
                exc,
            )
            return AIAnalysis(
                critical_issues=[],
                warnings=["Análise AI indisponível – considerar revisão manual"],
                suggestions=[],
                overall_assessment="Análise automatizada não executada.",
            )

    # ---------------------------------------------------------------------
    # Utilitários internos
    # ---------------------------------------------------------------------
    def _extract_section(self, laudo: str, start_marker: str, end_marker: str) -> str:
        """Extrai uma seção específica do laudo entre dois marcadores."""
        try:
            laudo_upper = laudo.upper()
            start_upper = start_marker.upper()

            start_idx = laudo_upper.find(start_upper)
            if start_idx == -1:
                return ""

            if not end_marker:
                return laudo[start_idx:]

            end_upper = end_marker.upper()
            # Procura o end_marker *depois* do start_marker
            end_idx = laudo_upper.find(end_upper, start_idx + len(start_marker))

            if end_idx == -1:
                return laudo[start_idx:]

            return laudo[start_idx:end_idx]

        except Exception:
            return ""

    def _ensure_client(self) -> Any:
        """Garante que o cliente Anthropic esteja inicializado."""
        if self._client is None:
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY não encontrada no ambiente")
            self._client = Anthropic(api_key=api_key)
        return self._client

    def _build_ai_prompt(self, data: MedicalData, laudo: str) -> str:
        """Constrói o prompt focado para a análise de IA (Refatorado)."""
        excerpt = laudo if len(laudo) <= MAX_PROMPT_CHARS else laudo[:MAX_PROMPT_CHARS]
        
        # CORREÇÃO 2 (Linha 439): Usa getattr para acesso seguro
        todos_cids_str = getattr(data.diagnostico, 'cid_codes', 'N/A')
        
        resumo = textwrap.dedent(
            f"""
            DADOS EXTRAÍDOS PARA CONFERÊNCIA:
            - Nome: {data.identificacao.nome}
            - Profissão: {data.identificacao.profissao}
            - Idade Atual: {data.identificacao.idade_atual}
            - Data Acidente: {data.acidente.data}
            - CID principal: {data.diagnostico.cid_principal}
            - Todos CIDs: {todos_cids_str}
            - Eventos Cronológicos: {len(data.cronologia)}
            """
        ).strip()

        return textwrap.dedent(
            f"""
            Você é um perito médico-legal revisor sênior, altamente cético e focado em detalhes.
            Sua missão é encontrar falhas, contradições e erros lógicos no laudo pericial.

            Analise o laudo narrativo abaixo e os dados extraídos. Foque em:

            1. critical_issues (Problemas graves que invalidam o laudo):
               - **Contradições de Lateralidade:** O histórico fala em "ombro esquerdo" e a discussão em "ombro direito"?
               - **Contradições de Membro:** O acidente foi no "punho" mas a sequela é no "joelho"?
               - **Contradições Temporais:** A cirurgia é ANTES do acidente? A idade está errada?
               - **Erros de Lógica Pericial:** O nexo causal está fraco? A conclusão não bate com a discussão?

            2. warnings (Riscos moderados ou pontos de atenção):
               - Argumentação genérica, superficial ou "copiada e colada".
               - Falta de correlação entre a profissão (ex: {data.identificacao.profissao}) e a sequela descrita.
               - CIDs que parecem estranhos ao caso (ex: CID de doença infecciosa em laudo de fratura).

            3. suggestions (Melhorias recomendadas):
               - Como tornar a argumentação mais forte e específica.
               - Dados que faltam (ex: "Falta data de consolidação da fratura").

            4. overall_assessment (Síntese em 1-2 frases).

            Retorne APENAS o JSON.

            {resumo}

            LAUDO (trecho inicial, {len(excerpt)} caracteres):
            {excerpt}
            ... (laudo pode estar truncado) ...
            """
        ).strip()

    def _parse_ai_payload(self, response_text: str) -> Dict[str, Any]:
        """Extrai o JSON do texto de resposta da IA."""
        if not response_text:
            return {}

        cleaned = response_text
        if "```json" in cleaned:
            cleaned = cleaned.split("```json", 1)[1].split("```", 1)[0]
        elif "```" in cleaned:
            # Fallback para caso o "json" não seja especificado
            cleaned = cleaned.split("```", 1)[1].split("```", 1)[0]
        
        # Se não encontrar ```, assume que a resposta inteira é o JSON
        cleaned = cleaned.strip()
        if not cleaned.startswith('{'):
             # Se a resposta inteira não for um JSON, tenta achar um JSON
             start_idx = cleaned.find('{')
             end_idx = cleaned.rfind('}')
             if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                 cleaned = cleaned[start_idx:end_idx+1]
             else:
                 # Não conseguiu extrair JSON, retorna vazio
                 self.logger.warning("Não foi possível extrair um payload JSON da resposta da IA.")
                 return {}
        
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError as exc:
            self.logger.warning("Falha ao interpretar retorno da AI: %s. Resposta recebida: %s", exc, cleaned[:200])
        return {}

    @staticmethod
    def _score_to_status(score: int) -> str:
        """Converte um score numérico em um status descritivo."""
        if score >= 90:
            return "EXCELENTE"
        if score >= 80:
            return "BOM"
        if score >= 70:
            return "ACEITÁVEL"
        if score >= 60:
            return "REQUER REVISÃO"
        return "INADEQUADO"