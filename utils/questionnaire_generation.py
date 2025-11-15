"""Rotinas utilitárias para geração de quesitação estratégica."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from agents.questionnaire_agent import QuestionnaireAgent
from agents.questionnaire_formulation_agent import QuestionnaireFormulationAgent


class StrategicQuestionnaireGenerator:
    """Responsável por produzir documento de quesitação estratégica."""

    def __init__(self, output_dir: Path | None = None) -> None:
        self._default_output_dir = Path(output_dir) if output_dir else Path("data/output")

    def _resolve_output_path(self, laudo_path: Path | None, nome: Optional[str]) -> Path:
        if laudo_path is not None:
            output_dir = laudo_path.parent
            stem = laudo_path.stem
            if stem.startswith("LAUDO_"):
                suffix = stem[len("LAUDO_") :]
            else:
                suffix = stem
        else:
            output_dir = self._default_output_dir
            safe_name = (nome or "PACIENTE").replace(" ", "_").replace("/", "_")
            suffix = f"{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir / f"QUESITACAO_{suffix}.txt"

    def generate(
        self,
        *,
        medical_data: Any,
        laudo_text: str,
        laudo_path: Path | None = None,
    ) -> Dict[str, Any]:
        """Gera quesitação estratégica a partir do laudo completo."""

        questionnaire_agent = QuestionnaireAgent()
        quesitos_respondidos = questionnaire_agent.get_questionnaire_list()

        formulator = QuestionnaireFormulationAgent()
        result = formulator.execute(
            {
                "medical_data": medical_data,
                "laudo_completo": laudo_text,
                "quesitos_respondidos": quesitos_respondidos,
            }
        )

        if not result.success:
            raise RuntimeError(result.error or "Falha ao gerar quesitação estratégica")

        identificacao = getattr(medical_data, "identificacao", None)
        nome = getattr(identificacao, "nome", None) if identificacao else None

        output_path = self._resolve_output_path(laudo_path, nome)
        output_path.write_text(result.data, encoding="utf-8")

        metadata = result.metadata or {}
        metadata = dict(metadata)

        tokens_total = metadata.get("tokens_total")
        tokens_info = metadata.get("tokens")
        if tokens_total is None and isinstance(tokens_info, dict):
            metadata["tokens_total"] = tokens_info.get("input", 0) + tokens_info.get("output", 0)

        return {
            "output_path": output_path,
            "metadata": metadata,
            "text": result.data,
        }

