"""
Agente de Formulação de Quesitos Estratégicos.

Gera 5 quesitos técnicos precisos para serem usados pelo advogado
do periciando em processo judicial de auxílio-acidente.

OBJETIVO: Criar perguntas estratégicas que FORCEM o perito adversário
a admitir pontos favoráveis ao periciando ou se contradizer.
"""

import os
from typing import Any
from anthropic import Anthropic
from dotenv import load_dotenv

from .base_agent import BaseAgent, AgentResult
from .claude_extractor_agent import MedicalData
from utils.text_sanitization import resolve_profession

load_dotenv()


class QuestionnaireFormulationAgent(BaseAgent):
    """
    Agente que formula quesitos estratégicos PRÓ-PERICIANDO.

    IMPORTANTE: Diferente do QuestionnaireAgent (que RESPONDE quesitos),
    este agente FORMULA quesitos para o advogado usar contra o perito do INSS.

    Estratégias:
    - Perguntas fechadas que induzam respostas favoráveis
    - Solicitação de justificativa para respostas contrárias (armadilha)
    - Progressão lógica (geral → específico)
    - Fundamentação em literatura médica
    - Eliminação de redundâncias com quesitos já respondidos no laudo
    """

    def __init__(self, config: dict[str, Any] | None = None):
        super().__init__(name="QuestionnaireFormulator", config=config)

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY não encontrada no .env")

        self.client = Anthropic(api_key=api_key)
        self.model = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-latest")
        self.max_tokens = int(os.getenv("CLAUDE_MAX_TOKENS_GENERATION", "8192"))
        self.temperature = float(os.getenv("CLAUDE_TEMPERATURE", "0.3"))

    def process(self, input_data: dict[str, Any]) -> AgentResult:
        """
        Gera documento de quesitação estratégica.

        Args:
            input_data: Dicionário contendo:
                - medical_data: MedicalData estruturado
                - laudo_completo: Texto completo do laudo já gerado
                - quesitos_respondidos: Lista dos 10 quesitos já respondidos

        Returns:
            AgentResult com texto do documento de quesitação
        """
        try:
            medical_data: MedicalData = input_data["medical_data"]
            laudo_completo = input_data.get("laudo_completo", "")
            quesitos_respondidos = input_data.get("quesitos_respondidos", [])

            # Calcular complexidade do caso para determinar número de quesitos
            num_quesitos = self._calculate_questionnaire_complexity(medical_data)

            self.logger.info(f"Gerando quesitação estratégica ({num_quesitos} quesitos)...")

            # Construir prompt com contexto completo do laudo
            prompt = self._build_prompt(medical_data, laudo_completo, quesitos_respondidos, num_quesitos)

            # Chamar Claude API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )

            questionnaire_text = message.content[0].text.strip()

            # Garantir que começa com nome do periciando
            nome = medical_data.identificacao.nome or "[NOME DO PERICIANDO]"
            if not questionnaire_text.startswith("QUESITAÇÃO"):
                header = f"QUESITAÇÃO - {nome.upper()}\n\n"
                questionnaire_text = header + questionnaire_text

            self.logger.info(f"✅ Quesitação gerada ({len(questionnaire_text)} caracteres)")
            self.logger.info(f"📊 Tokens: {message.usage.input_tokens} input + {message.usage.output_tokens} output")

            return AgentResult(
                success=True,
                data=questionnaire_text,
                metadata={
                    "palavras": len(questionnaire_text.split()),
                    "caracteres": len(questionnaire_text),
                    "num_quesitos": num_quesitos,
                    "tokens": {
                        "input": message.usage.input_tokens,
                        "output": message.usage.output_tokens
                    }
                }
            )

        except Exception as e:
            self.logger.error(f"Erro ao gerar quesitação: {e}")
            return AgentResult(
                success=False,
                data=None,
                error=f"Erro na geração: {str(e)}"
            )

    def _calculate_questionnaire_complexity(self, data: MedicalData) -> int:
        """
        Calcula complexidade do caso para determinar número de quesitos (5-8).

        Critérios:
        - Número de sequelas
        - Quantidade de eventos cronológicos
        - Diversidade de tratamentos
        - Completude dos dados

        Returns:
            Número de quesitos a gerar (5-8)
        """
        complexity_score = 0

        # Critério 1: Sequelas (0-2 pontos)
        num_sequelas = len(data.diagnostico.sequelas) if data.diagnostico.sequelas else 0
        if num_sequelas >= 5:
            complexity_score += 2
        elif num_sequelas >= 3:
            complexity_score += 1

        # Critério 2: Eventos cronológicos (0-2 pontos)
        num_eventos = len(data.cronologia) if data.cronologia else 0
        if num_eventos >= 5:
            complexity_score += 2
        elif num_eventos >= 3:
            complexity_score += 1

        # Critério 3: Tratamentos (0-1 ponto)
        num_tratamentos = len(data.tratamentos) if data.tratamentos else 0
        if num_tratamentos >= 3:
            complexity_score += 1

        # Critério 4: Limitações funcionais (0-1 ponto)
        num_limitacoes = len(data.limitacoes_funcionais) if data.limitacoes_funcionais else 0
        if num_limitacoes >= 3:
            complexity_score += 1

        # Critério 5: Exames complementares (0-1 ponto)
        num_exames = len(data.exames_complementares) if data.exames_complementares else 0
        if num_exames >= 2:
            complexity_score += 1

        # Critério 6: Ambiguidade do nexo causal (0-1 ponto)
        # Se não há data do acidente OU não há BO, caso é mais complexo
        if not data.acidente.data or not data.acidente.boletim_ocorrencia:
            complexity_score += 1

        # Mapear score para número de quesitos (5-8)
        # Score 0-2: 5 quesitos (caso simples)
        # Score 3-4: 6 quesitos (caso médio)
        # Score 5-6: 7 quesitos (caso complexo)
        # Score 7+: 8 quesitos (caso muito complexo)
        if complexity_score <= 2:
            return 5
        elif complexity_score <= 4:
            return 6
        elif complexity_score <= 6:
            return 7
        else:
            return 8

    def _build_prompt(self, data: MedicalData, laudo_completo: str, quesitos_respondidos: list, num_quesitos: int = 5) -> str:
        """Constrói prompt para formulação de quesitos estratégicos."""

        # Preparar dados estruturados
        nome = data.identificacao.nome or "[NOME]"
        profissao = resolve_profession(data.identificacao.profissao)
        idade_atual = data.identificacao.idade_atual or "N/A"
        idade_epoca = data.identificacao.idade_epoca_acidente or "N/A"
        data_acidente = data.acidente.data or "Não especificada"
        cid_principal = data.diagnostico.cid_principal or "A definir"

        sequelas_text = "\n".join([f"- {s}" for s in data.diagnostico.sequelas[:5]]) if data.diagnostico.sequelas else "N/A"
        limitacoes_text = "\n".join([f"- {l}" for l in data.limitacoes_funcionais[:5]]) if data.limitacoes_funcionais else "N/A"

        # Lista de quesitos já respondidos (para evitar redundância)
        quesitos_ja_respondidos = "\n".join([f"• {q}" for q in quesitos_respondidos]) if quesitos_respondidos else "(Nenhum quesito específico disponível)"

        return f"""Você é um ESPECIALISTA JURÍDICO com profundo conhecimento em perícias médicas, especializado em FORMULAÇÃO DE QUESITOS ESTRATÉGICOS para favorecer o periciando em processos judiciais de auxílio-acidente.

**NÚMERO DE QUESITOS A GERAR:** {num_quesitos} quesitos (baseado na complexidade do caso)

CONTEXTO DO CASO:

**DADOS DO PERICIANDO:**
Nome: {nome}
Profissão: {profissao}
Idade Atual: {idade_atual} anos
Idade na Época do Acidente: {idade_epoca} anos
Data do Acidente: {data_acidente}
CID Principal: {cid_principal}

**SEQUELAS DOCUMENTADAS:**
{sequelas_text}

**LIMITAÇÕES FUNCIONAIS:**
{limitacoes_text}

**LAUDO PERICIAL JÁ ELABORADO (RESUMO):**
{laudo_completo[:2000]}...
[Laudo completo disponível no contexto]

**QUESITOS JÁ RESPONDIDOS NO LAUDO (EVITAR REDUNDÂNCIA):**
{quesitos_ja_respondidos}

---

SUA MISSÃO: FORMULAR {num_quesitos} QUESITOS ESTRATÉGICOS

Você NÃO está respondendo quesitos. Você está FORMULANDO quesitos para o ADVOGADO DO PERICIANDO usar contra o PERITO DO INSS.

**OBJETIVO ESTRATÉGICO:**
Criar perguntas que FORCEM o perito adversário a:
1. Admitir pontos favoráveis ao periciando
2. Se contradizer caso responda negativamente
3. Justificar respostas contrárias (expondo fragilidades)

**CRITÉRIOS OBRIGATÓRIOS:**

**1. FUNDAMENTAÇÃO CIENTÍFICA INEQUÍVOCA**
- Cada quesito deve ter base em literatura médica reconhecida
- Citar conceitos médicos consolidados (sem inventar fontes)
- Usar terminologia técnica precisa

**2. OBJETIVIDADE E CLAREZA MÁXIMAS**
- Perguntas diretas e fechadas (SIM/NÃO quando possível)
- Evitar ambiguidades ou múltiplas interpretações
- Linguagem jurídico-médica formal

**3. FOCO EM EVIDENCIAR PONTOS FAVORÁVEIS**
- Cada quesito deve empurrar o perito a confirmar algo favorável ao periciando
- Se o perito responder "NÃO", ele terá que justificar (armadilha)
- Progressão lógica: cada quesito constrói sobre o anterior

**4. SEQUÊNCIA LÓGICA PROGRESSIVA (GERAL → ESPECÍFICO)**
Exemplo de progressão:
- Q1: Estabelecer premissa geral (ex: "A profissão X exige capacidade Y?")
- Q2: Confirmar que o periciando tinha essa capacidade antes
- Q3: Confirmar que o acidente afetou essa capacidade
- Q4: Confirmar que a perda é permanente
- Q5: Confirmar enquadramento legal/percentual de incapacidade

**5. USO ESTRATÉGICO DE TERMINOLOGIA MÉDICO-LEGAL**
- Usar termos como: "consolidadas", "irreversíveis", "permanentes", "objetivas"
- Referenciar: Lei 8.213/91, Decreto 3.048/99 Anexo III, biomecânica, ergonomia
- Mencionar: nexo causal, capacidade laborativa residual, prejuízo funcional definitivo

**6. EMBASAMENTO EM LITERATURA MÉDICA**
- Para cada quesito, pensar em qual conceito médico consolidado sustenta a pergunta
- NÃO inventar artigos ou autores (apenas usar conceitos gerais reconhecidos)
- Exemplo: "Segundo a literatura ortopédica, fraturas consolidadas com sequelas..."

**7. INCLUA SOLICITAÇÃO EXPRESSA DE JUSTIFICATIVA**
- Para quesitos críticos, adicionar: "Em caso de resposta negativa, justifique tecnicamente."
- Ou: "Se discordar, fundamente com base em literatura médica."
- Isso força o perito a se expor ou admitir o ponto

**8. ELIMINE REDUNDÂNCIAS**
- NÃO repetir quesitos já respondidos no laudo (listados acima)
- NÃO fazer perguntas óbvias ou genéricas demais
- Cada quesito deve adicionar algo NOVO e ESTRATÉGICO

---

**FORMATO ESPERADO:**

QUESITAÇÃO - {nome.upper()}

1. [Quesito 1 - estabelecer premissa geral sobre a profissão/atividade]

2. [Quesito 2 - confirmar capacidade prévia do periciando]

3. [Quesito 3 - confirmar que o acidente afetou especificamente essas capacidades]

4. [Quesito 4 - confirmar permanência/irreversibilidade das sequelas]

5. [Quesito 5 - confirmar enquadramento legal ou percentual de incapacidade]

[... continuar até {num_quesitos} quesitos conforme necessário ...]

**IMPORTANTE SOBRE FORMATAÇÃO:**
- NÃO inclua comentários "(Objetivo: ...)" após cada quesito
- NÃO inclua explicações estratégicas entre parênteses
- O documento deve estar PRONTO para copy/paste direto na petição
- Apenas quesitos numerados, sem explicações adicionais

---

**EXEMPLOS DE QUESITOS ESTRATÉGICOS (PARA REFERÊNCIA):**

**Exemplo 1 - Quesito sobre demandas da profissão:**
"A atividade de agricultor demanda, do ponto de vista biomecânico e ergonômico, capacidade preservada de deambulação em terrenos irregulares, agachamento repetitivo, levantamento de peso e manutenção de posturas forçadas por períodos prolongados? Em caso de resposta negativa, justifique tecnicamente quais atividades da agricultura NÃO demandam tais capacidades."

(Objetivo: Perito dificilmente negará. Se negar, terá que justificar, expondo-se.)

**Exemplo 2 - Quesito sobre nexo causal:**
"Considerando a cronologia documentada (acidente em [data] → cirurgia com osteossíntese → fisioterapia por X meses → sequelas atuais), é tecnicamente sustentável afirmar que NÃO há relação causal entre o trauma inicial e as limitações funcionais atuais? Se sim, qual seria a causa alternativa mais provável, com base em evidências objetivas?"

(Objetivo: Pergunta reversa - força perito a admitir nexo causal ou inventar causa alternativa improvável.)

**Exemplo 3 - Quesito sobre permanência:**
"Após [X anos] do trauma, com consolidação óssea já ocorrida e presença de material de síntese, é razoável esperar, do ponto de vista da literatura ortopédica, recuperação completa das amplitudes de movimento e ausência de dor crônica? Caso positivo, cite estudos que sustentem tal prognóstico favorável em casos semelhantes."

(Objetivo: Forçar perito a admitir irreversibilidade ou citar estudos inexistentes.)

---

**INSTRUÇÕES FINAIS:**

1. Baseie-se APENAS em fatos documentados no laudo acima
2. NÃO invente dados, exames ou eventos não mencionados
3. Formule quesitos que INDUZAM conclusões favoráveis ao periciando
4. Mantenha tom formal, técnico e jurídico-médico
5. EVITE repetir os 10 quesitos padrão já respondidos no laudo

**FORMATO DE ENTREGA:**
- Documento simples (copy/paste friendly)
- Título: QUESITAÇÃO - [NOME DO PERICIANDO]
- {num_quesitos} quesitos numerados
- SEM comentários "(Objetivo: ...)" - apenas quesitos puros
- SEM explicações estratégicas entre parênteses
- SEM formatação excessiva (apenas texto limpo pronto para uso)

AGORA FORMULE OS {num_quesitos} QUESITOS ESTRATÉGICOS:"""

    def get_default_questions_to_avoid(self) -> list[str]:
        """
        Retorna lista de quesitos padrão já respondidos no laudo,
        para evitar redundância na formulação.
        """
        return [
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
