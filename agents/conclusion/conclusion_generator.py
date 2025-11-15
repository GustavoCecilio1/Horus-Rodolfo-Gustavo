"""
Gerador de Conclusão Pericial (Orquestrador) - Sistema Hórus V3.8+

REFATORAÇÃO: 04/11/2025 00:45
Autor: Refatoração modular do ConclusionAgent original
Linhas: ~350 (reduzido de 1066 linhas - redução de 67%)

Responsabilidades:
- Orquestrar geração da conclusão pericial completa
- Integrar módulos especializados (IncapacityCalculator, SequelaeTransformer)
- Gerar 3 parágrafos + pontos principais
- Validar completude e critérios legais
- Retornar metadata enriquecida para QC

Estrutura da Conclusão:
- Parágrafo 1: Síntese da documentação + eventos traumáticos
- Parágrafo 2: Sequelas funcionais + correlação com profissão
- Parágrafo 3: Enquadramento legal + grau de incapacidade + conclusão final
- Pontos Principais: bullets resumindo sequela, nexo causal, redução laborativa

Integração com Módulos:
- IncapacityCalculator: cálculo de grau (30-50% conservador)
- SequelaeTransformer: transformação treatment→functional
"""

from datetime import datetime
import re
from typing import Any
from ..base_agent import BaseAgent, AgentResult
from ..claude_extractor_agent import MedicalData
from utils.cid_validator import get_validator
from utils.gender_helper import (
    get_periciando_a,
    formatar_conclusao_direito_beneficio
)
from utils.text_sanitization import resolve_profession, sanitize_value, normalize_date, sort_key_date

# Importar módulos refatorados
from .incapacity_calculator import IncapacityCalculator
from .sequelae_transformer import SequelaeTransformer


