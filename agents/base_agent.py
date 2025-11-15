"""
Classe base para todos os agentes do Sistema Hórus.

Define interface comum e funcionalidades compartilhadas.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Any
import logging


@dataclass
class AgentResult:
    """
    Resultado da execução de um agente.

    Attributes:
        success: Se a execução foi bem-sucedida
        data: Dados produzidos pelo agente
        error: Mensagem de erro (se houver)
        metadata: Informações adicionais (tempo, custo, etc)
    """
    success: bool
    data: Any
    error: str | None = None
    metadata: dict[str, Any] | None = None


class BaseAgent(ABC):
    """
    Classe base abstrata para todos os agentes.

    Cada agente herda desta classe e implementa o método process().
    """

    def __init__(self, name: str, config: dict[str, Any] | None = None):
        """
        Inicializa o agente.

        Args:
            name: Nome identificador do agente
            config: Configurações específicas do agente
        """
        self.name = name
        self.config = config or {}
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        """Configura logger específico para o agente."""
        logger = logging.getLogger(f"horus.agents.{self.name}")
        logger.setLevel(logging.INFO)

        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                f"[%(asctime)s] %(levelname)s | {self.name} | %(message)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        return logger

    @abstractmethod
    def process(self, input_data: Any) -> AgentResult:
        """
        Processa dados de entrada e retorna resultado.

        Este método deve ser implementado por cada agente específico.

        Args:
            input_data: Dados de entrada (tipo varia por agente)

        Returns:
            AgentResult com sucesso/dados/erro
        """
        pass

    def execute(self, input_data: Any) -> AgentResult:
        """
        Executa o agente com logging e tratamento de erros.

        Wrapper em torno de process() que adiciona observabilidade.

        Args:
            input_data: Dados de entrada

        Returns:
            AgentResult
        """
        start_time = datetime.now()
        self.logger.info(f"Iniciando processamento...")

        try:
            result = self.process(input_data)

            execution_time = (datetime.now() - start_time).total_seconds()

            # Adiciona metadata de execução
            if result.metadata is None:
                result.metadata = {}

            result.metadata.update({
                "agent_name": self.name,
                "execution_time_seconds": execution_time,
                "timestamp": start_time.isoformat()
            })

            if result.success:
                self.logger.info(
                    f"Processamento concluído com sucesso "
                    f"({execution_time:.2f}s)"
                )
            else:
                self.logger.error(
                    f"Processamento falhou: {result.error} "
                    f"({execution_time:.2f}s)"
                )

            return result

        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            self.logger.exception(f"Erro não tratado no agente: {e}")

            return AgentResult(
                success=False,
                data=None,
                error=f"Erro interno: {str(e)}",
                metadata={
                    "agent_name": self.name,
                    "execution_time_seconds": execution_time,
                    "timestamp": start_time.isoformat(),
                    "exception_type": type(e).__name__
                }
            )

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}')>"
