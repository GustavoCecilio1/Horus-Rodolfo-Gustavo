"""Mecanismo simples de revisão textual em português."""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List, Optional

from utils.text_sanitization import DEFAULT_PLACEHOLDER_TOKENS, normalize_token


class PortugueseProfessor:
    """Aplica heurísticas para sinalizar problemas de redação em português."""

    def __init__(self, *, placeholder_tokens: Optional[List[str]] = None) -> None:
        self.placeholder_index: Dict[str, str] = {}
        base_tokens = list(DEFAULT_PLACEHOLDER_TOKENS)
        if placeholder_tokens:
            base_tokens.extend(placeholder_tokens)

        for token in base_tokens:
            normalized = normalize_token(token)
            self.placeholder_index[normalized] = token

    def analyze(self, text: str | None) -> Dict[str, List[str]]:
        warnings: List[str] = []
        if not text:
            return {"warnings": ["Documento vazio para revisão."]}

        normalized_full = normalize_token(text)
        for token, original in self.placeholder_index.items():
            if token in normalized_full:
                warnings.append(
                    "Substituir placeholder por dado real: '" + original + "' detectado."
                )

        lines = [line.strip() for line in text.splitlines() if line.strip()]
        normalized_lines = [self._normalize_line(line) for line in lines]
        counts = Counter(normalized_lines)

        for norm_line, count in counts.items():
            if count <= 1:
                continue
            if len(norm_line) < 12:
                continue
            sample = next((line for line in lines if self._normalize_line(line) == norm_line), norm_line)
            warnings.append(f"Trecho repetido {count}x: '{sample}'")

        sentences = [sent.strip() for sent in re.split(r"(?<=[.!?])\s+", text) if sent.strip()]
        for sentence in sentences:
            if not sentence.endswith(('.', '!', '?')):
                warnings.append(f"Revisar pontuação final da sentença: '{sentence[:80]}…'")

        return {"warnings": warnings}

    @staticmethod
    def _normalize_line(line: str) -> str:
        line = re.sub(r"\s+", " ", line)
        return normalize_token(line)