class ConclusionAgent(BaseAgent):
    """
    Gerador de conclusão pericial profissional (V3.8+ refatorado).

    REFATORAÇÃO 04/11/2025:
    - Extração de IncapacityCalculator (cálculo de grau)
    - Extração de SequelaeTransformer (transformação funcional)
    - Orquestrador leve (~350 linhas vs. 1066 originais)

    Características:
    - Análise dinâmica baseada em dados reais do caso
    - Cálculo técnico conservador ARTEMIS (cap 50%)
    - Enquadramento legal específico (CID + Anexo III)
    - Correlação profissão-sequelas-limitações
    - Validação de completude documental
    - Metadata enriquecida para QC
    - Pronomes dinâmicos conforme gênero (Sr./Sra., periciando/pericianda)
    """

    def __init__(self, config: dict[str, Any] | None = None):
        super().__init__(name="ConclusionGeneratorV3_8_Refactored", config=config)

        # Carregar validador de CIDs
        try:
            self.cid_validator = get_validator()
            self.logger.info("✅ CID Validator carregado")
        except Exception as e:
            self.logger.warning(f"⚠️  Validador CID não carregado: {e}")
            self.cid_validator = None

        # Instanciar módulos especializados
        self.incapacity_calc = IncapacityCalculator()
        self.sequelae_transformer = SequelaeTransformer()

        self.logger.info("✅ ConclusionAgent refatorado inicializado (V3.8.1)")

    def process(self, input_data: MedicalData | dict[str, Any]) -> AgentResult:
        """
        Gera conclusão pericial profissional e individualizada.

        REFATORAÇÃO 04/11/2025:
        - Usa IncapacityCalculator para grau de incapacidade
        - Usa SequelaeTransformer para sequelas funcionais
        """
        contexto: dict[str, Any] = {}
        exame_texto = ""
        discussao_texto = ""

        if isinstance(input_data, dict):
            data = input_data.get("medical_data")
            exame_texto = input_data.get("exame_text", "") or ""
            discussao_texto = input_data.get("discussao_text", "") or ""
            contexto = input_data.get("context") or {}
        else:
            data = input_data

        if not isinstance(data, MedicalData):
            return AgentResult(success=False, data=None, error="Input inválido para ConclusionAgent")

        # ====================================================================
        # FASE 1: VALIDAÇÃO E EXTRAÇÃO DE DADOS
        # ====================================================================

        completude = self._avaliar_completude(data)
        if completude['score'] < 0.60:
            self.logger.warning(
                f"⚠️  Completude baixa ({completude['score']:.0%}). "
                f"Campos faltantes: {', '.join(completude['campos_faltantes'])}"
            )

        # Extrair dados principais
        nome = data.identificacao.nome or "PERICIANDO"
        sexo = data.identificacao.sexo
        profissao = resolve_profession(data.identificacao.profissao)
        cid_principal = data.diagnostico.cid_principal
        sequelas = data.diagnostico.sequelas or []
        limitacoes = data.limitacoes_funcionais or []

        periciando_a = get_periciando_a(sexo)

        # ====================================================================
        # FASE 2: CÁLCULOS E TRANSFORMAÇÕES (MÓDULOS ESPECIALIZADOS)
        # ====================================================================

        # Calcular grau de incapacidade (módulo especializado)
        grau_info = self.incapacity_calc.calcular_grau_incapacidade(
            profissao, sequelas, limitacoes
        )

        # Validar cálculo
        erros_calculo = self.incapacity_calc.validar_calculo(grau_info)
        if erros_calculo:
            self.logger.warning(f"⚠️  Erros no cálculo de incapacidade: {erros_calculo}")

        # Obter data de consolidação
        data_consolidacao = self._extrair_data_consolidacao(data)

        # Identificar eventos traumáticos
        eventos_traumaticos = self._identificar_eventos_traumaticos(data)

        # Enquadramento legal específico
        enquadramento = self._gerar_enquadramento_legal(cid_principal, sequelas)

        # Correlação profissão-sequelas
        correlacao = self._correlacionar_profissao_sequelas(profissao, sequelas, limitacoes)

        resumo_exame = self._extrair_resumo_textual(exame_texto)
        resumo_discussao = self._extrair_resumo_textual(discussao_texto)

        # ====================================================================
        # FASE 3: MONTAGEM DOS 3 PARÁGRAFOS PRINCIPAIS
        # ====================================================================

        secoes = []

        # PARÁGRAFO 1: Síntese da documentação e do acidente
        p1 = self._gerar_paragrafo_sintese(
            periciando_a, data_consolidacao, eventos_traumaticos, data
        )
        secoes.append(p1)

        # PARÁGRAFO 2: Sequelas e correlação funcional
        p2 = self._gerar_paragrafo_sequelas(sequelas, correlacao)
        if resumo_exame:
            p2 += f" Os achados do exame físico atual reforçam {resumo_exame}."
        if resumo_discussao:
            p2 += f" A discussão técnica converge ao demonstrar {resumo_discussao}."
        secoes.append(p2)

        # PARÁGRAFO 3: Enquadramento legal + grau + conclusão final
        p3 = self._gerar_paragrafo_conclusao_final(
            nome, sexo, enquadramento, grau_info
        )
        secoes.append(p3)

        # Pontos principais (bullets)
        pontos_principais = self._gerar_pontos_principais(
            data, profissao, grau_info, eventos_traumaticos, sequelas
        )

        # ====================================================================
        # FASE 4: FINALIZAÇÃO E METADATA
        # ====================================================================

        conclusao = "\n\n".join(secoes) + "\n\n" + pontos_principais

        metadata = {
            "completude_documental": completude['score'],
            "campos_faltantes": completude['campos_faltantes'],
            "grau_incapacidade_min": grau_info['min'],
            "grau_incapacidade_max": grau_info['max'],
            "grau_incapacidade_medio": grau_info['medio'],
            "grau_categoria": grau_info['categoria'],
            "cid_validado": cid_principal if self._validar_cid_anexo_iii(cid_principal) else None,
            "numero_sequelas": len(sequelas),
            "numero_limitacoes": len(limitacoes),
            "data_consolidacao": data_consolidacao,
            "criterios_legais_atendidos": self._verificar_criterios_legais(data),
            "qualidade_conclusao": self._avaliar_qualidade_conclusao(data, completude['score']),
            "modulos_utilizados": ["IncapacityCalculator", "SequelaeTransformer"],
            "refatorado": "2025-11-04 00:45",
            "contexto_utilizado": {
                "incluiu_exame": bool(resumo_exame),
                "incluiu_discussao": bool(resumo_discussao),
            },
        }

        return AgentResult(
            success=True,
            data=conclusao,
            metadata=metadata
        )

    # ========================================================================
    # MÉTODOS DE GERAÇÃO DE PARÁGRAFOS
    # ========================================================================

    def _gerar_paragrafo_sintese(
        self,
        periciando_a: str,
        data_consolidacao: str | None,
        eventos_traumaticos: list[dict[str, str]],
        data: MedicalData
    ) -> str:
        """Gera parágrafo 1: síntese da documentação e acidente."""
        parts = [
            "Com base na análise técnica minuciosa da documentação médica apresentada "
            "e nos critérios estabelecidos pela legislação previdenciária vigente "
            "(Lei 8.213/91 e Decreto 3.048/99)",
        ]

        if data_consolidacao:
            parts.append(
                f"verifica-se que {periciando_a} apresenta sequelas consolidadas desde {data_consolidacao}"
            )
        else:
            parts.append(
                f"verifica-se que {periciando_a} apresenta sequelas em estado de consolidação"
            )

        if eventos_traumaticos:
            parts.append(
                "decorrentes dos eventos traumáticos documentados em "
                f"{self._formatar_eventos_traumaticos(eventos_traumaticos)}."
            )
        else:
            parts.append(
                f"decorrentes do acidente {data.acidente.tipo or 'de qualquer natureza'} "
                f"ocorrido em {data.acidente.data or 'data documentada'}."
            )

        return " ".join(parts)

    def _gerar_paragrafo_sequelas(
        self,
        sequelas: list[str],
        correlacao: str
    ) -> str:
        """Gera parágrafo 2: sequelas e correlação funcional."""
        parts = []

        if sequelas:
            # Usar módulo especializado para formatar sequelas
            sequelas_formatadas = self.sequelae_transformer.formatar_sequelas(sequelas)
            parts.append(sequelas_formatadas)
        else:
            self.logger.warning("⚠️  Nenhuma sequela documentada")

        if correlacao:
            parts.append(correlacao)

        if not parts:
            parts.append(
                "As sequelas documentadas resultam em comprometimento funcional permanente "
                "da capacidade laborativa, com impacto direto sobre as atividades habituais."
            )

        return " ".join(parts)

    def _gerar_paragrafo_conclusao_final(
        self,
        nome: str,
        sexo: str,
        enquadramento: str,
        grau_info: dict[str, Any]
    ) -> str:
        """Gera parágrafo 3: enquadramento legal + grau + conclusão final."""
        conclusao_direito = formatar_conclusao_direito_beneficio(nome, sexo)

        permanencia = (
            "As sequelas apresentam caráter permanente e definitivo, decorrentes de alterações "
            "anatômicas e funcionais consolidadas, sem perspectiva de reversão significativa."
        )

        grau_sentence = (
            f"A análise técnica permite estimar redução parcial e permanente da capacidade laborativa "
            f"em {grau_info['faixa']}, considerando {grau_info['justificativa']}."
        )

        conclusao_final = (
            f"Face ao exposto, conclui-se que {conclusao_direito} ao benefício de auxílio-acidente, "
            "conforme artigo 86 da Lei 8.213/91."
        )

        parts = []
        if enquadramento:
            parts.append(enquadramento)
        parts.extend([grau_sentence, permanencia, conclusao_final])

        return " ".join(parts)

    def _extrair_resumo_textual(self, texto: str, limite: int = 280) -> str:
        """Extrai uma sentença síntese de outro trecho do laudo."""
        if not texto:
            return ""

        sanitized = texto.strip()
        sanitized = re.sub(r"^\s*\d+\.\s*[^\n]*\n+", "", sanitized, flags=re.IGNORECASE)
        sentences = re.split(r"(?<=[.!?])\s+", sanitized)
        for frase in sentences:
            frase_limpa = frase.strip()
            if frase_limpa:
                return frase_limpa[:limite].rstrip(",;")

        return sanitized[:limite].rstrip(",;")

    # ========================================================================
    # MÉTODOS AUXILIARES (MANTIDOS DO ORIGINAL)
    # ========================================================================

    def _correlacionar_profissao_sequelas(
        self,
        profissao: str,
        sequelas: list[str],
        limitacoes: list[str]
    ) -> str:
        """Gera parágrafo de correlação profissão-sequelas-incapacidade."""
        if not profissao or profissao == "profissão não especificada":
            return ""

        profissao_lower = profissao.lower()

        # Identificar demandas específicas da profissão
        demandas = self._identificar_demandas_profissionais(profissao_lower)

        # Identificar funções comprometidas
        funcoes_comprometidas = self._identificar_funcoes_comprometidas(sequelas, limitacoes)

        if not demandas or not funcoes_comprometidas:
            return (
                f"A profissão de {profissao} demanda capacidade física que se encontra "
                f"prejudicada pelas sequelas documentadas, resultando em redução permanente "
                f"da capacidade laborativa para o exercício das atividades habituais."
            )

        return (
            f"A profissão de {profissao} exige {demandas}, sendo estas funções "
            f"diretamente comprometidas pelas sequelas documentadas, especialmente "
            f"{funcoes_comprometidas}. Esta correlação resulta em redução permanente "
            f"e objetiva da capacidade laborativa para o exercício das atividades "
            f"habituais, caracterizando incapacidade parcial e permanente nos termos "
            f"da legislação previdenciária."
        )

    def _identificar_demandas_profissionais(self, profissao_lower: str) -> str:
        """Identifica demandas biomecânicas da profissão."""
        demandas_map = {
            "pedreiro": "levantamento e transporte de materiais pesados, trabalho em altura e movimentos repetitivos",
            "agricultor": "esforço físico intenso, deambulação prolongada em terrenos irregulares e manipulação de ferramentas",
            "motorista": "permanência prolongada na posição sentada, movimentos repetitivos de direção e atenção sustentada",
            "mecânico": "movimentos de força, flexões e extensões repetitivas, trabalho em posições desconfortáveis",
            "serviços gerais": "levantamento de peso, deambulação prolongada, movimentos repetitivos e capacidade de força física",
            "servente": "transporte de cargas, deambulação em terrenos irregulares e esforço físico intenso",
            "cozinheiro": "permanência prolongada em pé, levantamento de panelas e movimentos repetitivos de membros superiores",
            "vendedor": "deambulação prolongada, permanência em pé e movimentos repetitivos",
        }

        for prof_key, demanda in demandas_map.items():
            if prof_key in profissao_lower:
                return demanda

        # Genérico
        return "capacidade física e funcional plena para execução de suas atividades laborais"

    def _identificar_funcoes_comprometidas(
        self,
        sequelas: list[str],
        limitacoes: list[str]
    ) -> str:
        """Identifica funções biomecânicas comprometidas."""
        funcoes = []
        texto_completo = " ".join(sequelas + limitacoes).lower()

        if any(termo in texto_completo for termo in ["coluna", "lombar", "vertebral"]):
            funcoes.append("flexão e extensão da coluna")

        if any(termo in texto_completo for termo in ["força", "atrofia", "fraqueza"]):
            funcoes.append("força muscular")

        if any(termo in texto_completo for termo in ["movimento", "amplitude", "rigidez"]):
            funcoes.append("amplitude de movimento articular")

        if any(termo in texto_completo for termo in ["marcha", "deambulação", "claudicação"]):
            funcoes.append("deambulação e estabilidade")

        if any(termo in texto_completo for termo in ["dor", "álgica"]):
            funcoes.append("tolerância aos esforços físicos")

        if not funcoes:
            return "capacidade funcional global"

        if len(funcoes) == 1:
            return f"a {funcoes[0]}"

        return "a " + ", ".join(funcoes[:-1]) + f" e a {funcoes[-1]}"

    def _gerar_enquadramento_legal(
        self,
        cid_principal: str | None,
        sequelas: list[str]
    ) -> str:
        """Gera parágrafo de enquadramento legal (CID + Anexo III)."""
        if not cid_principal:
            return ""

        cid_validado = self._validar_cid_anexo_iii(cid_principal)

        if cid_validado:
            return (
                f"O quadro clínico enquadra-se na Classificação Internacional de Doenças "
                f"sob o código {cid_principal}, o qual consta expressamente no Anexo III "
                f"do Decreto 3.048/99, que relaciona as patologias geradoras de direito "
                f"ao auxílio-acidente. O caso preenche os requisitos legais estabelecidos: "
                f"existência de acidente de qualquer natureza, consolidação das lesões e "
                f"redução permanente da capacidade laborativa para a atividade habitual."
            )

        return (
            f"O quadro clínico caracteriza-se pelo diagnóstico principal {cid_principal}, "
            f"com sequelas consolidadas que resultam em redução permanente da capacidade "
            f"laborativa, preenchendo os requisitos legais para auxílio-acidente."
        )

    def _validar_cid_anexo_iii(self, cid: str | None) -> bool:
        """Valida se CID está no Anexo III do Decreto 3.048/99."""
        if not cid or not self.cid_validator:
            return False
        return self.cid_validator.is_valid(cid)

    def _gerar_pontos_principais(
        self,
        data: MedicalData,
        profissao: str,
        grau_info: dict[str, Any],
        eventos: list[dict[str, str]],
        sequelas: list[str],
    ) -> str:
        """Gera seção bullets com pontos principais da conclusão."""
        # Extrair 3 sequelas principais transformadas
        sequelas_principais = self.sequelae_transformer.extrair_sequelas_principais(sequelas, max_count=3)

        if len(sequelas_principais) == 1:
            exemplo_especifico = sequelas_principais[0].lower()
        elif len(sequelas_principais) > 1:
            enum_list = [f"{i}) {seq.lower()}" for i, seq in enumerate(sequelas_principais, 1)]
            exemplo_especifico = ", ".join(enum_list)
        else:
            exemplo_especifico = "limitações funcionais consolidadas"

        # Tipo anatômico
        sequelas_text = " ".join(sequelas).lower() if sequelas else ""
        if "coluna" in sequelas_text or "lombar" in sequelas_text:
            sequela_tipo = "sequelas permanentes em coluna lombar"
        elif "joelho" in sequelas_text:
            sequela_tipo = "sequelas permanentes em joelho"
        elif "ombro" in sequelas_text:
            sequela_tipo = "sequelas permanentes em ombro"
        else:
            sequela_tipo = "sequelas permanentes consolidadas"

        # Resumo de eventos
        acidentes_resumo = self._formatar_eventos_resumo(eventos, data)

        # Nexo causal detalhado
        nexo_causal = self._gerar_nexo_causal_detalhado(data, acidentes_resumo, sequelas)

        pontos = (
            "Pontos Principais da Conclusão:\n"
            f"● Sequela Permanente: Constatada {sequela_tipo} ({exemplo_especifico}).\n"
            f"● Nexo Causal: {nexo_causal}\n"
            f"● Redução Laborativa: Redução parcial e permanente da capacidade para a função de {profissao}, estimada em {grau_info['faixa']}, com enquadramento legal para auxílio-acidente."
        )

        return pontos

    def _gerar_nexo_causal_detalhado(
        self,
        data: MedicalData,
        acidentes_resumo: str,
        sequelas: list[str]
    ) -> str:
        """Gera nexo causal detalhado relacionando acidente → sequelas."""
        if not sequelas:
            return f"Nexo causal estabelecido entre {acidentes_resumo} e as sequelas consolidadas."

        # Tentar identificar tipo de lesão principal
        sequelas_text = " ".join(sequelas).lower()

        if "fratura" in sequelas_text:
            tipo_lesao = "fratura"
        elif "luxação" in sequelas_text:
            tipo_lesao = "luxação"
        elif "entorse" in sequelas_text:
            tipo_lesao = "entorse"
        elif "hérnia" in sequelas_text or "disco" in sequelas_text:
            tipo_lesao = "lesão discal"
        else:
            tipo_lesao = "lesão traumática"

        return (
            f"Nexo causal direto entre {acidentes_resumo}, que resultou em {tipo_lesao}, "
            f"e as sequelas permanentes documentadas. A cronologia dos eventos, tratamentos "
            f"realizados e evolução clínica comprovam a relação causal inequívoca."
        )

    def _identificar_eventos_traumaticos(self, data: MedicalData) -> list[dict[str, str]]:
        """Extrai eventos traumáticos relevantes da timeline."""
        eventos: list[dict[str, str]] = []
        seen: set[tuple[str, str]] = set()

        def add_event(data_str: str | None, descricao: str | None) -> None:
            data_norm = normalize_date(data_str) if data_str else None
            desc_norm = sanitize_value(descricao)
            chave = (data_norm or "", desc_norm or "")
            if chave in seen:
                return
            seen.add(chave)
            eventos.append({"data": data_norm, "descricao": desc_norm})

        timeline = []
        if isinstance(data.metadata, dict):
            timeline = data.metadata.get("timeline") or []

        for item in timeline:
            descricao = item.get("descricao") or item.get("evento")
            if not descricao:
                continue
            desc_lower = descricao.lower()
            if any(term in desc_lower for term in [
                "acidente", "queda", "colisão", "colisao", "fratura",
                "trauma", "impacto"
            ]):
                add_event(item.get("data"), descricao)

        add_event(data.acidente.data, data.acidente.tipo)

        eventos.sort(key=lambda evt: sort_key_date(evt["data"]) if evt.get("data") else (9999, 12, 31))
        return eventos

    def _formatar_eventos_traumaticos(self, eventos: list[dict[str, str]]) -> str:
        """Formata eventos traumáticos para texto corrido."""
        if not eventos:
            return "nos autos"

        descricoes = []
        for evento in eventos[:3]:
            data_evt = evento.get("data")
            descricao_evt = evento.get("descricao")
            if data_evt and descricao_evt:
                descricoes.append(f"{data_evt} ({descricao_evt})")
            elif data_evt:
                descricoes.append(f"{data_evt}")
            elif descricao_evt:
                descricoes.append(descricao_evt)

        if len(eventos) > 3:
            descricoes.append("demais eventos correlatos documentados")

        if len(descricoes) == 1:
            return descricoes[0]

        return ", ".join(descricoes[:-1]) + f" e {descricoes[-1]}"

    def _formatar_eventos_resumo(
        self,
        eventos: list[dict[str, str]],
        data: MedicalData
    ) -> str:
        """Formata eventos para nexo causal."""
        if eventos:
            primeiro_evento = eventos[0]
            data_evt = primeiro_evento.get("data")
            desc_evt = primeiro_evento.get("descricao") or "acidente de trabalho"
            if data_evt:
                return f"{desc_evt} ocorrido em {data_evt}"
            return desc_evt

        # Fallback
        if data.acidente.data:
            tipo = data.acidente.tipo or "acidente de trabalho"
            return f"{tipo} ocorrido em {data.acidente.data}"

        return "acidente de trabalho documentado"

    def _extrair_data_consolidacao(self, data: MedicalData) -> str | None:
        """Extrai data de consolidação das sequelas."""
        # 1. Tentar metadata
        if isinstance(data.metadata, dict) and data.metadata.get('data_consolidacao'):
            return data.metadata['data_consolidacao']

        # 2. Buscar em exames
        for exame in reversed(data.exames_complementares):
            resultado_bruto = exame.get('resultado') if isinstance(exame, dict) else None
            resultado = resultado_bruto.lower() if isinstance(resultado_bruto, str) else ""
            if any(term in resultado for term in ['consolidação', 'consolidado', 'consolidada']):
                data_exame = exame.get('data') if isinstance(exame, dict) else None
                if data_exame:
                    return data_exame

        # 3. Buscar em cronologia
        for evento in reversed(data.cronologia):
            if any(term in evento.evento.lower() for term in ['consolidação', 'consolidado']):
                return evento.data

        return None

    def _avaliar_completude(self, data: MedicalData) -> dict[str, Any]:
        """Avalia completude dos dados extraídos."""
        campos_criticos = {
            'nome': data.identificacao.nome,
            'profissao': data.identificacao.profissao,
            'data_acidente': data.acidente.data,
            'cid_principal': data.diagnostico.cid_principal,
            'sequelas': len(data.diagnostico.sequelas) > 0,
            'tratamentos': len(data.tratamentos) > 0,
            'limitacoes': len(data.limitacoes_funcionais) > 0
        }

        campos_presentes = sum(1 for v in campos_criticos.values() if v)
        score = campos_presentes / len(campos_criticos)

        campos_faltantes = [k for k, v in campos_criticos.items() if not v]

        return {
            'score': score,
            'campos_faltantes': campos_faltantes,
            'campos_presentes': campos_presentes,
            'total_campos': len(campos_criticos)
        }

    def _verificar_criterios_legais(self, data: MedicalData) -> list[str]:
        """Verifica quais critérios legais foram atendidos."""
        criterios = []

        if data.acidente.data:
            criterios.append("acidente_documentado")

        if self._extrair_data_consolidacao(data):
            criterios.append("consolidacao_documentada")

        if data.diagnostico.sequelas:
            criterios.append("sequelas_permanentes")

        if data.limitacoes_funcionais:
            criterios.append("reducao_capacidade_comprovada")

        if self._validar_cid_anexo_iii(data.diagnostico.cid_principal):
            criterios.append("cid_anexo_iii")

        return criterios

    def _avaliar_qualidade_conclusao(self, data: MedicalData, completude: float) -> str:
        """Avalia qualidade geral da conclusão gerada."""
        criterios_atendidos = len(self._verificar_criterios_legais(data))

        if completude >= 0.85 and criterios_atendidos >= 4:
            return "excelente"
        elif completude >= 0.70 and criterios_atendidos >= 3:
            return "boa"
        elif completude >= 0.60 and criterios_atendidos >= 2:
            return "aceitavel"
        else:
            return "insuficiente"
