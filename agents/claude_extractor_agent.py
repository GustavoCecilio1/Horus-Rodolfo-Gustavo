"""
Agente de Extração Avançado com Claude API.

Usa Claude 3.5 Sonnet para extrair dados estruturados de documentos médicos
com alta precisão, substituindo regex por compreensão contextual.

Refatorado para arquitetura Multi-Pass (v3.3) para garantir a precisão
dos dados de identificação, separando-os da extração cronológica.
"""

import os
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple
from dataclasses import dataclass, field
from anthropic import Anthropic
from dotenv import load_dotenv

from .base_agent import BaseAgent, AgentResult
from prompts.extractor import templates as extractor_templates
from utils.cid_validator import get_validator
from utils.cid_inference import get_inference_engine
from utils.document_loader import DocumentLoader, DocumentSection
from utils.extraction_metrics import calculate_completeness_detail
from utils.gender_helper import infer_gender_from_name, normalize_sentence_case
from utils.text_sanitization import DEFAULT_PROFESSION_FALLBACK

# Carregar variáveis de ambiente
load_dotenv()


# ============================================================================
# DATACLASSES (Estruturas de Dados)
# ============================================================================

@dataclass
class PatientIdentification:
    """Dados de identificação do paciente."""
    nome: str | None = None
    cpf: str | None = None
    idade_atual: int | None = None
    idade_epoca_acidente: int | None = None
    profissao: str | None = None
    sexo: str | None = None
    data_nascimento: str | None = None


@dataclass
class AccidentInfo:
    """Informações sobre o acidente."""
    data: str | None = None
    tipo: str | None = None
    local: str | None = None
    circunstancias: str | None = None
    boletim_ocorrencia: str | None = None


@dataclass
class MedicalDiagnosis:
    """Diagnóstico médico."""
    cid_principal: str | None = None
    cid_secundarios: list[str] = field(default_factory=list)
    descricao_diagnostico: str | None = None
    diagnosticos_texto: list[str] = field(default_factory=list)  # diagnósticos sem CID
    sequelas: list[str] = field(default_factory=list)


@dataclass
class ChronologicalEvent:
    """Evento cronológico na história médica."""
    data: str
    evento: str
    fonte: str | None = None


@dataclass
class DocumentoMedico:
    """Documento médico mencionado no PDF."""
    tipo: str  # "Laudo RX", "Relatório médico", etc
    data: str | None = None
    profissional: str | None = None  # "Dr. Silva", "Dra. Santos"
    instituicao: str | None = None  # "Hospital X", "Clínica Y"
    conteudo_resumido: str | None = None


@dataclass
class MedicalData:
    """Estrutura completa de dados médicos extraídos."""
    identificacao: PatientIdentification = field(default_factory=PatientIdentification)
    acidente: AccidentInfo = field(default_factory=AccidentInfo)
    diagnostico: MedicalDiagnosis = field(default_factory=MedicalDiagnosis)
    cronologia: list[ChronologicalEvent] = field(default_factory=list)
    tratamentos: list[str] = field(default_factory=list)
    exames_complementares: list[dict[str, str]] = field(default_factory=list)
    limitacoes_funcionais: list[str] = field(default_factory=list)
    contexto_profissional: str | None = None
    documentos_medicos: list[DocumentoMedico] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


# ============================================================================
# CLAUDE EXTRACTOR AGENT
# ============================================================================

