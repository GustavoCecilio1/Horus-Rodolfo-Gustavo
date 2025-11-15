"""Utilitários de sanitização de texto para o sistema Hórus."""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime
from typing import Iterable, Optional

DEFAULT_PLACEHOLDER_TOKENS = {
    "nao informado",
    "não informado",
    "nao especificado",
    "não especificado",
    "nao especificada",
    "não especificada",
    "sem data",
    "sem informação",
    "sem informacao",
    "data nao informada",
    "data não informada",
    "data nao especificada",
    "data não especificada",
    "data nao especificada no documento",
    "data não especificada no documento",
    "nao descrito",
    "não descrito",
    "nao disponivel",
    "não disponível",
    "informacao ausente",
    "informação ausente",
    "informacao nao localizada",
    "informação não localizada",
    "nao consta",
    "não consta",
    "profissao nao especificada",
    "profissão não especificada",
    "profissao nao informada",
    "profissão não informada",
    "profissao desconhecida",
    "profissão desconhecida",
}


def _normalize_token(value: str) -> str:
    normalized = unicodedata.normalize("NFD", value or "")
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn").lower().strip()


def normalize_token(value: str) -> str:
    """Interface pública para normalização de tokens."""
    return _normalize_token(value)


def is_placeholder(value: Optional[str], extra_tokens: Iterable[str] | None = None) -> bool:
    """Verifica se o valor corresponde a um placeholder conhecido."""
    if value is None:
        return True

    normalized = normalize_token(value)
    if not normalized:
        return True

    tokens = set(DEFAULT_PLACEHOLDER_TOKENS)
    if extra_tokens:
        tokens.update(normalize_token(token) for token in extra_tokens)

    return any(token in normalized for token in tokens)


def sanitize_value(value: Optional[str], extra_tokens: Iterable[str] | None = None) -> Optional[str]:
    """Remove placeholders e espaços em branco de um valor textual."""
    if value is None:
        return None

    cleaned = str(value).strip()
    if not cleaned:
        return None

    if is_placeholder(cleaned, extra_tokens=extra_tokens):
        return None

    return cleaned


DEFAULT_PROFESSION_FALLBACK = "serviços gerais"

PROFESSION_ALIASES: dict[str, str] = {
    "aux acd rural": "trabalhador rural",
    "aux acidente rural": "trabalhador rural",
    "auxilio acidente rural": "trabalhador rural",
    "aux acidente trabalho rural": "trabalhador rural",
}

PROFESSION_TOKEN_RULES: tuple[tuple[set[str], str], ...] = (
    ({"aux", "acd", "rural"}, "trabalhador rural"),
    ({"auxilio", "acidente", "rural"}, "trabalhador rural"),
)


def resolve_profession(value: Optional[str], default: str = DEFAULT_PROFESSION_FALLBACK) -> str:
    """Resolve profissão aplicando placeholders e fallback padrão."""

    sanitized = sanitize_value(
        value,
        extra_tokens=[
            "profissao nao especificada",
            "profissão não especificada",
            "nao especificada",
            "não especificada",
            "profissao nao informada",
            "profissão não informada",
            "nao informada",
            "não informada",
            "profissao desconhecida",
            "profissão desconhecida",
            "desconhecida",
            "desconhecido",
        ],
    )

    if not sanitized:
        return default

    return _apply_profession_alias(sanitized)


def _apply_profession_alias(value: str) -> str:
    normalized = normalize_token(value)
    if not normalized:
        return value

    if normalized in PROFESSION_ALIASES:
        return PROFESSION_ALIASES[normalized]

    tokens = set(normalized.split())
    for required, canonical in PROFESSION_TOKEN_RULES:
        if required.issubset(tokens):
            return canonical

    return value


_DATE_REGEX = re.compile(r"(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})")


def normalize_date(value: Optional[str]) -> Optional[str]:
    """Normaliza datas para o formato DD/MM/AAAA."""
    cleaned = sanitize_value(value)
    if not cleaned:
        return None

    match = _DATE_REGEX.search(cleaned)
    if not match:
        return None

    dia, mes, ano = match.groups()
    ano = ano.zfill(4)
    if len(ano) == 2:
        ano = f"20{ano}" if int(ano) < 50 else f"19{ano}"

    try:
        date_obj = datetime(int(ano), int(mes), int(dia))
    except ValueError:
        return None

    return date_obj.strftime("%d/%m/%Y")


def sort_key_date(value: str) -> tuple[int, int, int]:
    """Retorna tupla (ano, mês, dia) para ordenação segura."""
    match = _DATE_REGEX.search(value)
    if not match:
        return (9999, 12, 31)

    dia, mes, ano = match.groups()
    ano = ano.zfill(4)
    if len(ano) == 2:
        ano = f"20{ano}" if int(ano) < 50 else f"19{ano}"

    return int(ano), int(mes), int(dia)
