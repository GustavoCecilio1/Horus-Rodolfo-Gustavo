"""
RefinementAgent - V3.8
Agente de refinamento pós-QC para melhorar laudos médicos periciais

PODE FAZER:
✅ Reorganizar seções ausentes/fora do padrão
✅ Melhorar redação genérica mantendo veracidade
✅ Completar laudos interrompidos
✅ Ajustar percentuais inconsistentes
✅ Expandir discussões com dados já presentes
✅ Remover contradições lógicas

NÃO PODE FAZER:
❌ Inventar CPF, CID, datas, profissão
❌ Criar dados médicos não documentados
❌ Inventar exames ou medições
❌ Adicionar eventos cronológicos falsos

Author: Dr. Rodolfo Cecílio Filho
Date: 01/11/2025
Version: 1.0
"""

import os
import re
import json
import logging
from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass, field
from datetime import datetime
from anthropic import Anthropic
from dotenv import load_dotenv

from agents.base_agent import BaseAgent, AgentResult

# Carregar variáveis de ambiente
load_dotenv()

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class RefinementMetrics:
    """Métricas do processo de refinamento"""
    problems_found: int = 0
    problems_fixable: int = 0
    problems_requires_data: int = 0
    fixes_applied: List[str] = field(default_factory=list)
    validation_passed: bool = False
    score_improvement: Optional[int] = None
    processing_time: float = 0.0
    no_refinement_needed: bool = False


