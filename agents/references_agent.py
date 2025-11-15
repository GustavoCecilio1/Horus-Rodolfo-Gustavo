"""Agente gerador da seção REFERÊNCIAS BIBLIOGRÁFICAS."""
from .base_agent import BaseAgent, AgentResult


class ReferencesAgent(BaseAgent):
    """Gera seção de Referências Bibliográficas médicas."""

    def __init__(self, config=None):
        super().__init__(name="ReferencesGenerator", config=config)

    def process(self, input_data) -> AgentResult:
        """
        Gera seção de referências bibliográficas médicas.

        Args:
            input_data: Pode ser None ou MedicalData (não usado nesta versão)

        Returns:
            AgentResult com texto das referências
        """
        references = """1. BRASIL. Lei nº 8.213, de 24 de julho de 1991. Dispõe sobre os Planos de Benefícios da Previdência Social e dá outras providências. Diário Oficial da União, Brasília, DF, 25 jul. 1991.

2. BRASIL. Decreto nº 3.048, de 6 de maio de 1999. Aprova o Regulamento da Previdência Social, e dá outras providências. Diário Oficial da União, Brasília, DF, 7 mai. 1999.

3. HEBERT, S.; BARROS FILHO, T. E. P. Ortopedia e Traumatologia: Princípios e Prática. 5ª ed. Porto Alegre: Artmed, 2017.

4. SOCIEDADE BRASILEIRA DE ORTOPEDIA E TRAUMATOLOGIA. Diretrizes para o tratamento de lesões ortopédicas traumáticas. São Paulo: SBOT, 2019.

5. MENDES, R. Patologia do Trabalho. 3ª ed. São Paulo: Atheneu, 2013.

6. ORGANIZAÇÃO MUNDIAL DA SAÚDE. Classificação Estatística Internacional de Doenças e Problemas Relacionados à Saúde (CID-10). 10ª revisão. São Paulo: EDUSP, 2017.

7. CONSELHO FEDERAL DE MEDICINA. Resolução CFM nº 1.488/1998. Dispõe sobre normas específicas para médicos que atendam o trabalhador. Brasília: CFM, 1998."""

        return AgentResult(
            success=True,
            data=references,
            metadata={
                "palavras": len(references.split()),
                "num_referencias": 7
            }
        )
