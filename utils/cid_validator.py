"""
Utilitário para carregar e validar CIDs com compatibilidade retroativa.
"""

from __future__ import annotations

import json
import logging
import os
from difflib import get_close_matches
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Set

logger = logging.getLogger(__name__)

REFERENCE_CID_PATH = "data/reference/tabela_cid.json"


def _candidate_paths(custom_path: str | None = None) -> List[Path]:
    """Retorna lista de caminhos candidatos para localizar a tabela de CID."""
    base_paths = []
    if custom_path:
        base_paths.append(Path(custom_path))

    project_root = Path(__file__).parent.parent
    base_paths.extend(
        [
            project_root / REFERENCE_CID_PATH,
            Path(REFERENCE_CID_PATH),
            Path(__file__).parent / ".." / REFERENCE_CID_PATH,
        ]
    )
    return [path.resolve() for path in base_paths]


def _load_cid_data(tabela_path: str | None = None) -> Dict[str, Dict[str, Any]]:
    """Carrega conteúdo bruto do arquivo de referência."""
    for candidate in _candidate_paths(tabela_path):
        if candidate.exists():
            try:
                with candidate.open("r", encoding="utf-8") as fp:
                    data = json.load(fp)
                entries = data.get("cids_auxilio_acidente", [])
                return {
                    entry.get("codigo", "").upper(): entry for entry in entries if entry.get("codigo")
                }
            except Exception as exc:
                logger.error("Falha ao carregar tabela CID em %s: %s", candidate, exc)
                break

    logger.error(
        "Arquivo de referência de CIDs não encontrado. Caminhos verificados: %s",
        ", ".join(str(path) for path in _candidate_paths(tabela_path)),
    )
    return {}


class CIDValidator:
    """
    Validador completo de CID (compatível com implementação anterior).
    """

    def __init__(self, tabela_path: str | None = None) -> None:
        self._raw_data = _load_cid_data(tabela_path)
        self.cids = self._raw_data
        self.keywords_index: Dict[str, List[str]] = {}

        for code, entry in self._raw_data.items():
            for keyword in entry.get("keywords", []):
                key = keyword.lower()
                self.keywords_index.setdefault(key, []).append(code)

    def is_valid(self, cid: str) -> bool:
        if not cid:
            return False
        return cid.upper() in self.cids or cid.split(".")[0].upper() in self.cids

    def get_info(self, cid: str) -> Dict[str, Any] | None:
        if not cid:
            return None
        cid_upper = cid.upper()
        return self.cids.get(cid_upper) or self.cids.get(cid_upper.split(".")[0])

    def search_by_keyword(self, keyword: str, limit: int = 5) -> List[Dict[str, Any]]:
        keyword_lower = keyword.lower()
        results = []

        if keyword_lower in self.keywords_index:
            for code in self.keywords_index[keyword_lower]:
                if code in self.cids:
                    results.append(self.cids[code])
                    if len(results) >= limit:
                        return results

        for key, codes in self.keywords_index.items():
            if keyword_lower in key:
                for code in codes:
                    entry = self.cids.get(code)
                    if entry and entry not in results:
                        results.append(entry)
                        if len(results) >= limit:
                            return results

        return results

    def suggest_similar(self, cid: str, limit: int = 3) -> List[str]:
        if not cid:
            return []
        codes = list(self.cids.keys())
        return get_close_matches(cid.upper(), codes, n=limit, cutoff=0.6)

    def validate_and_suggest(self, cid: str) -> Dict[str, Any]:
        if not cid:
            return {
                "valid": False,
                "cid": cid,
                "info": None,
                "suggestions": [],
                "message": "CID vazio ou ausente",
            }

        if self.is_valid(cid):
            info = self.get_info(cid)
            return {
                "valid": True,
                "cid": cid.upper(),
                "info": info,
                "suggestions": [],
                "message": f"CID válido: {cid.upper()} - {info.get('descricao') if info else ''}",
            }

        suggestions = self.suggest_similar(cid)
        return {
            "valid": False,
            "cid": cid.upper(),
            "info": None,
            "suggestions": suggestions,
            "message": "CID não encontrado. Sugestões: "
            + (", ".join(suggestions) if suggestions else "nenhuma"),
        }

    def get_all_codes(self) -> List[str]:
        return list(self.cids.keys())


_validator_instance: CIDValidator | None = None


def get_validator() -> CIDValidator:
    global _validator_instance
    if _validator_instance is None:
        _validator_instance = CIDValidator()
    return _validator_instance


@lru_cache(maxsize=1)
def load_cid_reference() -> Set[str]:
    validator = get_validator()
    codes = set()
    for code in validator.get_all_codes():
        codes.add(code.upper())
        codes.add(code.split(".")[0].upper())
    return codes


if __name__ == "__main__":
    validator = get_validator()
    codes = load_cid_reference()
    print(f"Total de CIDs carregados: {len(codes)}")
    print("Exemplos:", list(sorted(codes))[:10])