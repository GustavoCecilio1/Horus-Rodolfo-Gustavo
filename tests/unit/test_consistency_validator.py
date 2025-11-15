"""
Testes para validador de consistência entre seções.

Correção 2 do validador médico perito (Caso Haroldo, 02/Nov/2025):
Garante que profissão seja consistente entre História, Discussão e Conclusão.
"""

import pytest
from utils.consistency_validator import (
    extract_profession_from_text,
    validate_profession_consistency,
    are_professions_equivalent,
)


class TestExtractProfessionFromText:
    """Testes para extração de profissão de texto."""

    def test_extract_from_exercia_funcao(self):
        """Deve extrair profissão de 'exercia a função de X'."""
        text = "O Sr. João, 35 anos, exercia a função de motorista."
        assert extract_profession_from_text(text) == "motorista"

    def test_extract_from_trabalho(self):
        """Deve extrair profissão de 'trabalho X'."""
        text = "Conforme relatado, atuava em trabalho rural."
        assert extract_profession_from_text(text) == "rural"

    def test_extract_from_profissao(self):
        """Deve extrair profissão de 'profissão X'."""
        text = "Profissão mecânico, idade 40 anos."
        assert extract_profession_from_text(text) == "mecânico"

    def test_no_profession_found(self):
        """Deve retornar None se não encontrar profissão."""
        text = "O periciando foi avaliado conforme documentação médica."
        assert extract_profession_from_text(text) is None

    def test_empty_text(self):
        """Deve retornar None para texto vazio."""
        assert extract_profession_from_text("") is None
        assert extract_profession_from_text(None) is None


class TestValidateProfessionConsistency:
    """Testes para validação de consistência de profissão."""

    def test_consistent_profession_all_sections(self):
        """Profissão idêntica em todas as seções deve ser válida."""
        history = "O Sr. João, exercia a função de motorista."
        discussion = "O periciando atua como motorista."
        conclusion = "Para a função de motorista, há redução laboral."

        result = validate_profession_consistency(history, discussion, conclusion)

        assert result["is_valid"] is True
        assert result["errors"] == []
        assert result["severity"] is None

    def test_inconsistent_profession_detected(self):
        """Inconsistência deve ser detectada como BLOQUEANTE."""
        history = "O Sr. João, exercia a função de serviços gerais."
        discussion = "O periciando atua com trabalho rural."
        conclusion = "Para a função de serviços gerais, há redução."

        result = validate_profession_consistency(history, discussion, conclusion)

        assert result["is_valid"] is False
        assert len(result["errors"]) == 1
        assert "INCONSISTÊNCIA" in result["errors"][0]
        assert "rural" in result["errors"][0].lower()
        assert result["severity"] == "BLOQUEANTE"

    def test_no_profession_mentioned(self):
        """Se nenhuma profissão mencionada, não há erro."""
        history = "O periciando foi vítima de acidente."
        discussion = "Conforme documentação médica."
        conclusion = "Há redução da capacidade laboral."

        result = validate_profession_consistency(history, discussion, conclusion)

        assert result["is_valid"] is True
        assert result["errors"] == []

    def test_profession_in_only_one_section(self):
        """Profissão mencionada em apenas uma seção não é erro."""
        history = "O Sr. João, exercia a função de motorista."
        discussion = "Conforme documentação médica."
        conclusion = "Há redução da capacidade laboral."

        result = validate_profession_consistency(history, discussion, conclusion)

        assert result["is_valid"] is True
        assert result["errors"] == []

    def test_case_haroldo_scenario(self):
        """Cenário real do Caso Haroldo - deve detectar inconsistência."""
        history = "profissão não especificada"
        discussion = "o periciando atua com trabalho rural"
        conclusion = "a atividade não estava especificada"

        result = validate_profession_consistency(history, discussion, conclusion)

        assert result["is_valid"] is False
        assert result["severity"] == "BLOQUEANTE"
        # Extrator captura apenas "rural" do padrão "trabalho rural"
        assert "rural" in str(result["professions_found"].get("discussao", "")).lower()


class TestProfessionEquivalence:
    """Testes para equivalência de profissões."""

    def test_exact_match(self):
        """Profissões exatamente iguais são equivalentes."""
        assert are_professions_equivalent("motorista", "motorista") is True
        assert are_professions_equivalent("Motorista", "motorista") is True

    def test_acceptable_variations(self):
        """Variações aceitáveis devem ser consideradas equivalentes."""
        assert are_professions_equivalent("servicos gerais", "serviços gerais") is True
        assert are_professions_equivalent("motorista", "condutor") is True

    def test_different_professions(self):
        """Profissões diferentes não são equivalentes."""
        assert are_professions_equivalent("motorista", "pedreiro") is False
        assert are_professions_equivalent("trabalho rural", "serviços gerais") is False

    def test_none_values(self):
        """None values não geram inconsistência."""
        assert are_professions_equivalent(None, "motorista") is True
        assert are_professions_equivalent("motorista", None) is True
        assert are_professions_equivalent(None, None) is True
