"""
Sistema de Inferência Inteligente de CID-10.

Este módulo implementa inferência de CIDs baseada em diagnósticos textuais,
usando padrões de texto e mapeamento semântico para identificar códigos CID
quando não estão explicitamente mencionados no documento.
"""

import re
from typing import List, Dict, Tuple, Optional
from difflib import SequenceMatcher
from .cid_validator import get_validator


class CIDInferenceEngine:
    """
    Motor de inferência para CID-10 baseado em diagnósticos textuais.

    Usa múltiplas estratégias:
    1. Mapeamento direto (texto → CID)
    2. Análise de palavras-chave
    3. Similaridade textual
    4. Contexto anatômico
    """

    def __init__(self):
        """Inicializa o motor de inferência com padrões e mapeamentos."""

        # Validador de CIDs
        self.validator = get_validator()

        # Mapeamento de padrões regex para CIDs
        # Formato: (padrão_regex, CID, confiança 0-1)
        self.pattern_mappings: List[Tuple[str, str, float]] = [

            # =================================================================
            # FRATURAS - Padrões específicos
            # =================================================================
            (r"fratura.*(?:do|da)?\s*f[eê]mur", "S72", 0.95),
            (r"fratura.*colo.*f[eê]mur", "S72.0", 0.98),
            (r"fratura.*t[ií]bia", "S82.2", 0.90),
            (r"fratura.*f[ií]bula", "S82.4", 0.90),
            (r"fratura.*mal[eé]olo", "S82.6", 0.92),
            (r"fratura.*tornozelo", "S82", 0.85),
            (r"fratura.*patela|r[oó]tula", "S82.0", 0.95),
            (r"fratura.*calc[aâ]neo", "S92.0", 0.95),
            (r"fratura.*p[eé]", "S92", 0.80),
            (r"fratura.*punho", "S62", 0.85),
            (r"fratura.*escaf[oó]ide", "S62.0", 0.98),
            (r"fratura.*r[aá]dio.*distal|colles", "S52.5", 0.95),
            (r"fratura.*antebra[çc]o", "S52", 0.85),
            (r"fratura.*clav[ií]cula", "S42.0", 0.95),
            (r"fratura.*ombro", "S42", 0.80),
            (r"fratura.*[uú]mero", "S42.3", 0.90),
            (r"fratura.*coluna.*vertebral", "S32", 0.85),
            (r"fratura.*v[eé]rtebra.*lombar", "S32.0", 0.90),
            (r"fratura.*costela", "S22.3", 0.90),

            # =================================================================
            # HÉRNIA DE DISCO E DORSALGIAS
            # =================================================================
            (r"h[eé]rnia.*disc(?:o|al).*lombar", "M51.1", 0.95),
            (r"h[eé]rnia.*disc(?:o|al).*cervical", "M50.1", 0.95),
            (r"h[eé]rnia.*disc(?:o|al).*l4[\s\-/]?l5", "M51.1", 0.98),
            (r"h[eé]rnia.*disc(?:o|al).*l5[\s\-/]?s1", "M51.1", 0.98),
            (r"h[eé]rnia.*disc(?:o|al).*c5[\s\-/]?c6", "M50.1", 0.98),
            (r"h[eé]rnia.*disc(?:o|al)", "M51", 0.80),
            (r"protrus[aã]o.*disc(?:o|al)", "M51", 0.85),
            (r"abaulamento.*disc(?:o|al)", "M51", 0.75),
            (r"lombalgia|dor.*lombar", "M54.5", 0.90),
            (r"lumbago", "M54.4", 0.95),
            (r"ci[aá]tica|ciatalgia", "M54.3", 0.95),
            (r"lomboci[aá]tica", "M54.4", 0.95),
            (r"cervicalgia|dor.*cervical", "M54.2", 0.90),
            (r"dorsalgia|dor.*(?:nas\s)?costas", "M54", 0.85),

            # =================================================================
            # LESÕES ARTICULARES E LIGAMENTARES
            # =================================================================
            (r"ruptura.*menisco", "S83.2", 0.95),
            (r"les[aã]o.*menisco", "S83.2", 0.90),
            (r"ruptura.*ligamento.*cruzado.*anterior|lca", "S83.5", 0.95),
            (r"ruptura.*ligamento.*cruzado.*posterior|lcp", "S83.5", 0.95),
            (r"ruptura.*ligamento.*cruzado", "S83.5", 0.90),
            (r"entorse.*joelho", "S83", 0.85),
            (r"entorse.*tornozelo", "S93", 0.90),
            (r"luxa[çc][aã]o.*ombro", "S43.0", 0.95),
            (r"luxa[çc][aã]o.*joelho", "S83.1", 0.90),
            (r"luxa[çc][aã]o.*tornozelo", "S93.0", 0.90),

            # =================================================================
            # LESÕES DO OMBRO
            # =================================================================
            (r"(?:ruptura|les[aã]o).*manguito.*rotador", "M75.1", 0.95),
            (r"tendin(?:ite|opatia).*manguito.*rotador", "M75.1", 0.90),
            (r"s[ií]ndrome.*impacto.*ombro", "M75.1", 0.85),
            (r"capsulite.*adesiva|ombro.*congelado", "M75.0", 0.95),
            (r"tendinite.*calc[aá]ria.*ombro", "M75.3", 0.95),
            (r"bursite.*ombro", "M75.5", 0.90),

            # =================================================================
            # SÍNDROMES COMPRESSIVAS
            # =================================================================
            (r"s[ií]ndrome.*t[uú]nel.*carp(?:o|al)", "G56.0", 0.98),
            (r"compress[aã]o.*nervo.*mediano", "G56.0", 0.90),
            (r"s[ií]ndrome.*canal.*cubital", "G56.2", 0.95),
            (r"compress[aã]o.*nervo.*ulnar", "G56.2", 0.90),
            (r"compress[aã]o.*nervo.*radial", "G56.3", 0.90),
            (r"compress[aã]o.*nervo.*ci[aá]tico", "G57.0", 0.90),
            (r"compress[aã]o.*nervo.*fibular", "G57.3", 0.90),

            # =================================================================
            # EPICONDILITES E TENDINITES
            # =================================================================
            (r"epicondilite.*lateral|cotovelo.*tenista", "M77.1", 0.95),
            (r"epicondilite.*medial|cotovelo.*golfista", "M77.0", 0.95),
            (r"epicondilite", "M77.1", 0.80),
            (r"tendin(?:ite|opatia).*cotovelo", "M77", 0.85),
            (r"tendin(?:ite|opatia).*ombro", "M75.3", 0.85),
            (r"tenossinovite.*punho", "M65.8", 0.85),
            (r"dedo.*gatilho", "M65.3", 0.95),
            (r"(?:tendin|tenossinov)ite.*de.*quervain", "M65.4", 0.98),

            # =================================================================
            # ARTROSES E DEGENERAÇÕES
            # =================================================================
            (r"(?:artrose|gonartrose).*joelho", "M17", 0.95),
            (r"(?:artrose|coxartrose).*quadril", "M16", 0.95),
            (r"artrose.*coluna", "M47", 0.85),
            (r"artrose.*ombro", "M19.0", 0.85),
            (r"degenera[çc][aã]o.*disc(?:o|al)", "M51.3", 0.85),
            (r"espondilose", "M47", 0.90),
            (r"espondiloartrose", "M47", 0.90),

            # =================================================================
            # SEQUELAS
            # =================================================================
            (r"sequela.*(?:de\s)?traum(?:a|atismo).*cabe[çc]a", "T90", 0.90),
            (r"sequela.*(?:de\s)?traum(?:a|atismo).*pesco[çc]o", "T91", 0.90),
            (r"sequela.*(?:de\s)?traum(?:a|atismo).*membro.*superior", "T92", 0.90),
            (r"sequela.*(?:de\s)?traum(?:a|atismo).*membro.*inferior", "T93", 0.90),
            (r"sequela.*(?:de\s)?traum(?:a|atismo).*coluna", "T91", 0.85),
            (r"sequela.*(?:de\s)?fratura", "T93", 0.75),  # Genérico

            # =================================================================
            # TRANSTORNOS MENTAIS
            # =================================================================
            (r"depress[aã]o.*maior|epis[oó]dio.*depressivo", "F32", 0.90),
            (r"depress[aã]o.*recorrente", "F33", 0.95),
            (r"transtorno.*ansiedade|ansioso", "F41", 0.85),
            (r"s[ií]ndrome.*p[aâ]nico", "F41.0", 0.90),
            (r"(?:tept|ptsd)|estresse.*p[oó]s[\s\-]?traum[aá]tico", "F43.1", 0.95),
            (r"transtorno.*adapta[çc][aã]o", "F43.2", 0.90),

            # =================================================================
            # OUTROS PADRÕES COMUNS
            # =================================================================
            (r"politrauma|traum(?:a|atismo).*m[uú]ltipl", "T07", 0.85),
            (r"contus[aã]o.*cerebral", "S06", 0.90),
            (r"traum(?:a|atismo).*craniano|tce", "S06", 0.85),
            (r"pneumoconiose", "J64", 0.95),
            (r"silicose", "J62", 0.95),
            (r"asbestose", "J61", 0.95),
            (r"perda.*auditiva|hipoacusia", "H90", 0.85),
            (r"surdez.*ocupacional", "H83.3", 0.90),
        ]

        # Mapeamento de termos anatômicos para contexto
        self.anatomic_context = {
            "coluna": ["M40-M54", "S32", "T91"],
            "joelho": ["M17", "M23", "S83"],
            "ombro": ["M75", "S43", "S42"],
            "punho": ["G56.0", "S62", "S63"],
            "tornozelo": ["S82.6", "S93"],
            "quadril": ["M16", "S72", "S73"],
        }

    def infer_cids(self, text: str, max_results: int = 3) -> List[Dict[str, any]]:
        """
        Infere possíveis CIDs baseado no texto fornecido.

        Args:
            text: Texto contendo diagnósticos ou descrições médicas
            max_results: Número máximo de CIDs a retornar

        Returns:
            Lista de dicionários com CIDs inferidos e confiança:
            [{
                "codigo": "M51.1",
                "descricao": "Transtornos de discos lombares com radiculopatia",
                "confianca": 0.95,
                "base_inferencia": "hérnia discal lombar L4-L5",
                "metodo": "pattern_matching"
            }]
        """
        text_lower = text.lower()
        results = []
        seen_cids = set()

        # Estratégia 1: Pattern Matching (mais precisa)
        for pattern, cid_code, confidence in self.pattern_mappings:
            match = re.search(pattern, text_lower)
            if match and cid_code not in seen_cids:
                cid_info = self.validator.get_info(cid_code)
                if cid_info:
                    results.append({
                        "codigo": cid_code,
                        "descricao": cid_info["descricao"],
                        "confianca": confidence,
                        "base_inferencia": match.group(0),
                        "metodo": "pattern_matching"
                    })
                    seen_cids.add(cid_code)

        # Estratégia 2: Busca por Keywords (média precisão)
        if len(results) < max_results:
            # Extrair palavras-chave médicas do texto
            medical_terms = self._extract_medical_terms(text_lower)

            for term in medical_terms:
                if len(results) >= max_results:
                    break

                # Buscar CIDs por palavra-chave
                matches = self.validator.search_by_keyword(term, limit=2)
                for cid_match in matches:
                    if cid_match["codigo"] not in seen_cids:
                        results.append({
                            "codigo": cid_match["codigo"],
                            "descricao": cid_match["descricao"],
                            "confianca": 0.70,  # Menor confiança para keyword matching
                            "base_inferencia": f"palavra-chave: {term}",
                            "metodo": "keyword_matching"
                        })
                        seen_cids.add(cid_match["codigo"])
                        break

        # Ordenar por confiança
        results.sort(key=lambda x: x["confianca"], reverse=True)

        return results[:max_results]

    def _extract_medical_terms(self, text: str) -> List[str]:
        """
        Extrai termos médicos relevantes do texto.

        Args:
            text: Texto em lowercase

        Returns:
            Lista de termos médicos encontrados
        """
        # Termos médicos comuns para busca
        medical_keywords = [
            "fratura", "luxação", "entorse", "ruptura", "lesão",
            "hérnia", "protrusão", "artrose", "tendinite", "bursite",
            "síndrome", "compressão", "lombalgia", "cervicalgia", "ciática",
            "sequela", "trauma", "contusão", "ferimento", "dor",
            "inflamação", "degeneração", "deformidade", "limitação"
        ]

        found_terms = []
        for keyword in medical_keywords:
            if keyword in text:
                found_terms.append(keyword)

        return found_terms

    def infer_from_sequelas(self, sequelas: List[str]) -> Optional[str]:
        """
        Infere CID baseado em lista de sequelas.

        Args:
            sequelas: Lista de sequelas descritas

        Returns:
            CID mais provável ou None
        """
        if not sequelas:
            return None

        # Concatenar sequelas em texto único
        sequelas_text = " ".join(sequelas).lower()

        # Tentar inferir usando o método principal
        results = self.infer_cids(sequelas_text, max_results=1)

        if results:
            return results[0]["codigo"]

        # Fallback: verificar região anatômica afetada
        if "inferior" in sequelas_text:
            return "T93"  # Sequelas de traumatismo do membro inferior
        elif "superior" in sequelas_text:
            return "T92"  # Sequelas de traumatismo do membro superior
        elif "coluna" in sequelas_text or "lombar" in sequelas_text:
            return "T91"  # Sequelas de traumatismo do tronco

        return None

    def validate_inferred_cid(self, cid: str) -> Dict[str, any]:
        """
        Valida um CID inferido usando o validador.

        Args:
            cid: Código CID inferido

        Returns:
            Resultado da validação com informações do CID
        """
        return self.validator.validate_and_suggest(cid)


# Instância global do motor de inferência
_inference_engine: Optional[CIDInferenceEngine] = None


def get_inference_engine() -> CIDInferenceEngine:
    """
    Retorna instância singleton do motor de inferência.

    Returns:
        Instância do CIDInferenceEngine
    """
    global _inference_engine
    if _inference_engine is None:
        _inference_engine = CIDInferenceEngine()
    return _inference_engine


def infer_cid_from_text(text: str, max_results: int = 3) -> List[Dict[str, any]]:
    """
    Função conveniente para inferir CIDs de um texto.

    Args:
        text: Texto contendo diagnósticos
        max_results: Número máximo de resultados

    Returns:
        Lista de CIDs inferidos com confiança
    """
    engine = get_inference_engine()
    return engine.infer_cids(text, max_results)