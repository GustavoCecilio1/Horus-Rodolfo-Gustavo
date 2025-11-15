"""
Testes para validar profissão padrão "serviços gerais".

Correção 1 do validador médico perito (Caso Haroldo, 02/Nov/2025):
"em situações onde não tem a função específica, deverá informar que
exercia a função 'serviços gerais'"
"""

import pytest
from utils.text_sanitization import resolve_profession


class TestProfessionDefault:
    """Testes para garantir que profissão não especificada retorna 'serviços gerais'."""

    def test_none_returns_servicos_gerais(self):
        """None deve retornar 'serviços gerais'."""
        assert resolve_profession(None) == "serviços gerais"

    def test_empty_string_returns_servicos_gerais(self):
        """String vazia deve retornar 'serviços gerais'."""
        assert resolve_profession("") == "serviços gerais"

    def test_nao_especificada_returns_servicos_gerais(self):
        """'não especificada' deve retornar 'serviços gerais'."""
        assert resolve_profession("não especificada") == "serviços gerais"
        assert resolve_profession("profissão não especificada") == "serviços gerais"
        assert resolve_profession("PROFISSÃO NÃO ESPECIFICADA") == "serviços gerais"

    def test_nao_informada_returns_servicos_gerais(self):
        """'não informada' deve retornar 'serviços gerais'."""
        assert resolve_profession("não informada") == "serviços gerais"
        assert resolve_profession("profissão não informada") == "serviços gerais"

    def test_desconhecida_returns_servicos_gerais(self):
        """'desconhecida' deve retornar 'serviços gerais'."""
        assert resolve_profession("desconhecida") == "serviços gerais"
        assert resolve_profession("profissão desconhecida") == "serviços gerais"

    def test_valid_profession_unchanged(self):
        """Profissões válidas devem retornar sem alteração."""
        assert resolve_profession("mecânico") == "mecânico"
        assert resolve_profession("motorista") == "motorista"
        assert resolve_profession("trabalho rural") == "trabalho rural"
        assert resolve_profession("auxiliar de serviços gerais") == "auxiliar de serviços gerais"

    def test_alias_aux_acd_rural(self):
        """Apelidos de benefício rural devem mapear para trabalhador rural."""
        assert resolve_profession("Aux acd rural") == "trabalhador rural"
        assert resolve_profession("Auxílio acidente rural") == "trabalhador rural"

    def test_whitespace_handled(self):
        """Espaços em branco devem ser tratados corretamente."""
        assert resolve_profession("  ") == "serviços gerais"
        assert resolve_profession("   não especificada   ") == "serviços gerais"
        assert resolve_profession("  motorista  ") == "motorista"


class TestProfessionConsistency:
    """Testes para garantir consistência de profissão entre agentes."""

    def test_history_agent_uses_resolve_profession(self):
        """HistoryAgentV35 deve usar resolve_profession."""
        from agents.history_agent_v3_5 import HistoryAgentV35
        import inspect

        source = inspect.getsource(HistoryAgentV35.process)
        assert "resolve_profession" in source, \
            "HistoryAgentV35 deve usar resolve_profession()"

    def test_introduction_agent_uses_resolve_profession(self):
        """IntroductionAgent deve usar resolve_profession."""
        from agents.introduction_agent import IntroductionAgent
        import inspect

        source = inspect.getsource(IntroductionAgent.process)
        assert "resolve_profession" in source, \
            "IntroductionAgent deve usar resolve_profession()"

    def test_conclusion_agent_uses_resolve_profession(self):
        """ConclusionAgent deve usar resolve_profession."""
        from agents.conclusion_agent import ConclusionAgent
        import inspect

        source = inspect.getsource(ConclusionAgent.process)
        assert "resolve_profession" in source, \
            "ConclusionAgent deve usar resolve_profession()"
