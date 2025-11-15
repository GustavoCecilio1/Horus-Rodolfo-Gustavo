"""Construção de linha do tempo médico-legal compartilhada."""

from __future__ import annotations

from collections import OrderedDict
from typing import Any, Dict, Iterable, List, Optional

from agents.claude_extractor_agent import MedicalData
from utils.text_sanitization import (
    sanitize_value,
    normalize_date,
    sort_key_date,
    normalize_token,
)


def _merge_professional(current: Optional[str], incoming: Optional[str]) -> Optional[str]:
    if current and current.strip():
        return current
    return incoming.strip() if incoming else None


def _merge_fonte(current: Optional[str], incoming: Optional[str]) -> Optional[str]:
    if current and current.strip():
        return current
    return incoming.strip() if incoming else None


def build_event_timeline(
    medical_data: MedicalData,
    *,
    include_cronologia: bool = True,
    include_documentos: bool = True,
    include_exames: bool = True,
    include_tratamentos: bool = False,
    max_events: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Retorna timeline ordenada com datas, documentos e profissionais."""
    dedup: OrderedDict[tuple[str, str], Dict[str, Any]] = OrderedDict()

    def add_event(
        data: Optional[str],
        *,
        tipo: Optional[str],
        descricao: Optional[str],
        profissional: Optional[str] = None,
        fonte: Optional[str] = None,
        origem: str,
    ) -> None:
        normalized_date = normalize_date(data)
        if not normalized_date:
            return

        descricao_limpa = sanitize_value(descricao) or sanitize_value(tipo)
        if not descricao_limpa:
            return

        tipo_limpo = sanitize_value(tipo) or origem
        profissional_limpo = sanitize_value(profissional)
        fonte_limpa = sanitize_value(fonte)

        key = (normalized_date, normalize_token(descricao_limpa))
        if key in dedup:
            existente = dedup[key]
            existente["profissional"] = _merge_professional(existente.get("profissional"), profissional_limpo)
            existente["fonte"] = _merge_fonte(existente.get("fonte"), fonte_limpa)
            existente.setdefault("origens", set()).add(origem)
            return

        dedup[key] = {
            "data": normalized_date,
            "tipo": tipo_limpo,
            "descricao": descricao_limpa,
            "profissional": profissional_limpo,
            "fonte": fonte_limpa,
            "origens": {origem},
        }

    if include_cronologia:
        for evento in getattr(medical_data, 'cronologia', None) or []:
            add_event(
                evento.data,
                tipo=sanitize_value(getattr(evento, "evento", None)),
                descricao=getattr(evento, "evento", None),
                profissional=getattr(evento, "fonte", None),
                fonte=getattr(evento, "fonte", None),
                origem="cronologia",
            )

    if include_documentos:
        for documento in getattr(medical_data, 'documentos_medicos', None) or []:
            conteudo = getattr(documento, "conteudo_resumido", None) or (
                documento.get("conteudo_resumido") if isinstance(documento, dict) else None
            )
            add_event(
                getattr(documento, "data", None) or (documento.get("data") if isinstance(documento, dict) else None),
                tipo=getattr(documento, "tipo", None) or (documento.get("tipo") if isinstance(documento, dict) else None),
                descricao=conteudo,
                profissional=getattr(documento, "profissional", None)
                or (documento.get("profissional") if isinstance(documento, dict) else None),
                fonte=getattr(documento, "instituicao", None)
                or (documento.get("instituicao") if isinstance(documento, dict) else None),
                origem="documento",
            )

    if include_exames:
        for exame in getattr(medical_data, 'exames_complementares', None) or []:
            if not isinstance(exame, dict):
                continue
            descricao = " - ".join(
                part
                for part in [exame.get("tipo"), exame.get("resultado")]
                if sanitize_value(part)
            )
            add_event(
                exame.get("data"),
                tipo=exame.get("tipo"),
                descricao=descricao,
                profissional=exame.get("laudo"),
                origem="exame",
                fonte=exame.get("laudo"),
            )

    if include_tratamentos:
        for tratamento in getattr(medical_data, 'tratamentos', None) or []:
            add_event(
                None,
                tipo="Tratamento",
                descricao=tratamento,
                origem="tratamento",
            )

    eventos = list(dedup.values())
    eventos.sort(key=lambda evt: sort_key_date(evt["data"]))

    if max_events is not None and len(eventos) > max_events:
        eventos = eventos[:max_events]

    for evento in eventos:
        evento["origens"] = sorted(evento["origens"])

    # Defensive: apenas seta metadata se o objeto suportar
    if hasattr(medical_data, 'metadata') and isinstance(medical_data.metadata, dict):
        medical_data.metadata.setdefault("timeline", eventos)

    return eventos
