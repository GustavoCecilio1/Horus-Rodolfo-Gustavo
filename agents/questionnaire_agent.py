"""
Agente de Resposta a Quesitos Judiciais.

Responde aos 10 quesitos padrão de perícias de auxílio-acidente,
fundamentando cada resposta nos dados documentados do laudo.
"""

import os
import re
from typing import Any
from anthropic import Anthropic
from dotenv import load_dotenv

from .base_agent import BaseAgent, AgentResult
from .claude_extractor_agent import MedicalData
from utils.text_sanitization import resolve_profession

load_dotenv()


class QuestionnaireAgent(BaseAgent):
    """
    Agente que responde quesitos médico-periciais padrão.

    IMPORTANTE: Respostas sempre PRÓ-PERICIANDO (favoráveis ao paciente),
    mas fundamentadas em dados documentados e com rigor técnico.
    """

    # Quesitos padrão de perícias de auxílio-acidente
    QUESITOS_PADRAO = [
        "O periciando é portador de lesão ou perturbação funcional que implique redução de sua capacidade para o trabalho?",
        "A redução da capacidade laborativa é permanente?",
        "A lesão ou doença decorre de acidente de trabalho ou exposição ocupacional?",
        "A lesão ou doença provocou redução da capacidade para o trabalho habitual?",
        "Qual o percentual estimado de redução da capacidade laborativa?",
        "A lesão ou doença impede completamente a atividade habitual?",
        "A lesão ou doença inabilita para outras atividades profissionais?",
        "Havia incapacidade entre a cessação do benefício administrativo e a perícia atual?",
        "A incapacidade é suscetível de recuperação?",
        "A lesão ou doença se enquadra no Anexo III do Decreto 3.048/99?"
    ]

    def __init__(self, config: dict[str, Any] | None = None):
        super().__init__(name="QuestionnaireResponder", config=config)

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY não encontrada no .env")

        self.client = Anthropic(api_key=api_key)
        self.model = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-latest")
        self.max_tokens = int(os.getenv("CLAUDE_MAX_TOKENS_GENERATION", "8192"))
        self.temperature = float(os.getenv("CLAUDE_TEMPERATURE", "0.3"))

    def process(self, input_data: dict[str, Any]) -> AgentResult:
        """
        Gera seção de respostas aos quesitos judiciais.

        Args:
            input_data: Dicionário contendo:
                - medical_data: MedicalData estruturado
                - laudo_sections: dict com seções já geradas (histórico, exame, discussão)

        Returns:
            AgentResult com texto da seção de quesitos
        """
        try:
            medical_data: MedicalData = input_data["medical_data"]
            laudo_sections = input_data.get("laudo_sections", {})

            self.logger.info("Gerando respostas aos quesitos judiciais...")

            # Construir prompt com contexto completo do laudo
            prompt = self._build_prompt(medical_data, laudo_sections)

            # Chamar Claude API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )

            questionnaire_text = message.content[0].text.strip()

            # Remover qualquer título duplicado retornado pelo modelo
            questionnaire_text = re.sub(r'^##\s*6\..*?\n+', '', questionnaire_text, flags=re.MULTILINE)
            questionnaire_text = self._strip_leading_heading(questionnaire_text)

            self.logger.info(f"✅ Quesitos respondidos ({len(questionnaire_text)} caracteres)")
            self.logger.info(f"📊 Tokens: {message.usage.input_tokens} input + {message.usage.output_tokens} output")

            return AgentResult(
                success=True,
                data=questionnaire_text,
                metadata={
                    "palavras": len(questionnaire_text.split()),
                    "caracteres": len(questionnaire_text),
                    "num_quesitos": len(self.QUESITOS_PADRAO),
                    "tokens": {
                        "input": message.usage.input_tokens,
                        "output": message.usage.output_tokens
                    }
                }
            )

        except Exception as e:
            self.logger.error(f"Erro ao gerar quesitos: {e}")
            return AgentResult(
                success=False,
                data=None,
                error=f"Erro na geração: {str(e)}"
            )

    def _build_prompt(self, data: MedicalData, laudo_sections: dict) -> str:
        """Constrói prompt para responder quesitos."""

        # Extrair seções já geradas do laudo
        historico = laudo_sections.get("historico", "N/A")
        exame_fisico = laudo_sections.get("exame_fisico", "N/A")
        discussao = laudo_sections.get("discussao", "N/A")

        profissao = resolve_profession(data.identificacao.profissao)

        # Preparar dados estruturados
        sequelas_text = "\n".join([f"- {s}" for s in data.diagnostico.sequelas]) if data.diagnostico.sequelas else "N/A"
        limitacoes_text = "\n".join([f"- {l}" for l in data.limitacoes_funcionais]) if data.limitacoes_funcionais else "N/A"
        tratamentos_text = "\n".join([f"- {t}" for t in data.tratamentos]) if data.tratamentos else "N/A"

        # Listar quesitos numerados
        quesitos_list = "\n".join([f"Q{i+1}. {q}" for i, q in enumerate(self.QUESITOS_PADRAO)])

        return f"""Você é um perito médico judicial especialista em laudos periciais de auxílio-acidente.

Sua missão é responder aos 10 QUESITOS MÉDICO-PERICIAIS PADRÃO de forma técnica, objetiva e PRÓ-PERICIANDO (favorável ao paciente).

CONTEXTO DO LAUDO JÁ GERADO:

- Nome: {data.identificacao.nome}
- Profissão: {profissao}
- Idade Atual: {data.identificacao.idade_atual} anos
- Idade na Época: {data.identificacao.idade_epoca_acidente} anos
- CID Principal: {data.diagnostico.cid_principal or 'Não especificado'}
- Data do Acidente: {data.acidente.data or 'Não especificada'}

- Sequelas Documentadas:
{sequelas_text}

- Limitações Funcionais:
{limitacoes_text}

- Tratamentos Realizados:
{tratamentos_text}

**SEÇÃO 3 - HISTÓRICO (do laudo):**
{historico[:1500]}...
[Histórico completo disponível no contexto]

**SEÇÃO 4 - EXAME FÍSICO (do laudo):**
{exame_fisico[:1500]}...
[Exame completo disponível no contexto]

**SEÇÃO 5 - DISCUSSÃO TÉCNICA (do laudo):**
{discussao[:1500]}...
[Discussão completa disponível no contexto]

QUESITOS A RESPONDER:

{quesitos_list}

INSTRUÇÕES CRÍTICAS PARA REDAÇÃO:

**1. FUNDAMENTAÇÃO PRÓ-PERICIANDO:**
- Trabalhe SEMPRE a favor do periciando (pró-paciente)
- Analise os fatos documentados de forma a FAVORECER o periciando
- Se houver dúvida interpretativa, opte pela interpretação FAVORÁVEL
- Objetivo: subsidiar requerimento administrativo ou ação judicial para benefício

**2. BASE DOCUMENTAL:**
- Fundamente-se APENAS em informações concretas dos documentos/contexto acima
- NÃO invente ou presuma fatos não documentados
- NÃO mencione "ausência de informações" ou "dados insuficientes"
- Se não há informação, responda com base no que é RAZOÁVEL inferir do contexto

**3. ESTILO DE REDAÇÃO:**
- Claro, objetivo e técnico
- Ponto médio entre enxuto e extravagante (evitar ser cansativo)
- Tom formal e profissional
- Cada resposta deve ter 2-4 frases (não apenas "sim/não")

**4. ESTRUTURA DE CADA RESPOSTA (FORMATO ÁRTEMIS):**
```
[número]. [Pergunta]? [Resposta direta SIM/NÃO/PARCIAL]. [Fundamentação técnica de 2-4 frases baseada nos dados do laudo]. [Referência a seção específica se relevante].
```

**IMPORTANTE:**
- Use APENAS NÚMEROS (1, 2, 3...), NÃO use "Q1", "Q2" ou "QUESITO"
- Pergunta e Resposta NO MESMO PARÁGRAFO
- NÃO separe com "R:" ou linhas em branco
- NÃO use markdown (**, ##, etc.)

**5. ORIENTAÇÕES ESPECÍFICAS POR QUESITO:**

**Questão 1 (Lesão/perturbação funcional):**
- Responda SIM se há sequelas documentadas
- Fundamente citando as sequelas e limitações do exame físico

**Questão 2 (Permanente):**
- Responda SIM se as sequelas são consolidadas/crônicas
- Fundamente mencionando tempo decorrido e natureza irreversível

**Questão 3 (Decorre de acidente):**
- Responda SIM se houver nexo causal documentado
- Fundamente citando a cronologia e tratamentos

**Questão 4 (Redução capacidade habitual):**
- Responda SIM se a profissão demanda capacidades afetadas
- Fundamente correlacionando profissão → sequelas → limitação

**Questão 5 (Percentual):**
- Forneça estimativa (ex: "30% a 50%")
- Fundamente nos achados objetivos do exame físico

**Questão 6 (Impede completamente):**
- Responda NÃO (incapacidade parcial, não total)
- Fundamente explicando que reduz mas não impede completamente

**Questão 7 (Inabilita outras atividades):**
- Responda NÃO (pode exercer outras funções menos exigentes)
- Fundamente mencionando possibilidade de reabilitação profissional

**Questão 8 (Incapacidade entre cessação e perícia):**
- Se aplicável ao caso, responda SIM
- Se não há informação sobre benefício anterior, responda "Não há elementos nos autos"

**Questão 9 (Suscetível de recuperação):**
- Responda NÃO se sequelas são permanentes/consolidadas
- Fundamente citando natureza irreversível das lesões

**Questão 10 (Anexo III Decreto 3.048/99):**
- Responda SIM se CID está no Anexo III
- Fundamente citando o CID e grupo do Anexo III

FORMATO ESPERADO DA SEÇÃO (CONFORME MODELO ÁRTEMIS):

6. QUESTÕES PERTINENTES

1. O periciando é portador de lesão ou perturbação funcional que implique redução de sua capacidade para o trabalho? Sim. O periciando apresenta sequelas consolidadas decorrentes de [especificar], conforme documentado no exame físico atual. As limitações funcionais observadas implicam em redução objetiva da capacidade laborativa, especialmente para atividades que demandam [especificar demandas da profissão].

2. A redução da capacidade laborativa é permanente? Sim. [Sua resposta fundamentada em 2-4 frases].

3. A lesão ou perturbação decorre de acidente de trabalho ou doença profissional? Sim. [Fundamentação com nexo causal].

[... continuar para todos os 10 quesitos no mesmo formato]

LEMBRE-SE: Cada questão deve ser um parágrafo único com número, pergunta e resposta juntos, SEM quebras de linha entre pergunta e resposta.

LEMBRE-SE:
- Seja PRÓ-PERICIANDO em todos os quesitos
- Fundamente tecnicamente cada resposta
- Use dados concretos do laudo/contexto
- Mantenha tom objetivo e profissional
- Cada resposta: 2-4 frases (não apenas sim/não)

AGORA RESPONDA TODOS OS QUESITOS DE FORMA COMPLETA, USANDO O FORMATO DESCRITO.
"""

    @staticmethod
    def _strip_leading_heading(texto: str) -> str:
        """Remove cabeçalho numérico inicial do texto de quesitos."""
        if not texto:
            return texto

        linhas = texto.splitlines()
        if not linhas:
            return texto

        primeira = linhas[0].strip()
        if primeira.startswith("6."):
            linhas = linhas[1:]
            while linhas and not linhas[0].strip():
                linhas.pop(0)
            return "\n".join(linhas).lstrip()

        return texto

    def get_questionnaire_list(self) -> list[str]:
        """Retorna lista dos quesitos padrão."""
        return self.QUESITOS_PADRAO.copy()