class ClaudeExtractorAgent(BaseAgent):
    """
    Agente de extração que usa Claude API para compreender e estruturar
    documentos médicos com alta precisão.
    """

    CATEGORY_ORDER: List[str] = extractor_templates.CATEGORY_ORDER

    def __init__(
        self,
        config: dict[str, Any] | None = None,
        *,
        document_loader: DocumentLoader | None = None,
    ):
        super().__init__(name="ClaudeExtractor", config=config)

        # Configurar cliente Anthropic
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY não encontrada no .env")

        self.client = Anthropic(api_key=api_key)
        self.model = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-latest")
        self.max_tokens = int(os.getenv("CLAUDE_MAX_TOKENS_EXTRACTION", "16384"))
        self.temperature = float(os.getenv("CLAUDE_TEMPERATURE", "0.3"))
        self.document_loader = document_loader or DocumentLoader()

        # Carregar validador de CIDs
        try:
            self.cid_validator = get_validator()
            self.logger.info(f"✅ CID Validator carregado: {len(self.cid_validator.get_all_codes())} CIDs disponíveis")
        except Exception as e:
            self.logger.warning(f"⚠️  Não foi possível carregar validador de CIDs: {e}")
            self.cid_validator = None

        # Carregar motor de inferência de CIDs
        try:
            self.cid_inference = get_inference_engine()
            self.logger.info("✅ Motor de inferência de CID carregado")
        except Exception as e:
            self.logger.warning(f"⚠️  Não foi possível carregar motor de inferência: {e}")
            self.cid_inference = None

    # ========================================================================
    # MÉTODOS DE CONSTRUÇÃO DE PROMPT
    # ========================================================================

    def _compose_prompt(self, text: str, focus_description: str, *, include_cids_reference: bool = True) -> str:
        rules_block = extractor_templates.build_rules_block(
            self.cid_validator if include_cids_reference else None,
            include_cids=include_cids_reference # Passa o argumento nomeado
        )

        return (
            "Você é um assistente médico-legal especializado em análise de documentos periciais."
            "\n\n"
            f"{focus_description.strip()}"
            "\n\n"
            f"{rules_block}"
            "\n\nTRECHOS DISPONÍVEIS:\n"
            f"{text}"
            "\n\n"
            f"{extractor_templates.JSON_RESPONSE_TEMPLATE}"
        )

    def _build_extraction_prompt(self, document_text: str) -> str:
        """Constrói prompt estruturado para o documento completo (Passo 2)."""
        focus_description = extractor_templates.build_full_document_focus()
        return self._compose_prompt(document_text, focus_description)

    def _build_identification_prompt(self, document_text: str) -> str:
        """
        Constrói um prompt focado EXCLUSIVAMENTE em extrair dados de identificação (Passo 1).
        Isso evita poluição de datas de acidente, etc.
        """
        # Reduzir o texto para focar nas primeiras páginas (onde a ID geralmente está)
        # Média de 1800-2000 caracteres por página. 3 páginas = ~6000 chars.
        text_snippet = document_text[:6000]

        focus_description = """
Sua ÚNICA tarefa é extrair os dados de IDENTIFICAÇÃO PESSOAL do paciente.
Concentre-se em RG, Fichas de Admissão e Cabeçalhos.
IGNORE todas as outras informações (datas de acidente, diagnósticos, cronologia, datas de expedição de RG).
O JSON de saída deve conter APENAS a chave 'identificacao'.
"""
        
        # Não precisamos da referência de CIDs para esta etapa
        rules_block = extractor_templates.build_rules_block(
            cid_validator=None, # BUG 1: Passar None explicitamente para o validador
            include_cids=False
        )
        
        # Usar um template de resposta JSON focado
        json_template = """
Responda APENAS com a estrutura JSON solicitada, contendo a chave 'identificacao'.
NÃO inclua nenhuma outra chave (acidente, diagnostico, etc.).

{
  "identificacao": {
    "nome": "string (nome completo do paciente)",
    "cpf": "string (formato 000.000.000-00)",
    "data_nascimento": "string (formato DD/MM/AAAA, A data de nascimento, NUNCA a data de expedição)",
    "sexo": "string (M ou F, inferir do nome se ausente)",
    "profissao": "string (profissão na época do acidente, se encontrada)",
    "idade_atual": "integer (idade na data da perícia, se encontrada)"
  }
}
"""

        return (
            "Você é um assistente médico-legal focado em extração de dados de identificação."
            "\n\n"
            f"{focus_description.strip()}"
            "\n\n"
            f"{rules_block}"
            "\n\nTRECHOS DISPONÍVEIS (Início do Documento):\n"
            f"{text_snippet}"
            "\n\n"
            f"{json_template}"
        )

    def _build_category_prompt(
        self,
        category: str,
        text: str,
        sections: List[DocumentSection],
    ) -> str:
        """Constrói prompt específico para uma categoria de seções (Passo 2)."""

        normalized_category = (category or "geral").lower()
        if normalized_category == "geral":
            return self._build_extraction_prompt(text)

        pages = sorted(
            {
                section.metadata.get("page")
                for section in sections
                if section.metadata.get("page")
            }
        )
        # BUG 2: Filtrar Nones antes do join
        pages_info = ", ".join(p for p in pages if p) if pages else "desconhecidas"
        focus_description = extractor_templates.build_category_focus(
            normalized_category,
            pages_info,
        )

        return self._compose_prompt(text, focus_description)

    # ========================================================================
    # MÉTODOS DE PROCESSAMENTO E MERGE
    # ========================================================================

    def _resolve_input_text(self, input_data: Any) -> Tuple[str, list[DocumentSection]]:
        """Converte entradas variadas em texto plano para extração."""

        if isinstance(input_data, dict):
            if "text" in input_data and isinstance(input_data["text"], str):
                return input_data["text"], []

            if "documents" in input_data:
                bundle = self.document_loader.load_many(input_data["documents"])
                return bundle.text, list(bundle.sections)

            raise ValueError("input_data requer 'text' ou 'documents'")

        if isinstance(input_data, Path):
            bundle = self.document_loader.load(input_data)
            return bundle.text, list(bundle.sections)

        if isinstance(input_data, str):
            # Texto grande normalmente é conteúdo bruto e não caminho.
            if "\n" in input_data or len(input_data) > 1024:
                return input_data, []

            try:
                candidate_path = Path(input_data)
            except (TypeError, ValueError, OSError):
                return input_data, []

            try:
                path_exists = candidate_path.exists()
            except OSError:
                path_exists = False

            if path_exists:
                bundle = self.document_loader.load(candidate_path)
                return bundle.text, list(bundle.sections)
            return input_data, []

        raise TypeError("input_data deve ser texto, Path ou dict com texto/documentos")

    def _group_sections_by_category(
        self,
        document_text: str,
        sections: List[DocumentSection],
    ) -> List[Tuple[str, str, List[DocumentSection]]]:
        if not sections:
            return [("geral", document_text, [])]

        grouped: Dict[str, List[DocumentSection]] = {}
        for section in sections:
            category = section.metadata.get("category") or "geral"
            grouped.setdefault(category, []).append(section)

        ordered_categories: List[str] = []
        for category in self.CATEGORY_ORDER:
            if category in grouped:
                ordered_categories.append(category)

        for category in grouped:
            if category not in ordered_categories:
                ordered_categories.append(category)

        results: List[Tuple[str, str, List[DocumentSection]]] = []
        for category in ordered_categories:
            section_list = grouped[category]
            combined_text = "\n\n".join(
                section.text for section in section_list if section.text.strip()
            ).strip()

            if not combined_text:
                combined_text = document_text

            results.append((category, combined_text, section_list))

        return results

    def _create_initial_data_dict(self) -> Dict[str, Any]:
        return {
            "identificacao": {},
            "acidente": {},
            "diagnostico": {},
            "cronologia": [],
            "tratamentos": [],
            "exames_complementares": [],
            "limitacoes_funcionais": [],
            "contexto_profissional": None,
            "documentos_medicos": [],
        }

    def _merge_partial_dict(self, base: Dict[str, Any], new_data: Dict[str, Any]) -> None:
        """Merge profundo de dicionários, priorizando valores existentes e válidos."""
        for key, value in new_data.items():
            if isinstance(value, dict):
                target = base.setdefault(key, {})
                if not isinstance(target, dict):
                    target = {}
                    base[key] = target
                self._merge_partial_dict(target, value)
            elif isinstance(value, list):
                if not value:
                    continue
                target_list = base.setdefault(key, [])
                if not isinstance(target_list, list):
                    target_list = []
                    base[key] = target_list
                for item in value:
                    if item not in target_list:
                        target_list.append(item)
            else:
                if self._has_meaningful_value(value):
                    current_value = base.get(key)
                    # Prioriza o valor existente se ele for significativo
                    if not self._has_meaningful_value(current_value):
                        base[key] = value

    @staticmethod
    def _has_meaningful_value(value: Any) -> bool:
        if value is None:
            return False

        if isinstance(value, (list, tuple, set, dict)):
            return len(value) > 0

        if isinstance(value, (int, float)):
            return value not in (0, 0.0)

        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                return False
            return stripped.lower() not in {"null", "não informado", "nao informado"}

        return True

    @staticmethod
    def _sanitize_response_text(response_text: str) -> str:
        if "```json" in response_text:
            return response_text.split("```json", 1)[1].split("```", 1)[0]
        if "```" in response_text:
            return response_text.split("```", 1)[1].split("```", 1)[0]
        return response_text

    # ========================================================================
    # MÉTODO PRINCIPAL DE PROCESSAMENTO (REI)
    # ========================================================================

    def process(self, input_data: Any) -> AgentResult:
        """
        Processa documento médico em MÚLTIPLOS PASSOS para extrair dados estruturados.
        PASSO 1: Extrai Identificação (alta precisão)
        PASSO 2: Extrai o restante dos dados (contexto amplo)
        PASSO 3: Pós-processamento e Validação
        """
        response_text: str = ""
        response_category: str = "init"
        
        try:
            self.logger.info("Iniciando extração com Claude API (Multi-pass)...")

            document_text, sections_metadata = self._resolve_input_text(input_data)

            if not document_text:
                raise ValueError("Nenhum texto disponível para extração")

            combined_data = self._create_initial_data_dict()
            extraction_passes: List[Dict[str, Any]] = []
            total_input_tokens = 0
            total_output_tokens = 0
            
            # ========================================================================
            # PASSO 1: EXTRAÇÃO DE IDENTIFICAÇÃO (Foco em Precisão)
            # ========================================================================
            self.logger.info("Passo 1/3: Extraindo Identificação...")
            id_prompt = self._build_identification_prompt(document_text)
            
            try:
                response_category = "identificacao_pass"
                message_id = self.client.messages.create(
                    model=self.model,
                    max_tokens=1024,  # Menor, pois o JSON é pequeno
                    temperature=0.1,  # Temperatura baixa para precisão
                    messages=[{"role": "user", "content": id_prompt}],
                )

                response_text = self._sanitize_response_text(message_id.content[0].text)
                data_dict_id = json.loads(response_text.strip())
                
                self._merge_partial_dict(combined_data, data_dict_id)
                
                extraction_passes.append({
                    "category": "identificacao_pass",
                    "input_tokens": message_id.usage.input_tokens,
                    "output_tokens": message_id.usage.output_tokens,
                    "stop_reason": message_id.stop_reason,
                })
                total_input_tokens += message_id.usage.input_tokens
                total_output_tokens += message_id.usage.output_tokens
                self.logger.info("✅ Identificação extraída com sucesso.")
                
            except Exception as e:
                self.logger.error(f"❌ Falha no Passo 1 (Identificação): {e}. Pulando...")
                extraction_passes.append({"category": "identificacao_pass", "error": str(e)})


            # ========================================================================
            # PASSO 2: EXTRAÇÃO GERAL (Foco em Contexto Amplo)
            # ========================================================================
            self.logger.info("Passo 2/3: Extraindo dados gerais (Cronologia, Diagnóstico...)...")
            
            grouped_sections = self._group_sections_by_category(document_text, sections_metadata)

            for category, text_block, section_refs in grouped_sections:
                if not text_block.strip():
                    continue

                response_category = category
                
                # Pular categoria 'identificacao' se ela existir, pois já foi tratada
                if category.lower() == "identificacao": 
                    self.logger.debug("Pulando categoria 'identificacao' (já feita no Passo 1).")
                    continue
                    
                if category == "geral":
                    prompt = self._build_extraction_prompt(document_text)
                else:
                    prompt = self._build_category_prompt(category, text_block, section_refs)


                message = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature, # Temp original (0.3)
                    messages=[{"role": "user", "content": prompt}],
                )

                response_text = self._sanitize_response_text(message.content[0].text)

                data_dict = json.loads(response_text.strip())

                # PROTEÇÃO: Garantir que o passo 2 não sobrescreva a identificação limpa
                if "identificacao" in data_dict:
                    self.logger.warning("Passo 2 tentou sobrescrever 'identificacao'. Ignorando dados de ID deste passo.")
                    data_dict.pop("identificacao") # Remover dados de ID do passo 2

                self._merge_partial_dict(combined_data, data_dict)

                extraction_passes.append(
                    {
                        "category": category,
                        "sections": [section.source for section in section_refs],
                        "input_tokens": message.usage.input_tokens,
                        "output_tokens": message.usage.output_tokens,
                        "stop_reason": message.stop_reason,
                    }
                )

                total_input_tokens += message.usage.input_tokens
                total_output_tokens += message.usage.output_tokens

            # ========================================================================
            # PASSO 3: PÓS-PROCESSAMENTO E VALIDAÇÃO (Lógica existente)
            # ========================================================================
            self.logger.info("Passo 3/3: Pós-processamento e Validação...")

            medical_data = MedicalData(
                identificacao=PatientIdentification(**combined_data.get("identificacao", {})),
                acidente=AccidentInfo(**combined_data.get("acidente", {})),
                diagnostico=MedicalDiagnosis(**combined_data.get("diagnostico", {})),
                cronologia=[
                    ChronologicalEvent(**evt)
                    for evt in combined_data.get("cronologia", [])
                ],
                tratamentos=combined_data.get("tratamentos", []),
                exames_complementares=combined_data.get("exames_complementares", []),
                limitacoes_funcionais=combined_data.get("limitacoes_funcionais", []),
                contexto_profissional=combined_data.get("contexto_profissional"),
                documentos_medicos=[
                    DocumentoMedico(**doc)
                    for doc in combined_data.get("documentos_medicos", [])
                ],
                metadata={
                    "model_used": self.model,
                    "tokens_input": total_input_tokens,
                    "tokens_output": total_output_tokens,
                    "stop_reason": extraction_passes[-1]["stop_reason"] if extraction_passes else None,
                    "extraction_passes": extraction_passes,
                }
            )
            
            source_documents = [
                {
                    "source": section.source,
                    **section.metadata,
                }
                for section in sections_metadata
            ] if sections_metadata else []

            if source_documents:
                medical_data.metadata["source_documents"] = source_documents

            medical_data.metadata["raw_text_characters"] = len(document_text)

            # Normalização de strings
            if medical_data.acidente.circunstancias:
                medical_data.acidente.circunstancias = normalize_sentence_case(
                    medical_data.acidente.circunstancias
                ) or medical_data.acidente.circunstancias

            if medical_data.acidente.local:
                medical_data.acidente.local = normalize_sentence_case(
                    medical_data.acidente.local
                ) or medical_data.acidente.local

            if medical_data.diagnostico.sequelas:
                medical_data.diagnostico.sequelas = [
                    normalize_sentence_case(item) or item
                    for item in medical_data.diagnostico.sequelas
                ]

            if medical_data.limitacoes_funcionais:
                medical_data.limitacoes_funcionais = [
                    normalize_sentence_case(item) or item
                    for item in medical_data.limitacoes_funcionais
                ]

            # Inferência de Gênero
            if not medical_data.identificacao.sexo and medical_data.identificacao.nome:
                gender_inferred = infer_gender_from_name(medical_data.identificacao.nome)
                if gender_inferred:
                    medical_data.identificacao.sexo = gender_inferred
                    self.logger.info(f"📊 Gênero inferido por nome: {gender_inferred} ({medical_data.identificacao.nome})")

            # Validação de CIDs
            cid_validation = self._validate_cids(medical_data)
            medical_data.metadata["cid_validation"] = cid_validation

            # Inferência de CID
            if not medical_data.diagnostico.cid_principal and self.cid_inference:
                medical_data = self._infer_cid_if_needed(medical_data)

            # Validação Crítica de Campos (Evitar Placeholders)
            medical_data = self._validate_critical_fields(medical_data)

            # Cálculo de Completude
            completeness = self._calculate_completeness(medical_data)
            completeness_detail = calculate_completeness_detail(medical_data)
            medical_data.metadata["completeness_detail"] = completeness_detail

            missing_summary = completeness_detail["missing_fields"]
            if missing_summary:
                self.logger.info(
                    "ℹ️  Campos ausentes na extração: %s",
                    ", ".join(missing_summary),
                )

            self.logger.info(f"✅ Extração Multi-pass concluída - Completude: {completeness}")
            self.logger.info(
                "📊 Tokens usados (Total): %s input + %s output",
                total_input_tokens,
                total_output_tokens,
            )

            return AgentResult(
                success=True,
                data=medical_data,
                metadata={
                    "completeness": completeness,
                    "completeness_detail": completeness_detail,
                    "tokens": {
                        "input": total_input_tokens,
                        "output": total_output_tokens,
                        "total": total_input_tokens + total_output_tokens
                    },
                    "model": self.model,
                    "source_documents": source_documents,
                    "raw_text_characters": len(document_text),
                    "extraction_passes": extraction_passes,
                }
            )

        except json.JSONDecodeError as e:
            self.logger.error(
                "Erro ao parsear JSON da resposta Claude: %s (categoria: %s)",
                e,
                response_category,
            )
            self.logger.error(f"Resposta recebida (com falha): {response_text[:1000]}")
            return AgentResult(
                success=False,
                data=None,
                error=f"Erro ao parsear resposta JSON: {str(e)}"
            )

        except Exception as e:
            self.logger.error(f"Erro na extração Claude: {e}")
            import traceback
            self.logger.error(traceback.format_exc()) # Log completo do stack trace
            return AgentResult(
                success=False,
                data=None,
                error=f"Erro na extração: {str(e)}"
            )

    # ========================================================================
    # MÉTODOS DE PÓS-PROCESSAMENTO (Validação, Inferência, etc.)
    # ========================================================================

    def _calculate_completeness(self, data: MedicalData) -> str:
        """Calcula percentual de completude dos dados extraídos."""
        fields_present = 0
        total_critical_fields = 11  # Adicionado sexo

        if data.identificacao.nome: fields_present += 1
        if data.identificacao.cpf: fields_present += 1
        if data.identificacao.sexo: fields_present += 1  # NOVO V3.2
        if data.identificacao.profissao: fields_present += 1
        if data.identificacao.idade_atual: fields_present += 1
        if data.acidente.data: fields_present += 1
        if data.acidente.tipo: fields_present += 1
        if data.diagnostico.cid_principal: fields_present += 1
        if data.cronologia: fields_present += 1
        if data.tratamentos: fields_present += 1
        if data.limitacoes_funcionais: fields_present += 1

        percentage = (fields_present / total_critical_fields) * 100
        return f"{percentage:.0f}%"

    def _validate_cids(self, data: MedicalData) -> dict[str, Any]:
        """Valida CIDs extraídos contra tabela oficial."""
        if not self.cid_validator:
            return {
                "cid_principal": None,
                "cid_secundarios": [],
                "all_valid": False,
                "error": "Validador de CIDs não disponível"
            }

        validation_result = {
            "cid_principal": None,
            "cid_secundarios": [],
            "all_valid": True
        }

        # Validar CID principal
        if data.diagnostico.cid_principal:
            cid_result = self.cid_validator.validate_and_suggest(data.diagnostico.cid_principal)
            validation_result["cid_principal"] = cid_result

            if cid_result["valid"]:
                self.logger.info(f"✅ CID principal válido: {cid_result['cid']} - {cid_result['info']['descricao']}")
            else:
                self.logger.warning(f"⚠️  {cid_result['message']}")
                validation_result["all_valid"] = False
        else:
            validation_result["cid_principal"] = {
                "valid": False,
                "message": "❌ CID principal ausente",
                "suggestions": []
            }
            validation_result["all_valid"] = False
            self.logger.warning("⚠️  CID principal não foi extraído do documento")

        # Validar CIDs secundários
        for cid_sec in data.diagnostico.cid_secundarios:
            cid_result = self.cid_validator.validate_and_suggest(cid_sec)
            validation_result["cid_secundarios"].append(cid_result)

            if not cid_result["valid"]:
                validation_result["all_valid"] = False
                self.logger.warning(f"⚠️  CID secundário inválido: {cid_result['message']}")

        return validation_result

    def _infer_cid_if_needed(self, data: MedicalData) -> MedicalData:
        """Tenta inferir CID baseado em diagnósticos textuais se não houver CID explícito."""
        
        diagnosticos_texto = getattr(data.diagnostico, 'diagnosticos_texto', [])
        texto_para_inferencia = []

        if data.diagnostico.descricao_diagnostico:
            texto_para_inferencia.append(data.diagnostico.descricao_diagnostico)
        texto_para_inferencia.extend(diagnosticos_texto)
        texto_para_inferencia.extend(data.diagnostico.sequelas)
        if data.acidente.tipo:
            texto_para_inferencia.append(data.acidente.tipo)

        if texto_para_inferencia:
            texto_completo = " ".join(texto_para_inferencia)
            cids_inferidos = self.cid_inference.infer_cids(texto_completo, max_results=1)

            if cids_inferidos:
                cid_inferido = cids_inferidos[0]
                data.diagnostico.cid_principal = cid_inferido["codigo"]
                data.metadata["cid_inferido"] = True
                data.metadata["cid_inference_confidence"] = cid_inferido["confianca"]
                data.metadata["cid_inference_base"] = cid_inferido["base_inferencia"]
                data.metadata["cid_inference_method"] = cid_inferido["metodo"]

                self.logger.info(
                    f"✅ CID inferido: {cid_inferido['codigo']} - {cid_inferido['descricao']} "
                    f"(confiança: {cid_inferido['confianca']:.0%})"
                )
            else:
                self.logger.warning("⚠️  Não foi possível inferir CID dos diagnósticos")
                data.metadata["cid_inferido"] = False

        return data

    def _validate_critical_fields(self, data: MedicalData) -> MedicalData:
        """Valida e corrige campos críticos para evitar placeholders visíveis no laudo."""
        
        # Validação de data do acidente
        if not data.acidente.data or data.acidente.data in [None, '', 'null', 'N/A']:
            data.acidente.data = "data não especificada no documento"
            self.logger.warning("⚠️ Data do acidente ausente - usando fallback")

        # Validação de profissão
        if not data.identificacao.profissao or data.identificacao.profissao in [None, '', 'null', 'N/A']:
            data.identificacao.profissao = DEFAULT_PROFESSION_FALLBACK
            self.logger.warning("⚠️ Profissão ausente - usando fallback")

        # Validações de fallback
        if not data.acidente.tipo or data.acidente.tipo in [None, '', 'null', 'N/A']:
            data.acidente.tipo = "acidente de natureza não especificada"
        if not data.acidente.local or data.acidente.local in [None, '', 'null', 'N/A']:
            data.acidente.local = "local não especificado"
        if not data.acidente.circunstancias or data.acidente.circunstancias in [None, '', 'null', 'N/A']:
            data.acidente.circunstancias = "circunstâncias não detalhadas no documento"

        # Validação de nome - CRÍTICO
        if not data.identificacao.nome or data.identificacao.nome in [None, '', 'null']:
            self.logger.error("❌ ERRO CRÍTICO: Nome do paciente não encontrado")
            raise ValueError("Nome do paciente é obrigatório e não foi encontrado no documento")

        # Validação de sexo/gênero - CRÍTICO
        if not data.identificacao.sexo or data.identificacao.sexo in [None, '', 'null']:
            if data.identificacao.nome:
                gender_inferred = infer_gender_from_name(data.identificacao.nome)
                if gender_inferred:
                    data.identificacao.sexo = gender_inferred
                    self.logger.info(f"✅ Gênero inferido do nome: {gender_inferred}")
                else:
                    self.logger.error("❌ ERRO CRÍTICO: Não foi possível determinar o gênero")
                    data.identificacao.sexo = 'M'  # Fallback conservador
            else:
                 data.identificacao.sexo = 'M' # Fallback se nome também for nulo

        # Validação de idade
        if not data.identificacao.idade_atual:
            data.identificacao.idade_atual = 0  # Será tratado pelos agentes

        # Validação de CPF
        if not data.identificacao.cpf or data.identificacao.cpf in [None, '', 'null']:
            data.identificacao.cpf = "CPF não informado"

        # Validação de diagnóstico
        if not data.diagnostico.descricao_diagnostico:
            data.diagnostico.descricao_diagnostico = "diagnóstico a esclarecer"

        # Normalização de CIDs
        if data.diagnostico.cid_principal:
            data.diagnostico.cid_principal = self._normalize_cid_code(data.diagnostico.cid_principal)
        if data.diagnostico.cid_secundarios:
            data.diagnostico.cid_secundarios = [
                self._normalize_cid_code(cid)
                for cid in data.diagnostico.cid_secundarios
                if cid
            ]

        self.logger.info("✅ Campos críticos validados - sem placeholders")
        return data

    @staticmethod
    def _normalize_cid_code(raw_code: str) -> str:
        """Garante que o CID tenha o formato A00.0 (ponto após 3º caractere)."""
        if not raw_code:
            return raw_code

        cleaned = raw_code.strip().upper().replace("CID", "")
        alnum = "".join(ch for ch in cleaned if ch.isalnum())

        if len(alnum) < 3 or not alnum[0].isalpha() or not alnum[1:3].isdigit():
            return cleaned.strip() or raw_code

        if len(alnum) == 3:
            return alnum

        # Garante que não haja ponto duplo
        if "." in alnum[:3]:
             return alnum.replace(".", "")[:3] + "." + alnum.replace(".", "")[3:]

        return f"{alnum[:3]}.{alnum[3:]}"