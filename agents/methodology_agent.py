"""Agente gerador da seção METODOLOGIA."""

import os
from typing import Any, Sequence

from anthropic import Anthropic
from dotenv import load_dotenv

from .base_agent import BaseAgent, AgentResult

load_dotenv()

try:
    from .claude_extractor_agent import MedicalData, DocumentoMedico
except ImportError:  # Compatibilidade com versões anteriores
    MedicalData = Any  # type: ignore
    DocumentoMedico = Any  # type: ignore


class MethodologyAgent(BaseAgent):
    """Gera seção Metodologia conforme template aprovado."""

    # Template de prompt para o modelo de linguagem
    PROMPT_TEMPLATE = """Você atua como médico perito encarregado de elaborar um laudo pericial que se destina a subsidiar o requerimento administrativo ou, se negado, a ação judicial para obtenção de benefício previdenciário.

Sua missão é redigir o item específico de METODOLOGIA. Você recebe os dados da pesquisa realizada e dos exames físicos realizados no periciando e deve redigir este tópico com todo o cuidado e diligência, sendo preciso na redação formal, adotando um ponto médio entre o enxuto e o extravagante, evitando ser cansativo e prolixo.

INSTRUÇÕES CRÍTICAS:
- Liste em tópicos breves todas as metodologias empregadas na perícia
- Use ○ (círculo vazio) para marcadores de sublista de documentos
- Sua atuação se fundamenta SEMPRE em informações concretas fornecidas nos documentos
- NÃO se lembre ou refira a qualquer informação fora do contexto atual
- Insira APENAS o existente, NÃO acrescente nada
- Seja descritivo e formal

ELEMENTOS METODOLÓGICOS A CONSIDERAR (incluir apenas se aplicável ao caso):
- Anamnese dirigida com coleta de informações sobre o evento traumático ou doença ocupacional
- Exame físico detalhado do periciando
- Análise da documentação médica (especificar quais documentos)
- Análise de documentação do INSS (se houver)
- Correlação entre achados clínicos e documentação
- Aplicação de parâmetros objetivos para avaliação funcional
- Mensuração da amplitude de movimentos (se aplicável)
- Aplicação de testes específicos (se aplicável)
- Consulta à literatura médica especializada (se houver)
- Avaliação das implicações funcionais para a atividade laborativa
- Análise de nexo causal entre acidente/doença e sequelas

FORMATO DE SAÍDA:
- Inicie com: "Para a elaboração deste parecer técnico foram utilizados os seguintes procedimentos:" ou similar
- Liste os itens em parágrafos separados (sem numeração)
- Use ○ para sublista de documentos
- Seja claro e conciso
- Retorne SOMENTE o texto da metodologia, sem título de seção

EXEMPLOS VALIDADOS:

EXEMPLO 1:
Para a elaboração deste parecer técnico foram utilizados os seguintes procedimentos:

Anamnese dirigida com coleta de informações sobre o acidente e suas consequências.

Análise da documentação médica disponibilizada, incluindo:
○ Carta de Concessão do INSS
○ Extrato Previdenciário (CNIS)
○ Laudo SABI (Sistema de Administração de Benefícios por Incapacidade) do INSS
○ Questionário médico prévio preenchido
○ Prontuário médico da Santa Casa de Misericórdia de Mogi das Cruzes
○ Laudo de Tomografia Computadorizada da Coluna Lombar (Hospital Santa Marcelina)

Correlação entre achados clínicos documentados e queixas atuais relatadas

Avaliação do impacto das sequelas na atividade laborativa habitual

Aplicação de parâmetros objetivos de avaliação funcional

Análise da existência de nexo causal entre o acidente de trabalho e as sequelas apresentadas

EXEMPLO 2:
Anamnese dirigida com coleta de informações sobre o evento traumático e suas consequências

Exame do periciando

Análise da documentação médica apresentada, incluindo atestados, relatórios, laudos de exames de imagem e registros cirúrgicos

Aplicação de testes específicos para avaliação funcional da coluna cervical

Mensuração da amplitude de movimentos da coluna cervical e membros superiores

Correlação entre os achados clínicos, documentação médica e literatura científica

Avaliação das implicações funcionais para a atividade laborativa específica da pericianda

EXEMPLO 3:
Para a elaboração do presente laudo, foram utilizados os seguintes métodos e procedimentos:

Análise da documentação médica apresentada, incluindo:
○ Registros de prontuário hospitalar da Unimed Bauru
○ Formulários SAE-RPA e Checklist de Cirurgia Segura
○ Receituário da Prefeitura de Agudos datado de 16/01/2025
○ Documentação compilada do atendimento hospitalar

Correlação entre os achados clínicos documentados e os exames complementares descritos

Avaliação das implicações funcionais das sequelas para a atividade laborativa

Aplicação da metodologia da AMA 6a edição para quantificação da limitação funcional

Consulta à literatura médica especializada atual para contextualização técnica

Avaliação da existência de nexo causal entre o acidente e as sequelas apresentadas

DADOS DO CASO ATUAL:
{context}

Elabore a seção de METODOLOGIA seguindo rigorosamente as instruções e o padrão dos exemplos."""

    def __init__(self, config=None):
        super().__init__(name="MethodologyGenerator", config=config)

        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY não encontrada no .env")

        self.client = Anthropic(api_key=api_key)
        self.model = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-latest")
        self.max_tokens = int(os.getenv("CLAUDE_MAX_TOKENS_GENERATION", "1024"))
        self.temperature = float(os.getenv("CLAUDE_TEMPERATURE", "0.3"))

    def process(self, input_data: Any) -> AgentResult:
        """
        Gera a seção de metodologia do laudo pericial.

        Args:
            input_data: MedicalData ou dict contendo contexto do caso

        Returns:
            AgentResult com a metodologia gerada
        """
        contexto = self._build_context_dict(input_data)
        contexto_texto = self._format_context(contexto)
        prompt = self.PROMPT_TEMPLATE.format(context=contexto_texto)

        try:
            self.logger.info("Gerando metodologia com Claude API...")
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}],
            )

            # Defensive: tratar diferentes tipos de blocos de conteúdo
            methodology = ""
            if message.content and len(message.content) > 0:
                first_block = message.content[0]
                # Usar getattr() para acesso seguro ao atributo text
                text_content = getattr(first_block, 'text', None)
                if text_content:
                    methodology = text_content.strip()
                elif isinstance(first_block, dict) and 'text' in first_block:
                    methodology = (first_block['text'] or "").strip()

            if not methodology:
                self.logger.warning("Resposta vazia do modelo - usando placeholder.")
                methodology = self._generate_placeholder(contexto)

            methodology = self._strip_leading_heading(methodology)

            metadata = {
                "palavras": len(methodology.split()),
                "caracteres": len(methodology),
                "tokens": {
                    "input": getattr(message.usage, "input_tokens", 0),
                    "output": getattr(message.usage, "output_tokens", 0),
                },
            }

            return AgentResult(
                success=True,
                data=methodology,
                metadata=metadata,
            )

        except Exception as exc:  # pylint: disable=broad-except
            self.logger.error(f"Erro ao gerar metodologia: {exc}")
            placeholder = self._generate_placeholder(contexto)
            return AgentResult(
                success=True,
                data=self._strip_leading_heading(placeholder),
                metadata={
                    "palavras": len(placeholder.split()),
                    "caracteres": len(placeholder),
                    "fallback": True,
                    "erro": str(exc),
                },
            )

    # ------------------------------------------------------------------
    # Helpers internos
    # ------------------------------------------------------------------

    def _build_context_dict(self, input_data: Any) -> dict[str, Any]:
        """Normaliza entradas distintas para um dicionário de contexto."""

        if isinstance(input_data, dict):
            return {k: v for k, v in input_data.items() if v}

        # Defensive: verificar se é MedicalData usando hasattr (compatibilidade com Any)
        # Verifica se tem atributos característicos de MedicalData
        # Usa apenas hasattr para evitar problemas quando MedicalData = Any
        is_medical_data = (
            hasattr(input_data, 'documentos_medicos') or 
            hasattr(input_data, 'cronologia') or 
            hasattr(input_data, 'identificacao')
        )
        
        if is_medical_data:
            # Defensive: usar getattr() para compatibilidade retroativa
            documentos_medicos = getattr(input_data, 'documentos_medicos', None)
            documentos = self._format_documents(documentos_medicos)
            notas = self._build_additional_notes(input_data)

            # Defensive: verificar cronologia com getattr()
            cronologia = getattr(input_data, 'cronologia', None)
            houve_anamnese = bool(cronologia)

            # Defensive: verificar limitacoes_funcionais e sequelas
            limitacoes_funcionais = getattr(input_data, 'limitacoes_funcionais', None)
            diagnostico = getattr(input_data, 'diagnostico', None)
            sequelas = getattr(diagnostico, 'sequelas', None) if diagnostico else None
            houve_exame_fisico = bool(limitacoes_funcionais or sequelas)

            # Defensive: obter identificacao e profissao
            identificacao = getattr(input_data, 'identificacao', None)
            atividade_laborativa = getattr(identificacao, 'profissao', None) if identificacao else None

            return {
                "documentos_analisados": documentos,
                "houve_anamnese": houve_anamnese,
                "houve_exame_fisico": houve_exame_fisico,
                "atividade_laborativa": atividade_laborativa,
                "observacoes_extras": notas,
            }

        if input_data is None:
            return {}

        return {"informacoes_adicionais": str(input_data)}

    def _format_context(self, data: dict[str, Any]) -> str:
        """Formata o dicionário de dados em texto contextual."""
        parts: list[str] = []

        documentos = data.get("documentos_analisados") or []
        if documentos:
            parts.append("Documentos analisados:")
            for doc in documentos:
                parts.append(f"  - {doc}")

        if data.get("houve_anamnese"):
            parts.append("\nFoi realizada anamnese dirigida.")

        if data.get("houve_exame_fisico"):
            parts.append("Foi realizado exame físico do periciando.")

        atividade = data.get("atividade_laborativa")
        if atividade:
            parts.append(f"\nAtividade laborativa habitual: {atividade}")

        observacoes = data.get("observacoes_extras") or []
        if observacoes:
            parts.append("\nObservações adicionais relevantes:")
            for nota in observacoes:
                parts.append(f"  - {nota}")

        informacoes_brutas = data.get("informacoes_adicionais")
        if informacoes_brutas:
            parts.append(str(informacoes_brutas))

        return "\n".join(parts) if parts else "Contexto não especificado"

    def _format_documents(self, documentos: Sequence[Any] | None) -> list[str]:
        """Formata documentos médicos para exibição em lista."""
        formatted: list[str] = []

        for doc in documentos or []:
            tipo = self._extract_attr(doc, "tipo") or "Documento médico"
            data = self._extract_attr(doc, "data")
            instituicao = self._extract_attr(doc, "instituicao")

            detalhes = []
            if data:
                detalhes.append(data)
            if instituicao:
                detalhes.append(instituicao)

            detalhes_str = f" ({', '.join(detalhes)})" if detalhes else ""
            formatted.append(f"{tipo}{detalhes_str}")

        return formatted

    def _build_additional_notes(self, data: Any) -> list[str]:
        """Constrói observações auxiliares para enriquecer o contexto."""
        notes: list[str] = []

        # Defensive: usar getattr() para compatibilidade retroativa
        limitacoes_funcionais = getattr(data, 'limitacoes_funcionais', None)
        if limitacoes_funcionais:
            notes.append(
                "Limitações funcionais documentadas: "
                + "; ".join(limitacoes_funcionais[:6])
            )

        diagnostico = getattr(data, 'diagnostico', None)
        sequelas = getattr(diagnostico, "sequelas", None) if diagnostico else None
        if sequelas:
            notes.append(
                "Sequelas referidas: " + "; ".join(sequelas[:6])
            )

        tratamentos = getattr(data, 'tratamentos', None) or []
        if tratamentos:
            notes.append(
                "Tratamentos realizados: " + "; ".join(tratamentos[:4])
            )

        acidente = getattr(data, 'acidente', None)
        if acidente:
            acidente_data = getattr(acidente, "data", None)
            if acidente_data:
                tipo = getattr(acidente, "tipo", "Evento traumático")
                notes.append(
                    f"Evento analisado: {tipo} em {acidente_data}"
                )

        return notes

    @staticmethod
    def _extract_attr(documento: Any, attr: str) -> str | None:
        """Extrai atributo de dataclass ou dict de forma segura."""
        if hasattr(documento, attr):
            return getattr(documento, attr)
        if isinstance(documento, dict):
            return documento.get(attr)
        return None

    def _generate_placeholder(self, contexto: dict[str, Any]) -> str:
        """
        Placeholder que retorna metodologia baseada no template aprovado.
        Utilizado apenas em caso de falha na chamada ao modelo.
        """
        return """2. METODOLOGIA

Para a elaboração deste Laudo Médico Pericial foram utilizados os seguintes procedimentos:

Anamnese dirigida com coleta de informações sobre o evento e suas consequências

Análise da documentação médica apresentada, incluindo:
○ Laudos de perícia médica previdenciária (INSS)
○ Carta de Concessão de benefício
○ Extrato do Cadastro Nacional de Informações Sociais (CNIS)
○ Laudos de exames de imagem
○ Atestados e receituários médicos

Correlação entre os achados documentais, exames de imagem e a cronologia dos eventos

Aplicação de parâmetros objetivos de avaliação funcional

Consulta à literatura médica especializada

Avaliação das implicações funcionais das sequelas para a atividade laborativa específica do periciando"""

    @staticmethod
    def _strip_leading_heading(text: str) -> str:
        """Remove cabeçalho numérico da metodologia caso presente."""
        if not text:
            return text

        linhas = text.splitlines()
        if not linhas:
            return text

        primeira = linhas[0].strip()
        if primeira.startswith("2."):
            linhas = linhas[1:]
            while linhas and not linhas[0].strip():
                linhas.pop(0)
            return "\n".join(linhas).lstrip()
        return text