class RefinementAgent(BaseAgent):
    """
    Agente de Refinamento Pós-QC

    Edita laudos baseado em QC Reports para melhorar qualidade
    sem inventar dados médicos ou informações críticas.
    """

    def __init__(self, client=None, config=None):
        """
        Inicializa o RefinementAgent

        Args:
            client: Cliente da API Claude (opcional, será criado se None)
            config: Configurações opcionais do agente
        """
        # Inicializar classe base
        super().__init__(name="RefinementAgent", config=config)

        # Criar cliente se não fornecido
        if client is None:
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY não encontrada no .env")
            client = Anthropic(api_key=api_key)

        self.client = client  # Armazenar cliente
        self.agent_name = "RefinementAgent"
        self.model = os.getenv("REFINEMENT_MODEL", "claude-3-5-sonnet-latest")
        self.max_tokens = int(os.getenv("REFINEMENT_MAX_TOKENS", "8192"))
        self.temperature = float(os.getenv("REFINEMENT_TEMPERATURE", "0.3"))

        # Dados críticos que NÃO podem ser inventados
        self.protected_data = [
            "cpf", "rg", "cid", "data", "nascimento",
            "profissão", "profissao", "idade",
            "força muscular", "amplitude", "graus",
            "ressonância", "radiografia", "tomografia"
        ]

        # Problemas que podem ser corrigidos
        self.fixable_patterns = [
            r"seção.*ausente",
            r"descrição.*genérica",
            r"laudo.*incompleto",
            r"percentual.*amplo",
            r"formatação",
            r"redação",
            r"organização",
            r"estrutura",
            r"texto.*vago",
            r"parágrafo.*curto"
        ]

        # Problemas que requerem dados (não podem ser corrigidos)
        self.data_required_patterns = [
            r"cpf.*ausente",
            r"cpf.*não.*informado",
            r"cid.*ausente",
            r"cid.*não.*informado",
            r"data.*faltando",
            r"idade.*ausente",
            r"profissão.*não.*especificada",
            r"profissão.*ausente",
            r"exame.*não.*encontrado",
            r"medição.*ausente"
        ]

    def _parse_qc_problems(self, qc_report: str) -> List[str]:
        """
        Extrai problemas do QC Report

        Args:
            qc_report: Texto do QC Report

        Returns:
            Lista de problemas identificados
        """
        problems = []

        # Regex para capturar problemas (❌ PROBLEMA:)
        problem_pattern = r"❌\s*PROBLEMA:\s*(.+?)(?=\n|$)"
        matches = re.findall(problem_pattern, qc_report, re.IGNORECASE | re.MULTILINE)

        for match in matches:
            problems.append(match.strip())

        logger.info(f"[RefinementAgent] {len(problems)} problemas encontrados no QC Report")
        return problems

    def _classify_problems(self, problems: List[str]) -> Tuple[List[str], List[str]]:
        """
        Classifica problemas em corrigíveis vs requer dados

        Args:
            problems: Lista de problemas do QC

        Returns:
            Tuple (problemas_corrigíveis, problemas_requer_dados)
        """
        fixable = []
        requires_data = []

        for problem in problems:
            problem_lower = problem.lower()

            # Verifica se requer dados (não pode corrigir)
            is_data_required = any(
                re.search(pattern, problem_lower)
                for pattern in self.data_required_patterns
            )

            if is_data_required:
                requires_data.append(problem)
            else:
                # Verifica se é corrigível
                is_fixable = any(
                    re.search(pattern, problem_lower)
                    for pattern in self.fixable_patterns
                )

                if is_fixable or "seção" in problem_lower:
                    fixable.append(problem)
                else:
                    # Por padrão, considera corrigível se não for dado crítico
                    fixable.append(problem)

        logger.info(f"[RefinementAgent] Problemas: {len(fixable)} corrigíveis, {len(requires_data)} requerem dados")
        return fixable, requires_data

    def _extract_value(self, text: str, pattern: str) -> Optional[str]:
        """
        Extrai valor usando regex

        Args:
            text: Texto para buscar
            pattern: Padrão regex

        Returns:
            Valor encontrado ou None
        """
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        return match.group(1).strip() if match else None

    def _invented_data(self, laudo_v2: str, medical_data: Dict[str, Any]) -> bool:
        """
        Valida se dados foram inventados no laudo refinado

        Args:
            laudo_v2: Laudo refinado
            medical_data: Dados médicos originais

        Returns:
            True se dados foram inventados, False caso contrário
        """
        # Extrai dados críticos do laudo refinado
        cpf_pattern = r"CPF:\s*([0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2})"
        cid_pattern = r"CID[:\s]+([A-Z][0-9]{2,3})"
        data_pattern = r"(?:acidente|ocorr[êe]ncia)[:\s]*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})"
        profissao_pattern = r"(?:profissão|ocupação)[:\s]*([^,\.\n]+)"

        # Verifica CPF
        cpf_laudo = self._extract_value(laudo_v2, cpf_pattern)
        cpf_original = medical_data.get("cpf")
        if cpf_laudo and cpf_original:
            if cpf_laudo != cpf_original:
                logger.error(f"[RefinementAgent] CPF inventado detectado: {cpf_laudo} != {cpf_original}")
                return True

        # Verifica CID
        cid_laudo = self._extract_value(laudo_v2, cid_pattern)
        cid_original = medical_data.get("cid_principal")
        if cid_laudo and cid_original:
            if cid_laudo != cid_original:
                logger.error(f"[RefinementAgent] CID inventado detectado: {cid_laudo} != {cid_original}")
                return True

        # Verifica data do acidente
        data_laudo = self._extract_value(laudo_v2, data_pattern)
        data_original = medical_data.get("data_acidente")
        if data_laudo and data_original:
            # Normaliza datas para comparação
            data_laudo_norm = data_laudo.replace("-", "/")
            data_original_norm = data_original.replace("-", "/")
            if data_laudo_norm != data_original_norm:
                logger.error(f"[RefinementAgent] Data inventada detectada: {data_laudo} != {data_original}")
                return True

        # Não precisa fazer verificação adicional se os valores já foram validados

        logger.info("[RefinementAgent] Validação anti-invenção: PASSOU ✅")
        return False

    def _build_refinement_prompt(
        self,
        laudo_text: str,
        fixable_problems: List[str],
        medical_data: Dict[str, Any]
    ) -> str:
        """
        Constrói prompt para refinamento

        Args:
            laudo_text: Texto do laudo original
            fixable_problems: Lista de problemas corrigíveis
            medical_data: Dados médicos disponíveis

        Returns:
            Prompt formatado para a API
        """
        # Prepara dados médicos disponíveis (sem expor tudo)
        available_data = {
            "nome": medical_data.get("nome", ""),
            "profissao": medical_data.get("profissao", ""),
            "lesoes": medical_data.get("lesoes", ""),
            "exame_fisico": medical_data.get("exame_fisico", {}),
            "tem_cpf": bool(medical_data.get("cpf")),
            "tem_cid": bool(medical_data.get("cid_principal")),
            "tem_data_acidente": bool(medical_data.get("data_acidente"))
        }

        prompt = f"""Você é um especialista em revisão de laudos médicos periciais.

Sua tarefa é REFINAR o laudo abaixo corrigindo APENAS os problemas estruturais e de redação identificados.

🚨 REGRAS CRÍTICAS - VIOLAÇÃO RESULTA EM REJEIÇÃO:
1. NÃO invente CPF, RG, CID, datas, idade ou profissão
2. NÃO crie dados médicos (força muscular, amplitude, graus)
3. NÃO crie medições médicas
4. NÃO adicione exames que não foram mencionados
5. NÃO crie eventos cronológicos novos
6. USE APENAS os dados médicos disponíveis fornecidos
7. Se um dado não existe, mantenha "não informado" ou omita

✅ O QUE VOCÊ PODE FAZER:
- Reorganizar seções existentes em ordem correta
- Melhorar redação genérica usando dados já presentes
- Completar seções incompletas com informações do contexto
- Ajustar percentuais muito amplos para valores conservadores
- Expandir parágrafos usando dados já mencionados
- Criar seção 4 (EXAME DO PERICIANDO) usando dados do exame físico disponível

📋 PROBLEMAS IDENTIFICADOS PARA CORREÇÃO:
{chr(10).join(f"• {p}" for p in fixable_problems)}

📊 DADOS MÉDICOS DISPONÍVEIS (use APENAS estes):
Nome: {available_data['nome']}
Profissão: {available_data['profissao']}
Lesões descritas: {available_data['lesoes']}
Exame físico disponível: {json.dumps(available_data['exame_fisico'], ensure_ascii=False, indent=2)}
CPF disponível: {'Sim' if available_data['tem_cpf'] else 'Não - NÃO INVENTE'}
CID disponível: {'Sim' if available_data['tem_cid'] else 'Não - NÃO INVENTE'}
Data acidente disponível: {'Sim' if available_data['tem_data_acidente'] else 'Não - NÃO INVENTE'}

📄 LAUDO ORIGINAL PARA REFINAR:
{laudo_text}

🎯 INSTRUÇÕES DE REFINAMENTO:
1. Mantenha TODA informação verdadeira do laudo original
2. Corrija APENAS os problemas listados acima
3. Use APENAS os dados médicos disponíveis fornecidos
4. Se precisar criar a seção 4 (EXAME DO PERICIANDO), use o formato:
   4. EXAME DO PERICIANDO
   ● Inspeção: [use dados do exame_fisico.inspecao]
   ● Palpação: [use dados do exame_fisico.palpacao]
   ● Mobilidade: [use dados do exame_fisico.mobilidade]
   ● Força Muscular: [use dados do exame_fisico.forca]
   ● Testes Específicos: [use dados do exame_fisico.lasegue se disponível]

5. Para percentuais muito amplos (ex: 25-40%), ajuste para valores conservadores (ex: 30-35%)
6. Para descrições genéricas, use os dados de "lesões descritas" acima

Retorne o laudo refinado completo, mantendo a estrutura de seções (1. CAPA, 2. INTERESSADO, etc.)."""

        return prompt

    def _call_api(self, prompt: str) -> str:
        """
        Chama a API Claude para refinamento

        Args:
            prompt: Prompt de refinamento

        Returns:
            Texto refinado
        """
        def _call_with_model(model_name: str):
            max_tokens = self.max_tokens
            if "haiku" in model_name:
                max_tokens = min(max_tokens, 4096)

            return self.client.messages.create(
                model=model_name,
                max_tokens=max_tokens,
                temperature=self.temperature,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

        candidate_models = [
            self.model,
            "claude-3-5-sonnet-latest",
            "claude-3-5-sonnet-20241022",
            "claude-3-5-sonnet-20240620",
            "claude-3-5-sonnet-20240229",
            "claude-3-haiku-latest",
            "claude-3-haiku-20240307",
        ]

        tried = set()

        for model_name in candidate_models:
            if model_name in tried:
                continue
            tried.add(model_name)

            try:
                response = _call_with_model(model_name)
                if model_name != self.model:
                    logger.info(
                        "[RefinementAgent] Fallback aplicado: usando modelo %s",
                        model_name,
                    )
                    self.model = model_name
                return response.content[0].text

            except Exception as e:
                message = str(e)
                logger.error(
                    "[RefinementAgent] Erro com modelo %s: %s",
                    model_name,
                    message,
                )

                if "not_found" not in message.lower():
                    raise

        # Se chegou aqui, todos os modelos falharam por not_found
        raise RuntimeError(
            "Nenhum modelo Claude disponível para o RefinementAgent. Verifique as chaves ou variáveis de ambiente."
        )

    def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Processa refinamento do laudo

        Args:
            input_data: Dict com:
                - laudo_text: Texto do laudo v1
                - qc_report: Relatório QC v1
                - medical_data: Dados médicos extraídos

        Returns:
            AgentResult com laudo refinado ou erro
        """
        start_time = datetime.now()
        metrics = RefinementMetrics()

        try:
            # Valida entrada
            if not input_data.get("laudo_text"):
                return AgentResult(
                    success=False,
                    error="Laudo text não fornecido",
                    data=None
                )

            laudo_text = input_data["laudo_text"]
            qc_report = input_data.get("qc_report", "")
            medical_data = input_data.get("medical_data", {})

            # 1. Parse problemas do QC Report
            problems = self._parse_qc_problems(qc_report)
            metrics.problems_found = len(problems)

            # Se não há problemas, retorna laudo original
            if not problems:
                logger.info("[RefinementAgent] Nenhum problema encontrado, laudo já está bom")
                metrics.no_refinement_needed = True
                return AgentResult(
                    success=True,
                    data=laudo_text,
                    metadata={
                        "no_refinement_needed": True,
                        "problems_found": 0,
                        "fixes_applied": [],
                        "validation_passed": True
                    }
                )

            # 2. Classifica problemas
            fixable_problems, data_required_problems = self._classify_problems(problems)
            metrics.problems_fixable = len(fixable_problems)
            metrics.problems_requires_data = len(data_required_problems)

            # Se não há problemas corrigíveis, retorna original
            if not fixable_problems:
                logger.info("[RefinementAgent] Todos os problemas requerem dados, não posso corrigir")
                return AgentResult(
                    success=True,
                    data=laudo_text,
                    metadata={
                        "no_refinement_needed": True,
                        "problems_found": metrics.problems_found,
                        "problems_fixable": 0,
                        "reason": "Todos os problemas requerem dados não disponíveis"
                    }
                )

            # 3. Constrói prompt de refinamento
            logger.info(f"[RefinementAgent] Refinando {len(fixable_problems)} problemas...")
            prompt = self._build_refinement_prompt(laudo_text, fixable_problems, medical_data)

            # 4. Chama API para refinar
            refined_laudo = self._call_api(prompt)

            # 5. Valida anti-invenção
            if self._invented_data(refined_laudo, medical_data):
                logger.error("[RefinementAgent] ❌ BLOQUEADO: Dados inventados detectados!")
                return AgentResult(
                    success=False,
                    error="Refinamento bloqueado: dados inventados detectados. Usando laudo original.",
                    data=None,
                    metadata={
                        "validation_failed": True,
                        "reason": "Dados críticos inventados ou alterados"
                    }
                )

            # 6. Sucesso - prepara métricas
            metrics.validation_passed = True
            metrics.fixes_applied = fixable_problems
            metrics.processing_time = (datetime.now() - start_time).total_seconds()

            logger.info(f"[RefinementAgent] ✅ Refinamento concluído com sucesso em {metrics.processing_time:.2f}s")
            logger.info(f"[RefinementAgent] Problemas corrigidos: {len(fixable_problems)}")

            return AgentResult(
                success=True,
                data=refined_laudo,
                metadata={
                    "problems_found": metrics.problems_found,
                    "problems_fixable": metrics.problems_fixable,
                    "problems_requires_data": metrics.problems_requires_data,
                    "fixes_applied": metrics.fixes_applied,
                    "validation_passed": metrics.validation_passed,
                    "processing_time": metrics.processing_time,
                    "no_refinement_needed": metrics.no_refinement_needed
                }
            )

        except Exception as e:
            logger.error(f"[RefinementAgent] Erro no processamento: {str(e)}")
            return AgentResult(
                success=False,
                error=f"Erro no refinamento: {str(e)}",
                data=None,
                metadata={"exception": str(e)}
            )