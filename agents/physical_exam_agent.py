"""
Agente gerador de EXAME FÍSICO ATUAL baseado em documentação.

Gera descrição de exame físico coerente com:
- Sequelas documentadas
- Limitações funcionais descritas
- Tempo decorrido desde o acidente
- CID e diagnósticos
"""

import os
from typing import Any
from anthropic import Anthropic
from dotenv import load_dotenv

from .base_agent import BaseAgent, AgentResult
from .claude_extractor_agent import MedicalData

load_dotenv()


class PhysicalExamAgent(BaseAgent):
    """
    Gera seção de Exame Físico Atual baseado em documentação médica.

    IMPORTANTE: O exame é inferido de forma COERENTE com os dados documentados,
    mas não inventa achados que contradizem ou extrapolam os documentos.
    """

    def __init__(self, config: dict[str, Any] | None = None):
        super().__init__(name="PhysicalExamGenerator", config=config)

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY não encontrada no .env")

        self.client = Anthropic(api_key=api_key)
        self.model = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-latest")
        self.max_tokens = int(os.getenv("CLAUDE_MAX_TOKENS_GENERATION", "2048"))
        self.temperature = float(os.getenv("CLAUDE_TEMPERATURE", "0.3"))

    def process(self, input_data: MedicalData) -> AgentResult:
        """
        Gera seção de Exame Físico Atual.

        Args:
            input_data: MedicalData com dados estruturados

        Returns:
            AgentResult com texto do exame físico
        """
        try:
            data = input_data

            self.logger.info("Gerando exame físico com Claude API...")

            # Construir prompt
            prompt = self._build_prompt(data)

            # Chamar Claude API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )

            exam_text = message.content[0].text.strip()
            exam_text = self._strip_leading_heading(exam_text)

            self.logger.info(f"✅ Exame físico gerado ({len(exam_text)} caracteres)")
            self.logger.info(f"📊 Tokens: {message.usage.input_tokens} input + {message.usage.output_tokens} output")

            return AgentResult(
                success=True,
                data=exam_text,
                metadata={
                    "palavras": len(exam_text.split()),
                    "caracteres": len(exam_text),
                    "tokens": {
                        "input": message.usage.input_tokens,
                        "output": message.usage.output_tokens
                    }
                }
            )

        except Exception as e:
            self.logger.error(f"Erro ao gerar exame físico: {e}")
            return AgentResult(
                success=False,
                data=None,
                error=f"Erro na geração: {str(e)}"
            )

    def _build_prompt(self, data: MedicalData) -> str:
        """Constrói prompt para geração do exame físico."""

        sequelas_text = "\n".join([f"- {s}" for s in data.diagnostico.sequelas]) if data.diagnostico.sequelas else "N/A"
        limitacoes_text = "\n".join([f"- {l}" for l in data.limitacoes_funcionais]) if data.limitacoes_funcionais else "N/A"
        tratamentos_text = "\n".join([f"- {t}" for t in data.tratamentos]) if data.tratamentos else "N/A"

        # Extrair informações sobre lateralidade (direito/esquerdo) do histórico
        acidente_info = data.acidente.tipo or ""
        cronologia_info = " ".join([evt.evento for evt in data.cronologia]) if data.cronologia else ""
        full_context = f"{acidente_info} {cronologia_info}".lower()

        return f"""Você é um perito médico-legal experiente atuando em favor do periciando.

Escreva a seção "4. EXAME ATUAL" de um laudo pericial de auxílio-acidente.

DADOS DO CASO:
- Nome: {data.identificacao.nome}
- Idade Atual: {data.identificacao.idade_atual} anos
- CID Principal: {data.diagnostico.cid_principal or 'Não especificado'}
- Contexto do Acidente/Histórico: {full_context if full_context.strip() else 'Não especificado'}
- Sequelas Documentadas:
{sequelas_text}
- Limitações Funcionais Documentadas:
{limitacoes_text}
- Tratamentos Realizados:
{tratamentos_text}

INSTRUÇÕES CRÍTICAS:

REGRA FUNDAMENTAL - VIÉS PRÓ-PERICIANDO:
Este laudo deve ser FAVORÁVEL ao periciando. Portanto:
- NUNCA use observações entre colchetes como "[não especificado]", "[não relatado]", "[dados insuficientes]"
- NUNCA mencione ausência de informações ou limitações da avaliação
- NUNCA faça ressalvas que possam enfraquecer a argumentação
- Se não há dados sobre determinado sistema, simplesmente NÃO O MENCIONE (omita)
- SEMPRE infira informações baseadas no contexto quando razoável (ex: se histórico menciona "fratura fêmur esquerdo", o exame deve especificar lado esquerdo)

ESTILO DE REDAÇÃO (CRÍTICO):
A redação deve ser IMPESSOAL, OBJETIVA e NEUTRA, seguindo estas regras:

1. IMPESSOALIDADE:
   - Use terceira pessoa ou voz passiva/impessoal
   - PERMITIDO: "Observa-se", "Constata-se", "Paciente apresenta"
   - PROIBIDO: primeira pessoa ("Ao examinar", "Notei")

2. FOCO NO ACHADO, NÃO NA AÇÃO:
   - Descreva APENAS a condição encontrada
   - NÃO mencione o ato de examinar
   - EVITAR: "À palpação, o abdome..." / "Ao solicitar flexão..."
   - USAR: "Abdome flácido, indolor." / "Flexão do joelho limitada a 90 graus."

3. DESCRITIVA E FACTUAL:
   - Limite-se a descrever estado físico, movimentos, sinais
   - Sem verbos que denotem ação pericial
   - Apresente achados como FATOS CONSTATADOS

4. FORMATAÇÃO:
   - NÃO use asteriscos para negrito (** ou *)
   - Subtítulos simples: "Estado Geral:" não "**Estado Geral:**"
   - Evite jargão excessivo - escreva para ser compreendido por leigos

LATERALIDADE:
- Se o histórico mencionar "direito/direita/D", use "direito/direita" no exame
- Se o histórico mencionar "esquerdo/esquerda/E", use "esquerdo/esquerda" no exame
- Se mencionar estruturas bilaterais ou sem especificação clara, use termo genérico (ex: "membros inferiores")

INSTRUÇÕES TÉCNICAS:

1. Base Documental:
   - Descreva achados COERENTES com as sequelas e limitações documentadas
   - NÃO invente achados que contradizem os documentos
   - Se não há informação suficiente sobre determinado sistema, simplesmente OMITA (não mencione)

2. Estrutura do Exame (FOCO ESTRITO NA SEQUELA):
   - Estado Geral (aparência, nutrição, hidratação, consciência, marcha se relevante)
   - Exame Específico do Membro/Sistema Acometido (FOCO EXCLUSIVO nas sequelas)
   
   PROIBIÇÃO ABSOLUTA (GUIA PERITO - Anexo B):
   - É VEDADO incluir avaliação de "Outros Sistemas" (cardiovascular, respiratório, 
     abdominal, neurológico central) que não tenham relação direta com a sequela.
   - O laudo de auxílio-acidente deve focar ESTRITAMENTE no objeto da perícia: 
     a sequela funcional do membro afetado.

3. Achados Positivos (baseados em documentos):
   - Se há sequela de fratura → descrever cicatriz cirúrgica, limitação de amplitude
   - Se há limitação funcional → descrever déficit específico (força, mobilidade, marcha)
   - Se há dor crônica documentada → mencionar em manobras semiológicas
   - Usar terminologia médica adequada (ADM, força muscular em escala MRC: X/5, atrofia, etc.)
   - CRÍTICO: Força muscular sempre em formato X/5 (ex: "3/5", "4/5")
   - PROIBIDO ABSOLUTO: NUNCA usar algarismos romanos (exemplo proibido: III/V ou IV/V)

4. Tom e Linguagem:
   - Descritivo e objetivo (como se estivesse examinando o paciente)
   - PRÓ-PERICIANDO: evidenciar claramente as limitações funcionais
   - Sem dramatização mas sem minimizar as sequelas
   
   PROIBIÇÃO DE CONCLUSÃO (CRÍTICO - GUIA PERITO Anexo B, item 2.e):
   - É TERMINANTEMENTE VEDADO incluir parágrafos conclusivos sobre:
     * "comprometimento da capacidade laboral"
     * "impacto na profissão"
     * "inviabilização do trabalho"
   - A Seção 4 APENAS DESCREVE os achados físicos
   - A correlação com trabalho pertence EXCLUSIVAMENTE à Seção 5 (Discussão)

5. Coerência Temporal:
   - Considerar que é exame atual (tempo decorrido desde acidente)
   - Sequelas consolidadas (não agudas)
   - Sinais de cronicidade se aplicável

FORMATO ESPERADO (CONFORME MODELO ÁRTEMIS - José Pereira Rodrigues):

4. EXAME DO PERICIANDO

CORREÇÃO FASE 2.2: Use bullets "●" antes de CADA sub-seção conforme modelo Ártemis:

● Estado Geral: [Descrição breve: aspecto geral, estado nutricional, marcha (se relevante)]

● Marcha e Postura: [Se relevante - descrever alterações posturais, claudicação]

● [Nome do Membro/Região Afetada]: [Descrição DETALHADA e FOCADA:
 - Inspeção (cicatrizes, atrofias, deformidades)
 - Palpação (dor, crepitação, pontos dolorosos)
 - Amplitude de Movimento (graus, comparação com normalidade)
 - Força Muscular (escala MRC: X/5)
 - Testes Especiais (se aplicável)]

● Aspectos Funcionais: [Limitações funcionais objetivamente observadas]

IMPORTANTE:
- SEMPRE iniciar cada sub-seção com bullet "●" (não usar "**" ou outros)
- Após o bullet, o título da sub-seção em negrito (sem asteriscos no texto)
- SEM mencionar "Outros Sistemas"

EXEMPLOS DE REDAÇÃO CORRETA (FORMATO ÁRTEMIS - COM BULLETS):

EXEMPLO 1 - Membro Inferior (CORRETO):
"● Estado Geral: Bom estado geral, lúcido e orientado.

● Marcha e Postura: Deambulação realizada com lentidão, adotando posição antálgica (postura de defesa contra a dor) em leve flexão de tronco. Refere dificuldade severa de locomoção, permanecendo longos períodos deitado.

● Coluna Vertebral (Lombar e Cervical): Refere dor intensa (10/10) e diária na região lombar, descrita como "latejante e paralisante". A dor se estende à região cervical. À inspeção e palpação, constata-se dor importante na região dorso-lombar com contratura moderada da musculatura paravertebral. Os movimentos de flexo-extensão e lateralização da coluna lombar estão limitados pela dor.

● Membros Inferiores: Presença de irradiação da dor lombar para membros inferiores. Relata que "as pernas travam", especialmente após ortostatismo (permanecer em pé) ou ao ficar sentado por períodos prolongados, sugerindo comprometimento radicular."

EXEMPLO 2 - Membro Superior (CORRETO):
"● Estado Geral: Bom estado geral, lúcido, orientado e cooperativo.

● Membro Superior Esquerdo: Presença de cicatriz cirúrgica de 8cm em região do punho esquerdo. Restrição da amplitude de movimento: flexão palmar alcança 45° (valores normais: 80°), extensão atinge 40° (valores normais: 70°). Força de preensão palmar 4/5. Algia aos movimentos extremos do punho.

● Aspectos Funcionais: Capacidade manual reduzida em membro superior esquerdo para atividades de força e precisão."

EXEMPLOS INCORRETOS (NÃO FAZER):
❌ "À palpação, observei dor..." (menciona ação do examinador)
❌ "Ao solicitar flexão do joelho..." (foco na ação, não no achado)
❌ "encurtamento do membro inferior [lado não especificado]" (ressalvas)
❌ "[Não relatado alterações]" (menção a dados faltantes)
❌ "Obs.: Avaliação limitada pela ausência de..." (enfraquece argumentação)

REGRAS CRÍTICAS FINAIS (GUIA PERITO):
- Seja OBJETIVO e FAVORÁVEL ao periciando
- FOCO ESTRITO na sequela do membro afetado
- NÃO avalie "Outros Sistemas" (cardiovascular, respiratório, etc.)
- NÃO conclua sobre "capacidade laboral" ou "impacto na profissão"
- APENAS DESCREVA achados físicos objetivos
- OMITA sistemas sem informação relevante
- NUNCA use colchetes com observações desfavoráveis
- SEMPRE especifique lateralidade quando o histórico permitir inferência
- Força muscular: formato X/5 (nunca romano)

AGORA ESCREVA A SEÇÃO DE EXAME FÍSICO focando EXCLUSIVAMENTE no membro/região afetada:"""

    @staticmethod
    def _strip_leading_heading(text: str) -> str:
        """Remove cabeçalho numérico, caso presente, mantendo apenas o corpo."""
        if not text:
            return text

        linhas = text.splitlines()
        if not linhas:
            return text

        primeira = linhas[0].strip()
        if primeira.startswith("4."):
            linhas = linhas[1:]
            while linhas and not linhas[0].strip():
                linhas.pop(0)
            return "\n".join(linhas).lstrip()

        return text
