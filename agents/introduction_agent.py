"""
Agente gerador da seção INTRODUÇÃO do laudo pericial.
"""

from datetime import datetime
import unicodedata
from typing import Iterable, Optional

from .base_agent import BaseAgent, AgentResult
from utils.gender_helper import get_pronome_tratamento
from utils.text_sanitization import resolve_profession
from utils.timeline import build_event_timeline
from utils.text_sanitization import sanitize_value, normalize_date

# Import condicional para compatibilidade V2 e V3
try:
    from .claude_extractor_agent import MedicalData
except ImportError:
    from .advanced_extractor_agent import MedicalData


class IntroductionAgent(BaseAgent):
    """
    Gera seção de Introdução do laudo.

    V3.2: Integração com gender_helper para pronomes corretos (Sr./Sra.).
    """

    def __init__(self, config=None):
        super().__init__(name="IntroductionGenerator", config=config)

    def process(self, input_data: MedicalData | dict) -> AgentResult:
        """
        Gera introdução baseada nos dados extraídos.

        Args:
            input_data: MedicalData com dados estruturados

        Returns:
            AgentResult com texto da introdução
        """
        context: dict[str, str] = {}

        if isinstance(input_data, dict):
            data = input_data.get("medical_data")
            if not isinstance(data, MedicalData):
                return AgentResult(
                    success=False,
                    data=None,
                    error="Input inválido: esperado dict com chave 'medical_data'"
                )
            context = input_data.get("context") or {}
        else:
            data = input_data

        if not isinstance(data, MedicalData):
            return AgentResult(
                success=False,
                data=None,
                error="Input deve ser MedicalData"
            )

        # NOVO V3.5: Não usar mais placeholders - dados já validados no extractor
        nome = data.identificacao.nome  # Já validado - nunca será None
        sexo = data.identificacao.sexo  # Já validado - nunca será None
        idade_atual = data.identificacao.idade_atual
        idade_epoca = data.identificacao.idade_epoca_acidente
        profissao = context.get("profissao_resolvida") or resolve_profession(data.identificacao.profissao)

        evento_data = self._select_event_date(data)
        doc_referencia = self._select_reference_document(data.documentos_medicos)

        # NOVO V3.2: obter pronome correto conforme gênero
        pronome = context.get("pronome_tratamento") or get_pronome_tratamento(sexo)  # "Sr." ou "Sra."
        artigo_definido = context.get("artigo_definido") or ("A" if pronome == "Sra." else "O")

        contexto_temporal = ", descrito na documentação médica analisada"
        if evento_data:
            contexto_temporal = f", ocorrido em {evento_data}"
        if doc_referencia:
            doc_tipo, doc_data = doc_referencia
            doc_fragmento = f"conforme {doc_tipo.lower()} datado de {doc_data}"
            if contexto_temporal.startswith(", ocorrido"):
                contexto_temporal = f"{contexto_temporal}, {doc_fragmento}"
            else:
                contexto_temporal = f", {doc_fragmento}"

        intro_corpo = (
            f"A presente avaliação médico pericial tem por finalidade analisar as sequelas "
            f"consolidadas decorrentes do evento relatado pelo {pronome} {nome}{contexto_temporal}, "
            "bem como verificar a existência de redução permanente da sua capacidade laborativa e o "
            "possível enquadramento para fins de requerimento de auxílio-acidente, conforme preconizado "
            "pelo art. 86 da Lei 8.213/91 e Anexo III do Decreto 3.048/99."
        )

        # Adiciona informações adicionais se disponíveis (NOVO V3.2: pronome dinâmico)
        if idade_epoca and idade_atual:
            intro_corpo += (
                f"\n\n{artigo_definido} {pronome} {nome}, {idade_epoca} anos à época do acidente "
                f"(atualmente com {idade_atual} anos), exercia a função de {profissao}."
            )
        elif idade_atual:
            intro_corpo += (
                f"\n\n{artigo_definido} {pronome} {nome}, {idade_atual} anos, profissão {profissao}, "
                "foi avaliado mediante análise técnica de documentação médica e funcional."
            )

        self.logger.info("Introdução gerada com sucesso")

        return AgentResult(
            success=True,
            data=intro_corpo,
            metadata={
                "palavras": len(intro_corpo.split()),
                "caracteres": len(intro_corpo)
            }
        )

    # ------------------------------------------------------------------
    # Helpers internos
    # ------------------------------------------------------------------

    @staticmethod
    def _normalize_placeholder_token(value: str) -> str:
        normalized = unicodedata.normalize("NFD", value)
        return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn").lower()

    def _sanitize_value(self, raw: Optional[str]) -> Optional[str]:
        return sanitize_value(raw)

    def _select_event_date(self, data: "MedicalData") -> Optional[str]:
        primary = normalize_date(data.acidente.data)
        if primary:
            return primary

        timeline = build_event_timeline(data)
        if timeline:
            return timeline[0]["data"]

        for evento in data.cronologia:
            candidato = normalize_date(getattr(evento, "data", None))
            if candidato:
                return candidato

        return None

    def _select_reference_document(self, documentos: Iterable["DocumentoMedico"]) -> Optional[tuple[str, str]]:
        for documento in documentos or []:
            tipo = getattr(documento, "tipo", None) or (documento.get("tipo") if isinstance(documento, dict) else None)
            data = getattr(documento, "data", None) or (documento.get("data") if isinstance(documento, dict) else None)

            data_formatada = self._sanitize_value(data)
            if not data_formatada:
                continue

            if not tipo:
                return ("documentação médica", data_formatada)

            tipo_normalizado = tipo.strip()
            if "laudo" in tipo_normalizado.lower() or "relatório" in tipo_normalizado.lower():
                return (tipo_normalizado, data_formatada)

        # fallback: primeiro documento com data válida
        for documento in documentos or []:
            data = getattr(documento, "data", None) or (documento.get("data") if isinstance(documento, dict) else None)
            data_formatada = self._sanitize_value(data)
            if data_formatada:
                tipo = getattr(documento, "tipo", None) or (documento.get("tipo") if isinstance(documento, dict) else "documentação médica")
                return (str(tipo).strip(), data_formatada)

        return None

    @staticmethod
    def _looks_like_date(value: str) -> bool:
        try:
            datetime.strptime(value[:10], "%d/%m/%Y")
            return True
        except (ValueError, TypeError):
            return False
