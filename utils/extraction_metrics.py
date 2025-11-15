"""Ferramentas de observabilidade para a extração de dados médicos."""

from __future__ import annotations

from collections import OrderedDict
from typing import TYPE_CHECKING, Any, Dict, Iterable


if TYPE_CHECKING:  # pragma: no cover - apenas para type checkers
    from agents.claude_extractor_agent import MedicalData


CRITICAL_FIELDS: Iterable[tuple[str, str]] = (
    ("identificacao.nome", "identificacao.nome"),
    ("identificacao.cpf", "identificacao.cpf"),
    ("identificacao.profissao", "identificacao.profissao"),
    ("identificacao.sexo", "identificacao.sexo"),
    ("acidente.data", "acidente.data"),
    ("acidente.tipo", "acidente.tipo"),
    ("diagnostico.cid_principal", "diagnostico.cid_principal"),
    ("cronologia", "cronologia"),
    ("tratamentos", "tratamentos"),
    ("limitacoes_funcionais", "limitacoes_funcionais"),
    ("identificacao.idade_atual", "identificacao.idade_atual"),
)


def _is_present(value: Any) -> bool:
    """Avalia se o valor deve contar como presente para fins de completude."""

    if value is None:
        return False

    if isinstance(value, bool):  # pragma: no cover - não esperado, mas explícito
        return value

    if isinstance(value, (list, tuple, set, dict)):
        return len(value) > 0

    if isinstance(value, (int, float)):
        return value not in (0, 0.0)

    if isinstance(value, str):
        return value.strip() != ""

    return True


def _resolve_field(data: "MedicalData", attr_path: str) -> Any:
    """Obtém o valor de `attr_path` a partir de `MedicalData`."""

    current: Any = data
    for attr in attr_path.split("."):
        current = getattr(current, attr, None)
        if current is None:
            break
    return current


def calculate_completeness_detail(data: "MedicalData") -> Dict[str, Any]:
    """Gera relatório detalhado de completude para `MedicalData`."""

    critical_status = OrderedDict()
    missing_fields: list[str] = []

    for field_name, attr_path in CRITICAL_FIELDS:
        value = _resolve_field(data, attr_path)
        present = _is_present(value)
        critical_status[field_name] = present
        if not present:
            missing_fields.append(field_name)

    present_count = sum(1 for present in critical_status.values() if present)
    required_count = len(critical_status)
    percentage = (present_count / required_count * 100) if required_count else 0.0

    return {
        "critical_fields": critical_status,
        "present_count": present_count,
        "required_count": required_count,
        "missing_fields": missing_fields,
        "percentage": percentage,
    }


