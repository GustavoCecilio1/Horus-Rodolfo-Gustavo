"""
Transformador de Sequelas - Sistema Hórus V3.8+

REFATORAÇÃO: 04/11/2025 00:30
Autor: Refatoração modular do ConclusionAgent original
Linhas: ~180 (extraído de conclusion_agent.py linhas 811-953)

Responsabilidades:
- Transformar sequelas treatment-based → functional-based
- Formatar lista de sequelas em parágrafo profissional
- Aplicar regras do perito (GUIA MELHORIAS LAUDOS.pdf - Seção 7)

Regras Críticas do Perito:
❌ PROIBIDO: definir por tratamento (ex: "material de osteossíntese")
❌ PROIBIDO: definir apenas por sintoma (ex: "dor ao esforço")
✅ CORRETO: definir funcionalmente (ex: "limitação de amplitude de movimento")

Exemplos de Transformação:
- "placa e parafusos no fêmur" → "Limitação funcional de membro inferior com redução de força muscular"
- "dor no joelho" → "Limitação funcional do joelho com dor aos movimentos"
- "submetido a cirurgia" → "Comprometimento funcional permanente"
"""


class SequelaeTransformer:
    """
    Transformador de sequelas para formato funcional pericial.

    Implementa regras aprovadas por peritos médicos especializados.
    """

    # Termos que indicam sequela já em formato funcional (não transformar)
    TERMOS_FUNCIONAIS_CORRETOS = [
        "limitação", "redução", "rigidez", "amplitude de movimento",
        "força muscular", "encurtamento", "atrofia muscular",
        "instabilidade articular", "consolidação viciosa",
        "anquilose", "pseudoartrose", "claudicação", "dismetria",
        "diminuição de força", "perda de movimento"
    ]

    # Mapeamento de material de síntese por região anatômica
    MATERIAL_SINTESE_TRANSFORMACAO = {
        "punho": "Limitação da amplitude de movimento do punho",
        "carpo": "Limitação da amplitude de movimento do punho",
        "joelho": "Limitação da amplitude de movimento do joelho",
        "ombro": "Limitação da amplitude de movimento do ombro",
        "tornozelo": "Limitação da amplitude de movimento do tornozelo",
        "cotovelo": "Limitação da amplitude de movimento do cotovelo",
        "mão": "Redução da força de preensão e limitação dos movimentos finos da mão",
        "dedo": "Redução da força de preensão e limitação dos movimentos finos da mão",
        "fêmur": "Limitação funcional de membro inferior com redução de força muscular",
        "coxa": "Limitação funcional de membro inferior com redução de força muscular",
        "tíbia": "Limitação funcional de membro inferior com redução de força muscular",
        "fíbula": "Limitação funcional de membro inferior com redução de força muscular",
        "coluna": "Limitação funcional da coluna lombar",
        "lombar": "Limitação funcional da coluna lombar",
        "vertebral": "Limitação funcional da coluna vertebral"
    }

    # Mapeamento de dor por região para transformação funcional
    DOR_TRANSFORMACAO = {
        "joelho": "Limitação funcional do joelho com dor aos movimentos",
        "ombro": "Limitação funcional do ombro com dor aos movimentos",
        "punho": "Limitação funcional do punho com dor aos movimentos",
        "cotovelo": "Limitação funcional do cotovelo com dor aos movimentos",
        "coluna": "Limitação funcional da coluna lombar",
        "lombar": "Limitação funcional da coluna lombar",
        "quadril": "Limitação funcional do quadril com dor aos movimentos"
    }

    def formatar_sequelas(self, sequelas: list[str]) -> str:
        """
        Formata lista de sequelas em parágrafo profissional.

        IMPORTANTE: Transforma sequelas definidas por tratamento em sequelas FUNCIONAIS.

        Args:
            sequelas: Lista de sequelas originais

        Returns:
            Parágrafo enumerando sequelas principais de forma funcional
        """
        # PASSO 1: Transformar sequelas de tratamento/sintoma em funcionais
        sequelas_funcionais = [self.transformar_funcional(seq) for seq in sequelas]

        # PASSO 2: Remover sequelas vazias/inválidas
        sequelas_funcionais = [s for s in sequelas_funcionais if s and s.strip()]

        if not sequelas_funcionais:
            # Fallback genérico se não houver sequelas válidas
            return (
                "As sequelas documentadas resultam em comprometimento funcional permanente "
                "da capacidade laborativa, caracterizando incapacidade parcial e definitiva."
            )

        if len(sequelas_funcionais) == 1:
            return (
                f"A sequela principal documentada consiste em {sequelas_funcionais[0].lower()}, "
                f"a qual resulta em comprometimento funcional permanente."
            )

        # Múltiplas sequelas
        intro = "As sequelas principais documentadas são: "

        sequelas_formatadas = []
        for i, seq in enumerate(sequelas_funcionais[:5], 1):  # Máximo 5 sequelas
            sequelas_formatadas.append(f"({i}) {seq.lower()}")

        if len(sequelas_funcionais) > 5:
            sequelas_formatadas.append(
                f"entre outras ({len(sequelas_funcionais) - 5} adicionais documentadas)"
            )

        lista = "; ".join(sequelas_formatadas)

        return (
            f"{intro}{lista}. Estas sequelas, em conjunto, configuram "
            f"comprometimento funcional de caráter permanente e irreversível, "
            f"impactando diretamente a capacidade laborativa."
        )

    def transformar_funcional(self, sequela: str) -> str:
        """
        Transforma sequela definida por tratamento/sintoma em sequela FUNCIONAL.

        REGRA DO PERITO (GUIA MELHORIAS LAUDOS.pdf - Seção 7, item 3.1.b):
        - ❌ PROIBIDO: definir por tratamento (ex: "material de osteossíntese")
        - ❌ PROIBIDO: definir apenas por sintoma (ex: "dor ao esforço")
        - ✅ CORRETO: definir funcionalmente (ex: "limitação de amplitude de movimento")

        Args:
            sequela: sequela original (pode ser por tratamento ou sintoma)

        Returns:
            sequela transformada em definição funcional
        """
        sequela_lower = sequela.lower()

        # =====================================================================
        # CATEGORIA 1: SEQUELAS DEFINIDAS POR TRATAMENTO (PROIBIDO)
        # =====================================================================

        # Material de osteossíntese/síntese
        if any(termo in sequela_lower for termo in [
            "material de osteossíntese", "material de síntese",
            "placa e parafusos", "placa", "parafuso",
            "fixação interna", "haste intramedular",
            "implante", "prótese"
        ]):
            # Tentar inferir região anatômica
            for regiao, transform in self.MATERIAL_SINTESE_TRANSFORMACAO.items():
                if regiao in sequela_lower:
                    return transform

            # Genérico se não conseguir identificar região
            return "Limitação funcional decorrente de alterações anatômicas consolidadas"

        # Cirurgia como sequela
        if any(termo in sequela_lower for termo in [
            "submetido a cirurgia", "submetida a cirurgia",
            "realizada cirurgia", "paciente operado"
        ]):
            # Cirurgia não é sequela - transformar em genérico funcional
            return "Comprometimento funcional permanente"

        # =====================================================================
        # CATEGORIA 2: SEQUELAS APENAS POR SINTOMA (PROIBIDO ISOLADAMENTE)
        # =====================================================================

        # Dor como única definição (frases curtas)
        if sequela_lower.startswith("dor") and len(sequela.split()) <= 4:
            # "Dor no joelho" → transformar em funcional
            for regiao, transform in self.DOR_TRANSFORMACAO.items():
                if regiao in sequela_lower:
                    return transform

            # Genérico se não identificar região
            return "Comprometimento funcional com dor aos esforços"

        # =====================================================================
        # CATEGORIA 3: SEQUELAS JÁ FUNCIONAIS (MANTER)
        # =====================================================================

        # Termos funcionais já corretos - apenas retornar
        if any(termo in sequela_lower for termo in self.TERMOS_FUNCIONAIS_CORRETOS):
            # Sequela já está em formato funcional - retornar como está
            return sequela

        # =====================================================================
        # CATEGORIA 4: FALLBACK GENÉRICO
        # =====================================================================

        # Se não identificou nenhum padrão, retornar genérico funcional
        return f"Comprometimento funcional relacionado a {sequela.lower()}"

    def validar_transformacao(self, sequela_original: str, sequela_transformada: str) -> list[str]:
        """
        Valida se transformação foi adequada (QC interno).

        Returns:
            Lista de warnings (vazia se OK)
        """
        warnings = []

        if not sequela_transformada or not sequela_transformada.strip():
            warnings.append("Sequela transformada vazia")

        # Checar se ainda contém termos proibidos
        proibidos_tratamento = [
            "material de", "placa", "parafuso", "fixação", "prótese", "implante"
        ]

        sequela_trans_lower = sequela_transformada.lower()
        for termo in proibidos_tratamento:
            if termo in sequela_trans_lower:
                warnings.append(f"Sequela transformada ainda contém termo proibido: '{termo}'")

        # Checar se é apenas sintoma sem aspecto funcional
        if sequela_trans_lower.startswith("dor ") and "limitação" not in sequela_trans_lower:
            warnings.append("Sequela transformada define apenas sintoma sem aspecto funcional")

        return warnings

    def extrair_sequelas_principais(self, sequelas: list[str], max_count: int = 3) -> list[str]:
        """
        Extrai sequelas principais (max 3) já transformadas.

        Args:
            sequelas: Lista completa de sequelas
            max_count: Número máximo de sequelas a retornar

        Returns:
            Lista com até max_count sequelas transformadas
        """
        sequelas_funcionais = [self.transformar_funcional(seq) for seq in sequelas]
        sequelas_funcionais = [s for s in sequelas_funcionais if s and s.strip()]

        return sequelas_funcionais[:max_count]
