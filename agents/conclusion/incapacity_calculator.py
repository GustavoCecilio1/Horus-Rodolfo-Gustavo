"""
Calculadora de Grau de Incapacidade - Sistema Hórus V3.8+

REFATORAÇÃO: 04/11/2025 00:20
Autor: Refatoração modular do ConclusionAgent original
Linhas: ~200 (extraído de conclusion_agent.py linhas 206-422)

Responsabilidades:
- Calcular grau de incapacidade (padrão conservador ARTEMIS)
- Avaliar demanda biomecânica da profissão
- Avaliar gravidade de sequelas específicas
- Retornar faixa percentual + justificativa técnica

Padrão Conservador ARTEMIS:
- CAP máximo: 50% (credibilidade jurídica)
- Pontuação reduzida em ~50% vs. versão agressiva
- Faixas: leve (<20%), moderada (20-35%), moderada-grave (35-50%)
"""

from typing import Any


class IncapacityCalculator:
    """
    Calculadora conservadora de grau de incapacidade laboral.

    Segue padrão ARTEMIS aprovado por peritos médicos.
    """

    # Constantes de configuração
    CAP_MAXIMO_ARTEMIS = 50  # Máximo 50% para credibilidade
    SCORE_MAX_SEQUELAS = 25  # 7% por sequela, máx 25%
    SCORE_MAX_LIMITACOES = 15  # 5% por limitação, máx 15%
    SCORE_MAX_GRAVIDADE = 15  # Baseado em sequelas específicas

    # Classificações de profissões por demanda física
    PROFISSOES_ALTA_DEMANDA = [
        'agricultor', 'pedreiro', 'servente', 'operário', 'motorista',
        'mecânico', 'carpinteiro', 'eletricista', 'encanador', 'montador',
        'estivador', 'carregador', 'gari', 'segurança', 'vigilante',
        'trabalhador rural', 'lavrador', 'serviços gerais'
    ]

    PROFISSOES_DEMANDA_MODERADA = [
        'cozinheiro', 'garçom', 'vendedor', 'auxiliar', 'atendente',
        'operador', 'técnico', 'enfermeiro', 'fisioterapeuta'
    ]

    PROFISSOES_BAIXA_DEMANDA = [
        'contador', 'advogado', 'médico', 'professor', 'secretário',
        'administrador', 'analista', 'programador', 'designer'
    ]

    # Sequelas graves e suas pontuações (versão conservadora)
    SEQUELAS_GRAVES = {
        'amputação': 15,
        'anquilose': 12,
        'pseudoartrose': 12,
        'osteomielite': 10,
        'artrodese': 9,
        'consolidação viciosa': 8,
        'neuropatia': 7,
        'síndrome dolorosa': 6,
        'limitação severa': 7,
        'claudicação': 6,
        'encurtamento': 5,
        'atrofia muscular': 5,
        'rigidez articular': 6,
        'instabilidade': 6,
        'perda de movimento': 5,
        'dor crônica': 5,
        'dismetria': 5,  # NOVO: adicionado para casos como Haroldo
        'material de síntese': 4  # NOVO: presença de placa/parafusos
    }

    def calcular_grau_incapacidade(
        self,
        profissao: str,
        sequelas: list[str],
        limitacoes: list[str]
    ) -> dict[str, Any]:
        """
        Calcula grau de incapacidade baseado em múltiplos fatores.

        Args:
            profissao: Profissão do periciando
            sequelas: Lista de sequelas documentadas
            limitacoes: Lista de limitações funcionais

        Returns:
            dict com:
                - min: Grau mínimo (%)
                - max: Grau máximo (%)
                - medio: Grau médio (%)
                - faixa: String formatada "X% a Y%"
                - categoria: leve | moderada | moderada-grave | grave
                - justificativa: Texto explicativo
        """
        # Score base por número de sequelas (reduzido para conservadorismo)
        score_sequelas = min(len(sequelas) * 7, self.SCORE_MAX_SEQUELAS)

        # Score por limitações funcionais (reduzido)
        score_limitacoes = min(len(limitacoes) * 5, self.SCORE_MAX_LIMITACOES)

        # Score por demanda profissional (ajustado)
        score_profissao = self._avaliar_demanda_profissional(profissao)

        # Score por gravidade de sequelas específicas (reduzido)
        score_gravidade = self._avaliar_gravidade_sequelas(sequelas)

        # Cálculo do grau médio com CAP ARTEMIS de 50%
        grau_medio_raw = score_sequelas + score_limitacoes + score_profissao + score_gravidade
        grau_medio = min(grau_medio_raw, self.CAP_MAXIMO_ARTEMIS)

        # Definir faixa conservadora (±5%)
        grau_min = max(grau_medio - 5, 10)
        grau_max = min(grau_medio + 5, self.CAP_MAXIMO_ARTEMIS)

        # Classificação e justificativa
        categoria, justificativa = self._classificar_incapacidade(grau_medio)

        return {
            'min': grau_min,
            'max': grau_max,
            'medio': grau_medio,
            'faixa': f"{grau_min}% a {grau_max}%",
            'categoria': categoria,
            'justificativa': justificativa
        }

    def _avaliar_demanda_profissional(self, profissao: str) -> int:
        """
        Avalia demanda física da profissão (versão conservadora ARTEMIS).

        Returns:
            Score de 0-12% baseado em demanda biomecânica
        """
        profissao_lower = profissao.lower()

        # Alta demanda: 10-12%
        for prof in self.PROFISSOES_ALTA_DEMANDA:
            if prof in profissao_lower:
                return 11

        # Demanda moderada: 5-8%
        for prof in self.PROFISSOES_DEMANDA_MODERADA:
            if prof in profissao_lower:
                return 6

        # Baixa demanda: 0-3%
        for prof in self.PROFISSOES_BAIXA_DEMANDA:
            if prof in profissao_lower:
                return 2

        # Default: demanda moderada conservadora
        return 6

    def _avaliar_gravidade_sequelas(self, sequelas: list[str]) -> int:
        """
        Avalia gravidade específica de sequelas documentadas.

        Returns:
            Score de 0-15% baseado em gravidade clínica
        """
        if not sequelas:
            return 0

        score = 0
        sequelas_text = " ".join(sequelas).lower()

        # Identificar sequelas graves e pegar a maior pontuação
        for sequela, pontos in self.SEQUELAS_GRAVES.items():
            if sequela in sequelas_text:
                score = max(score, pontos)

        return min(score, self.SCORE_MAX_GRAVIDADE)

    def _classificar_incapacidade(self, grau_medio: int) -> tuple[str, str]:
        """
        Classifica incapacidade e gera justificativa técnica.

        Returns:
            (categoria, justificativa)
        """
        if grau_medio < 20:
            return (
                "leve",
                "limitações funcionais discretas que permitem adaptação com restrições específicas"
            )
        elif grau_medio < 35:
            return (
                "moderada",
                "comprometimento significativo para atividades que exigem esforço físico moderado"
            )
        elif grau_medio < 50:
            return (
                "moderada-grave",
                "comprometimento acentuado das funções biomecânicas essenciais à profissão"
            )
        else:  # grau_medio == 50 (CAP)
            return (
                "grave",
                "limitações funcionais importantes que reduzem substancialmente a capacidade laborativa"
            )

    def validar_calculo(self, resultado: dict[str, Any]) -> list[str]:
        """
        Valida resultado do cálculo (QC interno).

        Returns:
            Lista de erros encontrados (vazia se OK)
        """
        erros = []

        if resultado['min'] < 10:
            erros.append("Grau mínimo abaixo de 10% (não justifica auxílio-acidente)")

        if resultado['max'] > self.CAP_MAXIMO_ARTEMIS:
            erros.append(f"Grau máximo acima do CAP ARTEMIS ({self.CAP_MAXIMO_ARTEMIS}%)")

        if resultado['min'] > resultado['max']:
            erros.append("Grau mínimo maior que máximo (erro lógico)")

        if not resultado['justificativa']:
            erros.append("Justificativa ausente")

        return erros
