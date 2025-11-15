"""
Agente de Discussão Técnica V2 - Geração Inteligente com Claude API.

Gera argumentação técnica PRÓ-PERICIANDO sofisticada, correlacionando:
- Profissão + demandas físicas/mentais
- Sequelas + limitações funcionais específicas
- CID + enquadramento legal (Decreto 3.048/99)
- Evidências documentais + nexo causal
"""

import os
from typing import Any
from anthropic import Anthropic
from dotenv import load_dotenv

from .base_agent import BaseAgent, AgentResult
from .claude_extractor_agent import MedicalData
from utils.text_sanitization import resolve_profession

load_dotenv()


class TechnicalDiscussionAgentV2(BaseAgent):
    """
    Gera discussão técnica elaborada e fundamentada usando Claude API.

    A discussão é SEMPRE favorável ao periciando (pró-paciente) mas mantém
    rigor técnico e credibilidade, baseando-se apenas em dados documentados.
    """

    def __init__(self, config: dict[str, Any] | None = None):
        super().__init__(name="TechnicalDiscussionV2", config=config)

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY não encontrada no .env")

        self.client = Anthropic(api_key=api_key)
        self.model = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-latest")
        self.max_tokens = int(os.getenv("CLAUDE_MAX_TOKENS_GENERATION", "2048"))
        self.temperature = float(os.getenv("CLAUDE_TEMPERATURE", "0.3"))

    def process(self, input_data: MedicalData) -> AgentResult:
        """
        Gera seção de Discussão Técnica favorável ao periciando.

        Args:
            input_data: MedicalData com dados estruturados do caso

        Returns:
            AgentResult com texto da discussão técnica
        """
        try:
            data = input_data

            self.logger.info("Gerando discussão técnica com Claude API...")

            # Construir contexto rico para o prompt
            context = self._build_context(data)

            # Construir prompt
            prompt = self._build_prompt(data, context)

            # Chamar Claude API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )

            discussion_text = message.content[0].text.strip()
            discussion_text = self._strip_leading_heading(discussion_text)

            self.logger.info(f"✅ Discussão técnica gerada ({len(discussion_text)} caracteres)")
            self.logger.info(f"📊 Tokens: {message.usage.input_tokens} input + {message.usage.output_tokens} output")

            return AgentResult(
                success=True,
                data=discussion_text,
                metadata={
                    "palavras": len(discussion_text.split()),
                    "caracteres": len(discussion_text),
                    "tokens": {
                        "input": message.usage.input_tokens,
                        "output": message.usage.output_tokens
                    }
                }
            )

        except Exception as e:
            self.logger.error(f"Erro ao gerar discussão técnica: {e}")
            return AgentResult(
                success=False,
                data=None,
                error=f"Erro na geração: {str(e)}"
            )

    def _build_context(self, data: MedicalData) -> dict[str, Any]:
        """Extrai e organiza contexto relevante dos dados."""
        return {
            "nome": data.identificacao.nome or "[NOME]",
            "profissao": resolve_profession(data.identificacao.profissao),
            "idade_epoca": data.identificacao.idade_epoca_acidente,
            "idade_atual": data.identificacao.idade_atual,
            "cid_principal": data.diagnostico.cid_principal,
            "cid_secundarios": data.diagnostico.cid_secundarios,
            "sequelas": data.diagnostico.sequelas,
            "limitacoes": data.limitacoes_funcionais,
            "tratamentos": data.tratamentos,
            "contexto_prof": data.contexto_profissional,
            "num_eventos": len(data.cronologia)
        }

    def _build_prompt(self, data: MedicalData, context: dict) -> str:
        """Constrói prompt estruturado para geração."""

        return f"""Você é um perito médico-legal especializado em laudos de auxílio-acidente, atuando em favor do periciando.

Escreva a seção "5. DISCUSSÃO TÉCNICA" de um laudo pericial favorável ao periciando (pró-paciente).

CONTEXTO DO CASO:
- Nome: {context['nome']}
- Profissão: {context['profissao']}
- Idade na época: {context['idade_epoca']} anos
- Idade atual: {context['idade_atual']} anos
- CID Principal: {context['cid_principal']}
- CIDs Secundários: {', '.join(context['cid_secundarios']) if context['cid_secundarios'] else 'N/A'}
- Sequelas: {', '.join(context['sequelas']) if context['sequelas'] else 'N/A'}
- Limitações Funcionais: {', '.join(context['limitacoes']) if context['limitacoes'] else 'N/A'}
- Tratamentos: {', '.join(context['tratamentos']) if context['tratamentos'] else 'N/A'}
- Contexto Profissional: {context['contexto_prof'] or 'N/A'}
- Eventos Cronológicos Documentados: {context['num_eventos']}

INSTRUÇÕES PARA REDAÇÃO:

1. Tom e Objetivo:
   - Argumentação PRÓ-PERICIANDO (favorável ao paciente)
   - Rigor técnico médico-legal impecável
   - Linguagem formal e objetiva
   - Basear-se APENAS em dados documentados (não inventar)

2. Estrutura Obrigatória (FORMATO ARTEMIS - SEM SUBTÍTULOS):
   - Parágrafo 1: Afirmar que há sequelas consolidadas decorrentes do acidente com documentação comprobatória
   - Parágrafo 2: Correlacionar profissão → demandas laborais → sequelas → comprometimento (TEXTO CORRIDO, SEM SUBTÍTULO "Análise Técnica:")
   - Parágrafo 3: Demonstrar nexo causal (acidente → sequela → incapacidade) (TEXTO CORRIDO, SEM SUBTÍTULO "Fundamentação Técnica:")
   - IMPORTANTE: Escrever os 3 parágrafos de forma contínua, sem nenhum subtítulo ou marcador entre eles

3. Pontos Críticos a Abordar:
   - Caracterizar a profissão de {context['profissao']} com suas demandas específicas
   - Explicar como as sequelas ({', '.join(context['sequelas'][:3]) if context['sequelas'] else 'documentadas'}) comprometem DIRETAMENTE essas atividades
   - Demonstrar que a limitação é PERMANENTE (não temporária)
   - Demonstrar que é PARCIAL mas SIGNIFICATIVA (reduz capacidade laborativa)
   - Estabelecer NEXO CAUSAL evidente entre acidente → tratamento → sequela → limitação

4. Elementos de Credibilidade:
   - Referenciar legislação (Lei 8.213/91, Decreto 3.048/99)
   - Usar terminologia médica adequada
   - Citar dados objetivos (número de eventos, tratamentos realizados)
   - Evitar generalizações vazias

5. O QUE EVITAR:
   - NÃO inventar exames ou dados não fornecidos
   - NÃO usar linguagem dramática ou emocional
   - NÃO fazer afirmações absolutas sem evidência
   - NÃO incluir conclusões (isso é seção 7)
   - NÃO usar asteriscos para formatação (** ou *)

FORMATO ESPERADO (PADRÃO ARTEMIS - SEM SUBTÍTULOS):

5. DISCUSSÃO TÉCNICA

[Parágrafo 1: Sequelas consolidadas + documentação comprobatória]

[Parágrafo 2: Correlação profissão-demandas-sequelas-comprometimento - TEXTO CONTÍNUO]

[Parágrafo 3: Nexo causal + caracterização de incapacidade parcial permanente - TEXTO CONTÍNUO]

REGRAS CRÍTICAS DE FORMATAÇÃO:
- NÃO use subtítulos como "Análise Técnica:" ou "Fundamentação Técnica:"
- NÃO use asteriscos ** para negrito
- Escreva 3 parágrafos contínuos, separados apenas por linha em branco
- Cada parágrafo deve ter 4-6 linhas de texto corrido
- Tom técnico-legal mas sem jargão excessivo

AGORA ESCREVA A SEÇÃO COMPLETA:"""

    @staticmethod
    def _strip_leading_heading(text: str) -> str:
        """Remove cabeçalho numérico indesejado do texto da discussão técnica."""
        if not text:
            return text

        linhas = text.splitlines()
        if not linhas:
            return text

        primeira = linhas[0].strip()
        if primeira.startswith("5."):
            linhas = linhas[1:]
            while linhas and not linhas[0].strip():
                linhas.pop(0)
            return "\n".join(linhas).lstrip()

        return text

    def _get_profession_demands(self, profissao: str) -> str:
        """
        Retorna descrição de demandas laborais típicas da profissão.
        (Futuramente pode ser expandido com base de conhecimento)
        """
        # Mapeamento básico de profissões comuns
        demands_map = {
            "agricultor": "esforço físico intenso, deambulação prolongada em terrenos irregulares, levantamento e transporte de cargas, movimentos repetitivos de membros superiores e inferiores",
            "pedreiro": "esforço físico intenso, trabalho em alturas, levantamento e transporte de materiais pesados, posições ortostáticas prolongadas",
            "motorista": "posição sentada prolongada, movimentos de pedais, necessidade de reflexos rápidos, atenção sustentada",
            "servente": "esforço físico considerável, levantamento e transporte de cargas, movimentos repetitivos",
            "operador": "destreza manual, coordenação motora fina, atenção sustentada",
        }

        profissao_lower = profissao.lower() if profissao else ""

        for key, demands in demands_map.items():
            if key in profissao_lower:
                return demands

        # Genérico se não encontrar
        return "esforço físico considerável, envolvendo atividades que exigem plena capacidade funcional"
