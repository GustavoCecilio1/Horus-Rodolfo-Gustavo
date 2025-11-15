"""
Módulo de Reporters para geração de relatórios auxiliares.

Responsável por gerar relatórios de suporte ao pipeline principal:
- OCR Summary: relatório detalhado de extração OCR + dados estruturados
- QC Reports: relatórios de quality control (futuro)
- Refinement Logs: logs de refinamento pós-QC (futuro)
"""

from pathlib import Path
from typing import Any, Optional

from utils.text_sanitization import sanitize_value


def _sanitize_value_compat(raw: Optional[str]) -> Optional[str]:
    """Wrapper de compatibilidade para sanitize_value."""
    return sanitize_value(raw)


class OCRReporter:
    """
    Gerador de relatório detalhado de extração OCR.

    Produz arquivo TXT com:
    - Metadados do OCR (provedor, páginas, custo, confiança)
    - Dados extraídos (identificação, evento, diagnóstico)
    - Cronologia estruturada
    - Tratamentos e exames documentados
    - Alertas de campos ausentes
    """

    def __init__(self):
        """Inicializa o reporter."""
        pass

    def generate(
        self,
        *,
        medical_data: Any,
        output_dir: Path,
        base_filename: str,
        timestamp: str,
        pdf_name: str,
        ocr_metadata: dict,
        source_documents: list | None = None,
        extraction_metadata: dict | None = None,
    ) -> Path:
        """
        Gera relatório detalhado de extração OCR.

        Args:
            medical_data: Dados médicos estruturados (MedicalData)
            output_dir: Diretório de saída
            base_filename: Nome base do arquivo (sem extensão)
            timestamp: Timestamp formatado (YYYYMMDD_HHMMSS)
            pdf_name: Nome do PDF original
            ocr_metadata: Metadados do OCR (provedor, páginas, custo, etc.)
            source_documents: Lista de documentos processados (opcional)
            extraction_metadata: Metadados da extração Claude (opcional)

        Returns:
            Path: Caminho do arquivo de relatório gerado
        """
        summary_filename = f"OCR_SUMMARY_{base_filename}_{timestamp}.txt"
        summary_path = output_dir / summary_filename

        lines: list[str] = []
        alerts: list[str] = []

        # Cabeçalho
        lines.append("RELATÓRIO DE EXTRAÇÃO OCR")
        lines.append("=" * 70)
        lines.append(f"Arquivo de origem: {pdf_name}")

        # Detalhes do OCR
        self._add_ocr_details(lines, ocr_metadata, extraction_metadata)

        # Dados de identificação
        self._add_identification_data(lines, alerts, medical_data)

        # Dados do evento
        self._add_event_data(lines, alerts, medical_data)

        # Diagnóstico
        self._add_diagnosis_data(lines, alerts, medical_data)

        # Cronologia
        self._add_chronology_data(lines, alerts, medical_data)

        # Tratamentos
        self._add_treatments_data(lines, alerts, medical_data)

        # Exames complementares
        self._add_exams_data(lines, alerts, medical_data)

        # Documentos médicos
        self._add_medical_documents_data(lines, alerts, medical_data)

        # Fontes processadas
        if source_documents:
            self._add_source_documents(lines, source_documents)

        # Alertas
        if alerts:
            lines.append("")
            lines.append("[ALERTAS]")
            for alerta in alerts:
                lines.append(f"- ⚠️ {alerta}")

        # Questionário reconhecido
        if isinstance(ocr_metadata, dict):
            self._add_questionnaire_data(lines, ocr_metadata)
            self._add_medical_evidence_data(lines, ocr_metadata)

        # Gravar arquivo
        summary_path.write_text("\n".join(lines), encoding='utf-8')
        return summary_path

    def _add_ocr_details(
        self,
        lines: list[str],
        ocr_metadata: dict,
        extraction_metadata: dict | None
    ):
        """Adiciona seção de detalhes do OCR."""
        provider = ocr_metadata.get("ocr_provider")
        confidence = ocr_metadata.get("confidence")
        ocr_pages = ocr_metadata.get("ocr_pages")
        languages = ocr_metadata.get("languages")
        cost_usd = ocr_metadata.get("ocr_cost_usd")

        lines.append("")
        lines.append("[DETALHES DO OCR]")
        lines.append(f"- Provedor: {provider or '—'}")
        lines.append(f"- Páginas OCR: {ocr_pages if ocr_pages is not None else '—'}")
        if confidence is not None:
            lines.append(f"- Confiança média informada: {confidence:.3f}")
        if cost_usd:
            lines.append(f"- Custo estimado: ${cost_usd:.4f}")
        if languages:
            lines.append(f"- Idiomas detectados: {', '.join(languages)}")

        tokens_info = extraction_metadata.get('tokens', {}) if extraction_metadata else {}
        if tokens_info:
            total_tokens = tokens_info.get('total')
            if total_tokens is not None:
                lines.append(f"- Tokens Claude (total): {total_tokens:,}")

    def _add_identification_data(
        self,
        lines: list[str],
        alerts: list[str],
        medical_data: Any
    ):
        """Adiciona seção de dados de identificação."""
        lines.append("")
        lines.append("[DADOS DE IDENTIFICAÇÃO]")

        identificacao = getattr(medical_data, 'identificacao', None)

        nome = _sanitize_value_compat(getattr(identificacao, 'nome', None) if identificacao else None)
        cpf = _sanitize_value_compat(getattr(identificacao, 'cpf', None) if identificacao else None)
        sexo = _sanitize_value_compat(getattr(identificacao, 'sexo', None) if identificacao else None)
        idade_atual = getattr(identificacao, 'idade_atual', None) if identificacao else None
        idade_epoca = getattr(identificacao, 'idade_epoca_acidente', None) if identificacao else None
        profissao = _sanitize_value_compat(getattr(identificacao, 'profissao', None) if identificacao else None)
        data_nascimento = _sanitize_value_compat(getattr(identificacao, 'data_nascimento', None) if identificacao else None)

        def add_field(label: str, value: Optional[str], extra_alert: Optional[str] = None):
            if value:
                lines.append(f"- {label}: {value}")
            else:
                lines.append(f"- {label}: ⚠️ não identificado (verificar no documento original)")
                if extra_alert:
                    alerts.append(extra_alert)
                else:
                    alerts.append(f"{label} ausente - revisar documento original.")

        add_field("Nome", nome)
        if cpf:
            lines.append(f"- CPF: {cpf}")
        else:
            alerts.append("CPF não reconhecido pelo OCR - conferir cabeçalho do INSS.")
            lines.append("- CPF: ⚠️ não identificado")
        add_field("Sexo", sexo)
        if idade_atual:
            complemento = f" (à época do acidente: {idade_epoca} anos)" if idade_epoca else ""
            lines.append(f"- Idade atual: {idade_atual}{complemento}")
        else:
            alerts.append("Idade atual não identificada - confirmar dados cadastrais.")
            lines.append("- Idade atual: ⚠️ não identificada")
        add_field("Profissão", profissao)
        if data_nascimento:
            lines.append(f"- Data de nascimento: {data_nascimento}")

    def _add_event_data(
        self,
        lines: list[str],
        alerts: list[str],
        medical_data: Any
    ):
        """Adiciona seção de dados do evento."""
        lines.append("")
        lines.append("[DADOS DO EVENTO]")

        acidente = getattr(medical_data, 'acidente', None)
        cronologia = getattr(medical_data, 'cronologia', []) or []

        data_evento = _sanitize_value_compat(getattr(acidente, 'data', None) if acidente else None)
        if not data_evento and cronologia:
            for evento in cronologia:
                candidato = _sanitize_value_compat(getattr(evento, 'data', None))
                if candidato:
                    data_evento = candidato
                    break

        def add_field(label: str, value: Optional[str], extra_alert: Optional[str] = None):
            if value:
                lines.append(f"- {label}: {value}")
            else:
                lines.append(f"- {label}: ⚠️ não identificado (verificar no documento original)")
                if extra_alert:
                    alerts.append(extra_alert)
                else:
                    alerts.append(f"{label} ausente - revisar documento original.")

        add_field("Data do evento", data_evento, "Data do evento não reconhecida automaticamente.")
        add_field("Tipo do evento", _sanitize_value_compat(getattr(acidente, 'tipo', None) if acidente else None))
        add_field("Local", _sanitize_value_compat(getattr(acidente, 'local', None) if acidente else None))
        circunstancias = _sanitize_value_compat(getattr(acidente, 'circunstancias', None) if acidente else None)
        lines.append(f"- Circunstâncias: {circunstancias or '—'}")

    def _add_diagnosis_data(
        self,
        lines: list[str],
        alerts: list[str],
        medical_data: Any
    ):
        """Adiciona seção de diagnóstico."""
        lines.append("")
        lines.append("[DIAGNÓSTICO]")

        diagnostico = getattr(medical_data, 'diagnostico', None)

        cid_principal = _sanitize_value_compat(getattr(diagnostico, 'cid_principal', None) if diagnostico else None)

        def add_field(label: str, value: Optional[str], extra_alert: Optional[str] = None):
            if value:
                lines.append(f"- {label}: {value}")
            else:
                lines.append(f"- {label}: ⚠️ não identificado (verificar no documento original)")
                if extra_alert:
                    alerts.append(extra_alert)
                else:
                    alerts.append(f"{label} ausente - revisar documento original.")

        add_field("CID principal", cid_principal, "CID principal não identificado pelo OCR.")
        cid_secundarios = getattr(diagnostico, 'cid_secundarios', []) if diagnostico else []
        if cid_secundarios:
            secundarios = [cid for cid in cid_secundarios if _sanitize_value_compat(cid)]
            if secundarios:
                lines.append(f"- CIDs secundários: {', '.join(secundarios)}")
        descricao_diag = _sanitize_value_compat(getattr(diagnostico, 'descricao_diagnostico', None) if diagnostico else None)
        if descricao_diag:
            lines.append(f"- Descrição diagnóstica: {descricao_diag}")

    def _add_chronology_data(
        self,
        lines: list[str],
        alerts: list[str],
        medical_data: Any
    ):
        """Adiciona seção de cronologia."""
        lines.append("")
        lines.append("[CRONOLOGIA (trechos principais)]")

        cronologia = getattr(medical_data, 'cronologia', []) or []
        if cronologia:
            for evento in cronologia[:10]:
                data_evento = _sanitize_value_compat(getattr(evento, 'data', None)) or "s/d"
                descricao_evento = _sanitize_value_compat(getattr(evento, 'evento', None)) or "(descrição ausente)"
                lines.append(f"- {data_evento}: {descricao_evento}")
            if len(cronologia) > 10:
                lines.append(f"- ... (+{len(cronologia) - 10} eventos adicionais)")
        else:
            lines.append("- ⚠️ Cronologia não identificada")
            alerts.append("Estrutura de cronologia vazia - revisar extração do OCR.")

    def _add_treatments_data(
        self,
        lines: list[str],
        alerts: list[str],
        medical_data: Any
    ):
        """Adiciona seção de tratamentos."""
        lines.append("")
        lines.append("[TRATAMENTOS DOCUMENTADOS]")

        tratamentos = getattr(medical_data, 'tratamentos', []) or []
        if tratamentos:
            for tratamento in tratamentos[:12]:
                lines.append(f"- {tratamento}")
            if len(tratamentos) > 12:
                lines.append(f"- ... (+{len(tratamentos) - 12} tratamentos adicionais)")
        else:
            lines.append("- ⚠️ Nenhum tratamento registrado")
            alerts.append("Lista de tratamentos vazia - verificar atestados e laudos clínicos.")

    def _add_exams_data(
        self,
        lines: list[str],
        alerts: list[str],
        medical_data: Any
    ):
        """Adiciona seção de exames complementares."""
        lines.append("")
        lines.append("[EXAMES COMPLEMENTARES]")

        exames_complementares = getattr(medical_data, 'exames_complementares', []) or []
        if exames_complementares:
            for exame in exames_complementares[:8]:
                tipo = _sanitize_value_compat(exame.get('tipo')) if isinstance(exame, dict) else None
                data_exame = _sanitize_value_compat(exame.get('data')) if isinstance(exame, dict) else None
                resumo = _sanitize_value_compat(exame.get('resultado')) if isinstance(exame, dict) else None
                descricao = tipo or "Exame"
                detalhes = []
                if data_exame:
                    detalhes.append(data_exame)
                if resumo:
                    detalhes.append(resumo)
                detalhes_str = f" ({' | '.join(detalhes)})" if detalhes else ""
                lines.append(f"- {descricao}{detalhes_str}")
        else:
            lines.append("- ⚠️ Exames não listados")
            alerts.append("Exames complementares não foram estruturados pelo OCR.")

    def _add_medical_documents_data(
        self,
        lines: list[str],
        alerts: list[str],
        medical_data: Any
    ):
        """Adiciona seção de documentos médicos registrados."""
        lines.append("")
        lines.append("[DOCUMENTOS MÉDICOS REGISTRADOS]")

        documentos_medicos = getattr(medical_data, 'documentos_medicos', []) or []
        if documentos_medicos:
            for documento in documentos_medicos[:12]:
                tipo = _sanitize_value_compat(getattr(documento, 'tipo', None) or (documento.get('tipo') if isinstance(documento, dict) else None)) or "Documento"
                data_doc = _sanitize_value_compat(getattr(documento, 'data', None) or (documento.get('data') if isinstance(documento, dict) else None))
                profissional = _sanitize_value_compat(getattr(documento, 'profissional', None) or (documento.get('profissional') if isinstance(documento, dict) else None))
                instituicao = _sanitize_value_compat(getattr(documento, 'instituicao', None) or (documento.get('instituicao') if isinstance(documento, dict) else None))

                detalhes = []
                if data_doc:
                    detalhes.append(f"data {data_doc}")
                if instituicao:
                    detalhes.append(instituicao)

                detalhes_str = f" ({'; '.join(detalhes)})" if detalhes else ""

                if profissional:
                    lines.append(f"- {tipo}{detalhes_str} – Profissional: {profissional}")
                else:
                    lines.append(f"- {tipo}{detalhes_str} – Profissional: ⚠️ não identificado")
                    alerts.append(f"Profissional não reconhecido no documento '{tipo}' - confirmar no PDF.")
            if len(documentos_medicos) > 12:
                lines.append(f"- ... (+{len(documentos_medicos) - 12} documentos adicionais)")
        else:
            lines.append("- ⚠️ Nenhum documento médico estruturado")
            alerts.append("Lista de documentos médicos vazia - revisar OCR ou formato do PDF.")

    def _add_source_documents(self, lines: list[str], source_documents: list):
        """Adiciona seção de fontes processadas."""
        lines.append("")
        lines.append("[FONTES PROCESSADAS]")
        for doc in source_documents[:8]:
            origem = doc.get('source')
            metodo = doc.get('extraction_method')
            lines.append(f"- {origem} ({metodo})")
        if len(source_documents) > 8:
            lines.append(f"- ... (+{len(source_documents) - 8} fontes adicionais)")

    def _add_questionnaire_data(self, lines: list[str], ocr_metadata: dict):
        """Adiciona seção de questionário reconhecido."""
        questionnaire = ocr_metadata.get("questionnaire_answers")
        if questionnaire:
            lines.append("")
            lines.append("[QUESTIONÁRIO RECONHECIDO]")
            for key, value in sorted(questionnaire.items()):
                label = key.replace("_", " ").title()
                lines.append(f"- {label}: {value}")

    def _add_medical_evidence_data(self, lines: list[str], ocr_metadata: dict):
        """Adiciona seções de evidências médicas identificadas."""
        medical_evidence = ocr_metadata.get("medical_evidence")
        if not medical_evidence:
            return

        professionals_detail = medical_evidence.get("professionals_detailed") or []
        professionals = medical_evidence.get("professionals") or []
        cids_detected = medical_evidence.get("cids") or []
        documents = medical_evidence.get("documents") or []

        # Profissionais identificados
        if professionals_detail or professionals:
            lines.append("")
            lines.append("[PROFISSIONAIS IDENTIFICADOS]")
            if professionals_detail:
                for prof in professionals_detail:
                    name = prof.get("name")
                    crm = prof.get("crm")
                    rqe = prof.get("rqe")
                    extras = [item for item in [crm, rqe] if item]
                    suffix = f" ({', '.join(extras)})" if extras else ""
                    lines.append(f"- {name}{suffix}")
            else:
                for name in professionals:
                    lines.append(f"- {name}")

        # CID(s) detectados
        if cids_detected:
            lines.append("")
            lines.append("[CID(s) DETECTADOS]")
            lines.append(", ".join(cids_detected))

        # Linhas com CID
        cid_sources = medical_evidence.get("cid_sources") or []
        if cid_sources:
            lines.append("")
            lines.append("[LINHAS COM CID]")
            for cid_line in cid_sources:
                lines.append(f"- {cid_line}")

        # Documentos médicos mapeados
        if documents:
            lines.append("")
            lines.append("[DOCUMENTOS MÉDICOS MAPEADOS]")
            for doc in documents:
                partes = []
                doc_type = doc.get("type")
                if doc_type:
                    partes.append(doc_type.upper())
                date = doc.get("date")
                if date:
                    partes.append(date)
                professional = doc.get("professional") or doc.get("professionals")
                if professional:
                    if isinstance(professional, list):
                        profissional_txt = ", ".join(professional)
                    else:
                        profissional_txt = str(professional)
                    partes.append(profissional_txt)
                if doc.get("page"):
                    partes.append(f"pág. {doc['page']}")
                header = " | ".join(partes) if partes else "Documento"
                lines.append(f"- {header}")
                raw = doc.get("raw")
                if raw:
                    lines.append(f"  {raw}")
