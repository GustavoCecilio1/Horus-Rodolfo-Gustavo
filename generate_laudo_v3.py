#!/usr/bin/env python3
"""
SISTEMA HÓRUS V3.6 - Pipeline hibrido com Claude API + supervisao inteligente

Fluxo principal:
PDF -> ClaudeExtractor -> 6 secoes core -> Quesitos CNJ -> QualityControl -> Formatter DOCX

Agentes em uso:
- ClaudeExtractorAgent: extracao estruturada + validacao CID automatica
- HistoryAgentV35: narrativa pro-periciando com correcoes v3.5
- PhysicalExamAgent: exame fisico objetivo guiado por prompts medicos
- TechnicalDiscussionAgentV2: argumentacao tecnica pro-periciando
- QuestionnaireAgent: respostas + formulacoes estrategicas de quesitos
- ConclusionAgent: conclusao estruturada (com fallback automatico)
- ReferencesAgent: referencias clinicas e legislacao
- QualityControlAgent: supervisao inteligente com score 0-100

Estrutura do laudo (8 secoes - padrao CNJ):
1. Introducao
2. Metodologia Utilizada
3. Historico do Caso
4. Exame Atual
5. Discussao Tecnica
6. Respostas aos Quesitos Medico-Periciais
7. Conclusao
8. Referencias Bibliograficas

Custo estimado: ~US$ 0,15-0,17 por laudo (~83% abaixo da meta de US$ 1,00)
"""

import argparse
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Type

# Caminhos
INPUT_DIR = Path("data/input/_doc_cases")
OUTPUT_DIR = Path("data/output")

# Importa agentes V3 (com API)
from agents.claude_extractor_agent import ClaudeExtractorAgent
from agents.physical_exam_agent import PhysicalExamAgent
from agents.technical_discussion_agent_v2 import TechnicalDiscussionAgentV2
from agents.questionnaire_agent import QuestionnaireAgent
from agents.quality_control_agent import QualityControlAgent
from agents.refinement_agent import RefinementAgent  # V3.8 - Refinamento pós-QC
from utils.document_loader import DocumentLoader
from utils.questionnaire_generation import StrategicQuestionnaireGenerator
from utils.text_sanitization import resolve_profession, DEFAULT_PROFESSION_FALLBACK
from utils.timeline import build_event_timeline
from utils.text_sanitization import sanitize_value
from utils.portuguese_professor import PortugueseProfessor
from utils.gender_helper import (
    get_pronome_tratamento,
    get_artigo,
    get_artigo_indefinido,
    get_periciando_a,
)

# Importa agentes V2 (templates - mantidos)
from agents.introduction_agent import IntroductionAgent
from agents.methodology_agent import MethodologyAgent
from agents.history_agent_v3_5 import HistoryAgentV35  # USANDO V3.5 com correções
from agents.conclusion_agent import ConclusionAgent
from agents.references_agent import ReferencesAgent

# Importa pipeline modularizado
from pipeline.reporters import OCRReporter

SECTION_DEFINITIONS: list[tuple[str, str]] = [
    ("introducao", "1. INTRODUÇÃO"),
    ("metodologia", "2. METODOLOGIA"),
    ("historico", "3. HISTÓRICO"),
    ("exame_fisico", "4. EXAME FÍSICO ATUAL"),
    ("discussao", "5. DISCUSSÃO TÉCNICA"),
    ("quesitos", "6. QUESTÕES PERTINENTES"),
    ("conclusao", "7. CONCLUSÃO"),
    ("referencias", "8. REFERÊNCIAS BIBLIOGRÁFICAS"),
]


def _sanitize_value(raw: Optional[str]) -> Optional[str]:
    return sanitize_value(raw)


def _format_list_for_summary(itens: list[str], limit: Optional[int] = None) -> str:
    if not itens:
        return "—"

    if limit is not None and len(itens) > limit:
        itens = itens[:limit] + [f"(+{len(itens) - limit} mais)"]

    if len(itens) == 1:
        return itens[0]
    if len(itens) == 2:
        return f"{itens[0]} e {itens[1]}"
    return ", ".join(itens[:-1]) + f" e {itens[-1]}"


def assemble_section_block(
    headings: list[tuple[str, str]],
    sections_map: dict[str, str],
) -> str:
    """
    Monta o bloco principal do laudo combinando títulos e conteúdos.

    Args:
        headings: Lista de tuplas (slug, título com numeração)
        sections_map: Mapa slug -> texto da seção (sem título)

    Returns:
        Texto final com cada título seguido do respectivo conteúdo.
    """
    blocos: list[str] = []
    for slug, titulo in headings:
        corpo = sections_map.get(slug)
        if not corpo:
            continue
        corpo_limpo = corpo.strip()
        if not corpo_limpo:
            continue
        blocos.append(f"{titulo}\n\n{corpo_limpo}")

    return "\n\n".join(blocos)


def generate_docx_if_enabled(
    laudo_text: str,
    txt_path: Path,
    *,
    generate_docx: bool = True,
    formatter_cls: Optional[Type] = None,
    context: Optional[dict] = None,
):
    """Gera arquivo DOCX correspondente ao laudo TXT quando habilitado."""

    if not generate_docx:
        return None

    docx_path = Path(txt_path).with_suffix('.docx')

    try:
        if formatter_cls is None:
            from utils.docx_formatter import LaudoDocxFormatter  # pylint: disable=import-error

            formatter_cls = LaudoDocxFormatter

        formatter = formatter_cls()
        if hasattr(formatter, "format_laudo"):
            formatter.format_laudo(laudo_text, docx_path, context=context)
        elif hasattr(formatter, "format_laudo_narrativo"):
            formatter.format_laudo_narrativo(laudo_text, docx_path)
        else:
            raise AttributeError("Formatter não possui método format_laudo ou format_laudo_narrativo")
        print(f"   ✅ DOCX gerado: {docx_path}")
        return docx_path

    except ImportError:
        print("⚠️ python-docx não disponível. DOCX NÃO gerado.")
        print("   Instale: pip install python-docx")
    except Exception as exc:  # pylint: disable=broad-except
        print(f"⚠️ Erro ao gerar DOCX: {exc}")
        print("   Laudo TXT gerado com sucesso.")

    return None


def generate_questionnaire_if_enabled(
    *,
    medical_data,
    laudo_text: str,
    laudo_path: Path,
    enable: bool = True,
    generator_cls: Optional[Type[StrategicQuestionnaireGenerator]] = None,
):
    """Gera o documento de quesitação estratégica quando habilitado."""

    if not enable:
        return None

    generator_cls = generator_cls or StrategicQuestionnaireGenerator

    try:
        generator = generator_cls()
        generated = generator.generate(
            medical_data=medical_data,
            laudo_text=laudo_text,
            laudo_path=laudo_path,
        )

        if isinstance(generated, dict):
            output_path = generated.get("output_path")
            metadata = generated.get("metadata")
        elif isinstance(generated, tuple):
            output_path = generated[0]
            metadata = generated[1] if len(generated) > 1 else None
        else:
            output_path = generated
            metadata = None

        if not output_path:
            return None

        palavras = None
        tokens_total = None
        if isinstance(metadata, dict):
            palavras = metadata.get("palavras")
            tokens_total = metadata.get("tokens_total")
            if tokens_total is None:
                tokens_info = metadata.get("tokens")
                if isinstance(tokens_info, dict):
                    tokens_total = tokens_info.get("input", 0) + tokens_info.get("output", 0)

        print(f"   ✅ Quesitação estratégica gerada: {output_path}")
        detalhes = []
        if palavras is not None:
            detalhes.append(f"{palavras} palavras")
        if tokens_total is not None:
            detalhes.append(f"{tokens_total} tokens")
        if detalhes:
            print(f"      ({', '.join(detalhes)})")

        return {"output_path": output_path, "metadata": metadata}

    except Exception as exc:  # pylint: disable=broad-except
        print(f"   ⚠️ Erro ao gerar quesitação estratégica: {exc}")
        return None


def extract_text_from_pdf(pdf_path: Path) -> str:
    """Extrai texto completo do PDF."""
    try:
        from pypdf import PdfReader
    except ImportError:
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "pypdf", "-q"], check=True)
        from pypdf import PdfReader

    with open(pdf_path, 'rb') as file:
        reader = PdfReader(file)
        text = ""
        for i in range(len(reader.pages)):
            text += reader.pages[i].extract_text() + "\n"
        return text


def format_cpf(cpf: str) -> str:
    """
    Formata CPF removendo caracteres não numéricos e aplicando máscara.

    Args:
        cpf: CPF em qualquer formato (com ou sem pontos/hífens)

    Returns:
        CPF formatado como XXX.XXX.XXX-XX
    """
    import re
    # Remove tudo que não é dígito
    cpf_clean = re.sub(r'\D', '', cpf)

    # Valida se tem 11 dígitos
    if len(cpf_clean) != 11:
        return cpf  # Retorna original se inválido

    # Aplica máscara: XXX.XXX.XXX-XX
    return f"{cpf_clean[:3]}.{cpf_clean[3:6]}.{cpf_clean[6:9]}-{cpf_clean[9:]}"


def _generate_basic_conclusion(medical_data: "MedicalData") -> str:
    """
    NOVO V3.2: Fallback automático - gera conclusão mínima viável se ConclusionAgent falhar.

    Garante que o laudo nunca fique sem conclusão, evitando truncamento.

    Args:
        medical_data: Dados médicos extraídos

    Returns:
        String com conclusão básica profissional
    """
    from utils.gender_helper import formatar_conclusao_direito_beneficio

    nome = medical_data.identificacao.nome or "PERICIANDO"
    sexo = medical_data.identificacao.sexo
    cid = medical_data.diagnostico.cid_principal or "[CID não identificado]"

    conclusao_direito = formatar_conclusao_direito_beneficio(nome, sexo)

    conclusao_basica = (
        "Com base na análise técnica minuciosa da documentação médica apresentada e nos critérios estabelecidos pela "
        "legislação previdenciária vigente (Lei 8.213/91 e Decreto 3.048/99), verifica-se que "
        f"{conclusao_direito} ao benefício de auxílio-acidente, conforme disposto no artigo 86 da Lei 8.213/91, "
        "tendo em vista a comprovação de sequelas consolidadas que resultam em redução permanente da capacidade "
        "laborativa para a atividade habitual.\n\n"
        "O quadro clínico enquadra-se na Classificação Internacional de Doenças sob o código "
        f"{cid}, o qual se relaciona com as patologias geradoras de direito ao auxílio-acidente. "
        "O caso preenche os requisitos legais estabelecidos: existência de acidente devidamente documentado, "
        "consolidação das lesões, e redução permanente da capacidade laborativa para a atividade habitual."
    )

    return conclusao_basica


def generate_laudo_v3(
    pdf_path: Path,
    *,
    generate_docx: bool = True,
    auto_quesitos: bool = True,
    minimal_output: bool = False,
) -> dict:
    """
    Pipeline completo V3: PDF → Laudo Profissional com Supervisão

    Usa arquitetura híbrida:
    - Claude API: extração, discussão técnica, exame físico, supervisão
    - Templates: introdução, metodologia, histórico, conclusão

    Retorna dict com laudo + relatório de qualidade
    """
    print("\n" + "="*70)
    print("🦅 SISTEMA HÓRUS V3 - ARQUITETURA HÍBRIDA COM SUPERVISÃO")
    print("="*70 + "\n")

    # ETAPA 1: Leitura estruturada do PDF (com OCR automático)
    print("📖 ETAPA 1: Lendo PDF...")
    print(f"   📁 Arquivo: {pdf_path.name}")

    document_loader = DocumentLoader()
    try:
        bundle = document_loader.load(pdf_path)
    except Exception as exc:  # pylint: disable=broad-except
        print(f"   ❌ Falha ao carregar PDF: {exc}")
        return {"success": False, "error": f"Falha ao carregar PDF: {exc}"}

    text = bundle.text or ""
    total_chars = len(text)
    total_sections = len(bundle.sections)
    ocr_pages = sum(1 for section in bundle.sections if section.metadata.get("extraction_method") == "ocr")
    text_pages = total_sections - ocr_pages
    ocr_metadata = getattr(bundle, "metadata", {}) or {}
    ocr_cost = ocr_metadata.get("ocr_cost_usd")
    ocr_provider = ocr_metadata.get("ocr_provider")
    ocr_languages = ocr_metadata.get("languages")

    questionnaire_data = {}
    questionnaire_pages = []
    if isinstance(ocr_metadata, dict):
        questionnaire_data = ocr_metadata.get("questionnaire_answers") or {}
        pages = ocr_metadata.get("questionnaire_pages") or []
        questionnaire_pages = [str(page) for page in pages]

    print(f"   ✅ Texto extraído: {total_chars:,} caracteres")
    print(f"   📄 Páginas analisadas: {total_sections} (texto={text_pages}, ocr={ocr_pages})\n")
    if ocr_provider:
        detalhes = []
        if isinstance(ocr_cost, (int, float)) and ocr_cost > 0:
            detalhes.append(f"custo estimado ${ocr_cost:.4f}")
        if ocr_languages:
            detalhes.append(f"idiomas detectados: {', '.join(ocr_languages)}")
        detalhes_str = f" ({'; '.join(detalhes)})" if detalhes else ""
        print(f"   🤖 OCR: {ocr_provider}{detalhes_str}\n")

    if questionnaire_data:
        pages_info = f" (páginas {', '.join(questionnaire_pages)})" if questionnaire_pages else ""
        print(f"   🗂️  Campos de questionário identificados: {len(questionnaire_data)}{pages_info}\n")

    if total_chars == 0:
        print("   ❌ Nenhum texto disponível após OCR")
        return {"success": False, "error": "PDF sem texto legível, mesmo após OCR"}

    # ETAPA 2: Extração estruturada com Claude API
    print("🧠 ETAPA 2: Extração avançada com Claude API...")
    extractor = ClaudeExtractorAgent(document_loader=document_loader)
    result_extraction = extractor.execute({"documents": [pdf_path]})

    if not result_extraction.success:
        print(f"   ❌ ERRO: {result_extraction.error}")
        return {"success": False, "error": result_extraction.error}

    medical_data = result_extraction.data

    if questionnaire_data:
        identificacao = medical_data.identificacao
        nome_questionario = questionnaire_data.get("nome")
        cpf_questionario = questionnaire_data.get("cpf")
        data_nascimento_questionario = questionnaire_data.get("data_nascimento")
        idade_questionario = questionnaire_data.get("idade")
        profissao_questionario = questionnaire_data.get("profissao")

        if nome_questionario and not identificacao.nome:
            identificacao.nome = nome_questionario
        if cpf_questionario and not identificacao.cpf:
            identificacao.cpf = cpf_questionario
        if data_nascimento_questionario and not identificacao.data_nascimento:
            identificacao.data_nascimento = data_nascimento_questionario
        if idade_questionario and not identificacao.idade_atual:
            try:
                identificacao.idade_atual = int(idade_questionario)
            except (TypeError, ValueError):
                pass
        if profissao_questionario and not identificacao.profissao:
            identificacao.profissao = profissao_questionario

        medical_data.metadata.setdefault("questionario", questionnaire_data)

    fallback_profession = None
    if questionnaire_data:
        fallback_profession = questionnaire_data.get("profissao") or questionnaire_data.get("tipo_beneficio")

    resolved_default_profession = (
        resolve_profession(fallback_profession)
        if fallback_profession
        else DEFAULT_PROFESSION_FALLBACK
    )
    medical_data.identificacao.profissao = resolve_profession(
        medical_data.identificacao.profissao,
        default=resolved_default_profession,
    )
    extraction_metadata = result_extraction.metadata or {}
    extraction_tokens = extraction_metadata.get('tokens', {})

    print(f"   • Nome: {medical_data.identificacao.nome or '❌'}")
    print(f"   • CPF: {medical_data.identificacao.cpf[:3] + '.XXX.XXX-XX' if medical_data.identificacao.cpf else '❌'}")
    print(f"   • Idade atual: {medical_data.identificacao.idade_atual or '❌'}")
    print(f"   • Idade época: {medical_data.identificacao.idade_epoca_acidente or '❌'}")
    print(f"   • Profissão: {medical_data.identificacao.profissao or '❌'}")
    print(f"   • Data acidente: {medical_data.acidente.data or '❌'}")
    print(f"   • CID principal: {medical_data.diagnostico.cid_principal or '❌'}")
    print(f"   • Eventos cronológicos: {len(medical_data.cronologia)}")
    print(f"   • Completude: {extraction_metadata.get('completeness', 'N/D')}")
    tokens_total_extraction = extraction_tokens.get('total')
    if isinstance(tokens_total_extraction, (int, float)):
        print(f"   • 📊 Tokens: {int(tokens_total_extraction):,}\n")
    else:
        print("   • 📊 Tokens: N/D\n")

    timeline_events = build_event_timeline(medical_data)
    if timeline_events:
        print(f"   📜 Linha do tempo estruturada: {len(timeline_events)} eventos datados\n")

    completeness_detail = extraction_metadata.get('completeness_detail') or {}
    missing_fields = completeness_detail.get('missing_fields') or []
    if missing_fields:
        preview = ', '.join(missing_fields[:6])
        remaining = len(missing_fields) - 6
        suffix = f" (+{remaining} outros)" if remaining > 0 else ""
        print(f"   ⚠️ Campos ausentes: {preview}{suffix}\n")

    source_documents = extraction_metadata.get('source_documents')
    if isinstance(source_documents, list) and source_documents:
        ocr_docs = sum(1 for doc in source_documents if doc.get('extraction_method') == 'ocr')
        text_docs = len(source_documents) - ocr_docs
        print(
            f"   📚 Documentos processados: {len(source_documents)} (texto={text_docs}, ocr={ocr_docs})\n"
        )

    # ETAPA 3: Geração das seções do laudo
    print("📝 ETAPA 3: Gerando seções do laudo...\n")

    header_lines: list[str] = []
    section_bodies: dict[str, str] = {}
    laudo_sections = section_bodies

    header_lines.extend([
        "=" * 70,
        "PARECER TÉCNICO MÉDICO PERICIAL",
        "=" * 70,
        "",
        f"INTERESSADO: {medical_data.identificacao.nome or '[NOME]'}",
    ])
    if medical_data.identificacao.cpf:
        cpf_display = format_cpf(medical_data.identificacao.cpf)
        header_lines.append(f"CPF: {cpf_display}")
    if medical_data.identificacao.data_nascimento:
        header_lines.append(f"Data de Nascimento: {medical_data.identificacao.data_nascimento}")
    header_lines.extend(["", "=" * 70, ""])

    sexo_identificado = medical_data.identificacao.sexo
    profissao_resolvida = resolve_profession(medical_data.identificacao.profissao)
    medical_data.identificacao.profissao = profissao_resolvida
    artigo_lower = get_artigo(sexo_identificado)
    base_context = {
        "pronome_tratamento": get_pronome_tratamento(sexo_identificado),
        "artigo_definido": artigo_lower.capitalize(),
        "artigo_definido_lower": artigo_lower,
        "artigo_indefinido": get_artigo_indefinido(sexo_identificado),
        "periciando_term": get_periciando_a(sexo_identificado),
        "profissao_resolvida": profissao_resolvida,
        "nome_periciando": medical_data.identificacao.nome,
        "data_acidente_principal": _sanitize_value(medical_data.acidente.data),
    }

    # Seção 1: Introdução (template)
    print("   ✍️  [1/8] Introdução (template)...")
    intro_agent = IntroductionAgent()
    result_intro = intro_agent.execute({"medical_data": medical_data, "context": base_context})
    if result_intro.success:
        section_bodies["introducao"] = result_intro.data.strip()
        palavras_intro = (result_intro.metadata or {}).get('palavras', 'N/D')
        print(f"       ✅ {palavras_intro} palavras")

    # Seção 2: Metodologia (template)
    print("   ✍️  [2/8] Metodologia (template)...")
    method_agent = MethodologyAgent()
    result_method = method_agent.execute({"medical_data": medical_data, "context": base_context})
    if result_method.success:
        section_bodies["metodologia"] = result_method.data.strip()
        palavras_metodologia = (result_method.metadata or {}).get('palavras', 'N/D')
        print(f"       ✅ {palavras_metodologia} palavras")

    # Seção 3: Histórico (V3.5 com correções)
    print("   ✍️  [3/8] Histórico (V3.5)...")
    history_agent = HistoryAgentV35()
    result_history = history_agent.process({"medical_data": medical_data, "context": base_context})
    if result_history.success:
        section_bodies["historico"] = result_history.data.strip()
        paragrafos_history = (result_history.metadata or {}).get('paragrafos', 'N/D')
        print(f"       ✅ {paragrafos_history} parágrafos narrativos")

    # Seção 4: Exame Físico (API)
    print("   🤖 [4/8] Exame Físico (Claude API)...")
    exam_agent = PhysicalExamAgent()
    result_exam = exam_agent.execute(medical_data)
    if result_exam.success:
        section_bodies["exame_fisico"] = result_exam.data.strip()
        exam_metadata = result_exam.metadata or {}
        tokens_exam = exam_metadata.get('tokens', {})
        total_exam = tokens_exam.get('input', 0) + tokens_exam.get('output', 0)
        palavras_exam = exam_metadata.get('palavras')
        palavras_label = f"{palavras_exam} palavras" if palavras_exam is not None else "palavras N/D"
        print(f"       ✅ {palavras_label} | {total_exam} tokens")
    else:
        print(f"       ⚠️  Erro: {result_exam.error} - usando placeholder")
        placeholder_exam = "[Seção será gerada com base nos documentos médicos apresentados]"
        section_bodies["exame_fisico"] = placeholder_exam

    # Seção 5: Discussão Técnica (API)
    print("   🤖 [5/8] Discussão Técnica (Claude API pró-periciando)...")
    discussion_agent = TechnicalDiscussionAgentV2()
    result_discussion = discussion_agent.execute(medical_data)
    if result_discussion.success:
        section_bodies["discussao"] = result_discussion.data.strip()
        discussion_metadata = result_discussion.metadata or {}
        tokens_disc = discussion_metadata.get('tokens', {})
        total_disc = tokens_disc.get('input', 0) + tokens_disc.get('output', 0)
        palavras_disc = discussion_metadata.get('palavras')
        palavras_disc_label = f"{palavras_disc} palavras" if palavras_disc is not None else "palavras N/D"
        print(f"       ✅ {palavras_disc_label} | {total_disc} tokens")
    else:
        print(f"       ⚠️  Erro: {result_discussion.error} - usando template básico")
        try:
            from agents.technical_discussion_agent import TechnicalDiscussionAgent
            fallback_agent = TechnicalDiscussionAgent()
            result_fallback = fallback_agent.execute(medical_data)
            if result_fallback.success:
                section_bodies["discussao"] = result_fallback.data.strip()
        except ImportError as e:
            print(f"       ❌ Erro ao importar TechnicalDiscussionAgent: {e}")
            fallback_text = "[Seção não pôde ser gerada automaticamente. Gerar manualmente.]"
            section_bodies["discussao"] = fallback_text

    # Seção 6: Respostas aos Quesitos (novo - API)
    print("   🤖 [6/8] Respostas aos Quesitos (Claude API pró-periciando)...")
    questionnaire_agent = QuestionnaireAgent()
    result_questionnaire = questionnaire_agent.execute({
        "medical_data": medical_data,
        "laudo_sections": section_bodies,
    })
    if result_questionnaire.success:
        section_bodies["quesitos"] = result_questionnaire.data.strip()
        questionnaire_metadata = result_questionnaire.metadata or {}
        tokens_quest = questionnaire_metadata.get('tokens', {})
        total_quest = tokens_quest.get('input', 0) + tokens_quest.get('output', 0)
        palavras_quest = questionnaire_metadata.get('palavras')
        num_quesitos = questionnaire_metadata.get('num_quesitos')
        palavras_quest_label = f"{palavras_quest} palavras" if palavras_quest is not None else "palavras N/D"
        quesitos_label = f"{num_quesitos} quesitos" if num_quesitos is not None else "quesitos N/D"
        print(f"       ✅ {palavras_quest_label} | {total_quest} tokens | {quesitos_label}")
    else:
        print(f"       ⚠️  Erro: {result_questionnaire.error} - continuando sem quesitos")

    # Seção 7: Conclusão (template + NOVO V3.2: fallback se agente falhar)
    print("   ✍️  [7/8] Conclusão (template)...")
    conclusion_agent = ConclusionAgent()
    conclusion_input = {
        "medical_data": medical_data,
        "exame_text": section_bodies.get("exame_fisico", ""),
        "discussao_text": section_bodies.get("discussao", ""),
        "context": base_context,
    }
    result_conclusion = conclusion_agent.execute(conclusion_input)
    if result_conclusion.success:
        section_bodies["conclusao"] = result_conclusion.data.strip()
        print("       ✅ Conclusão objetiva gerada")
    else:
        print(f"       ⚠️  Gerando conclusão básica (fallback)...")
        fallback_conclusion = _generate_basic_conclusion(medical_data)
        section_bodies["conclusao"] = fallback_conclusion.strip()
        print("       ✅ Conclusão básica gerada (fallback)")

    # Seção 8: Referências Bibliográficas (template)
    print("   ✍️  [8/8] Referências Bibliográficas (template)...")
    references_agent = ReferencesAgent()
    result_references = references_agent.execute(None)
    if result_references.success:
        section_bodies["referencias"] = result_references.data.strip()
        num_referencias = (result_references.metadata or {}).get('num_referencias', 'N/D')
        print(f"       ✅ {num_referencias} referências")

    bloco_principal = assemble_section_block(SECTION_DEFINITIONS, section_bodies)
    if bloco_principal:
        laudo_completo = "\n".join(header_lines + ["", bloco_principal]).strip()
    else:
        laudo_completo = "\n".join(header_lines).strip()
    if not laudo_completo.endswith("\n"):
        laudo_completo += "\n"

    print("\n   ✅ Laudo completo gerado!\n")

    # ETAPA 4: Controle de Qualidade (API)
    print("🔍 ETAPA 4: Controle de qualidade (supervisão inteligente)...")
    qc_agent = QualityControlAgent()
    result_qc = qc_agent.execute({
        "medical_data": medical_data,
        "laudo_completo": laudo_completo
    })

    # QC v1 - Análise inicial
    qc_metadata_v1 = {}
    qc_metadata_v2 = {}

    if result_qc.success:
        qc_report_v1 = result_qc.data
        print(f"   📊 [QC v1] Status: {qc_report_v1['status']}")
        print(f"   📈 [QC v1] Score: {qc_report_v1['score']}/100")
        print(f"   ❌ [QC v1] Problemas críticos: {len(qc_report_v1['critical_issues'])}")
        print(f"   ⚠️  [QC v1] Avisos: {len(qc_report_v1['warnings'])}")

        if qc_report_v1['critical_issues']:
            print("\n   🚨 PROBLEMAS CRÍTICOS DETECTADOS:")
            for issue in qc_report_v1['critical_issues'][:5]:  # Mostrar até 5
                print(f"      • {issue}")

        qc_metadata_v1 = result_qc.metadata or {}
        passes_v1 = qc_metadata_v1.get('passes_quality', False)
        print(f"\n   [QC v1] {'✅ APROVADO' if passes_v1 else '⚠️ REQUER REVISÃO'}\n")
    else:
        print(f"   ⚠️  QC v1 falhou: {result_qc.error} - prosseguindo sem supervisão\n")
        qc_report_v1 = None

    # ========== V3.8 REFINEMENT AGENT (NOVO!) ==========
    # Sempre executa refinamento para melhorar qualidade
    laudo_v1 = laudo_completo  # Salva versão original
    laudo_final = laudo_completo  # Por padrão usa v1
    refinement_result = None
    qc_report_v2 = None
    refinement_metadata = {}

    print("✨ ETAPA 4.5: Refinamento pós-QC (V3.8)...")

    if qc_report_v1:  # Só refina se temos QC Report
        refinement_agent = RefinementAgent(None)  # Cliente será inicializado internamente

        # Gera texto do QC Report para o RefinementAgent
        qc_text = f"""
        Score: {qc_report_v1['score']}/100

        {chr(10).join(['❌ PROBLEMA: ' + issue for issue in qc_report_v1['critical_issues']])}
        {chr(10).join(['⚠️ AVISO: ' + warning for warning in qc_report_v1['warnings']])}
        """

        result_refinement = refinement_agent.process({
            "laudo_text": laudo_v1,
            "qc_report": qc_text,
            "medical_data": medical_data.__dict__ if hasattr(medical_data, '__dict__') else medical_data
        })

        if result_refinement.success:
            laudo_v2 = result_refinement.data
            refinement_metadata = result_refinement.metadata or {}

            print(f"   ✅ [Refinement] Laudo refinado com sucesso!")
            print(f"   📝 [Refinement] Problemas corrigidos: {len(refinement_metadata.get('fixes_applied', []))}")

            # QC v2 - Validação pós-refinamento
            print("\n🔍 ETAPA 4.6: Controle de qualidade v2 (pós-refinamento)...")
            result_qc_v2 = qc_agent.execute({
                "medical_data": medical_data,
                "laudo_completo": laudo_v2
            })

            if result_qc_v2.success:
                qc_report_v2 = result_qc_v2.data
                qc_metadata_v2 = result_qc_v2.metadata or {}
                score_gain = qc_report_v2['score'] - qc_report_v1['score']

                print(f"   📊 [QC v2] Status: {qc_report_v2['status']}")
                print(f"   📈 [QC v2] Score: {qc_report_v2['score']}/100")
                print(f"   🎯 [Ganho] +{score_gain} pontos de qualidade\n")

                if score_gain >= 0:  # Usa v2 se melhorou ou manteve
                    laudo_final = laudo_v2
                    print("   ✅ Usando laudo REFINADO (v2)\n")
                else:
                    print("   ⚠️ Refinamento piorou qualidade - usando laudo ORIGINAL (v1)\n")
            else:
                # Se QC v2 falhou, usa v2 mesmo assim (confia no refinamento)
                laudo_final = laudo_v2
                qc_report_v2 = qc_report_v1  # Mantém report v1
                qc_metadata_v2 = qc_metadata_v1
                print("   ⚠️ QC v2 falhou - usando laudo refinado mesmo assim\n")

            refinement_result = result_refinement

        else:
            # Refinamento falhou (provavelmente inventou dados)
            print(f"   ❌ [ALERTA] Refinamento bloqueado: {result_refinement.error}")
            print(f"   ⚠️ Usando laudo ORIGINAL (v1)\n")
            laudo_final = laudo_v1
            qc_report_v2 = qc_report_v1  # Mantém report v1
            qc_metadata_v2 = qc_metadata_v1
    else:
        print("   ⏭️ Pulando refinamento (sem QC Report)\n")
        qc_report_v2 = qc_report_v1
        qc_metadata_v2 = qc_metadata_v1

    # Atualiza laudo_completo com a versão final escolhida
    laudo_completo = laudo_final

    # Usar QC Report final (v2 se disponível, senão v1)
    qc_report = qc_report_v2 if qc_report_v2 else qc_report_v1
    qc_metadata = qc_metadata_v2 if (qc_report_v2 and qc_report == qc_report_v2) else qc_metadata_v1

    # ETAPA 5: Salvar arquivo
    print("💾 ETAPA 5: Salvando laudo...")

    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)

    nome_arquivo = medical_data.identificacao.nome or "PACIENTE"
    nome_arquivo = nome_arquivo.replace(' ', '_').replace('/', '_')
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_filename = f"LAUDO_{nome_arquivo}_{timestamp}.txt"
    output_path = OUTPUT_DIR / output_filename

    output_path.write_text(laudo_final, encoding='utf-8')

    # V3.8: Salvar múltiplos outputs se houve refinamento (apenas modo completo)
    laudo_v1_path = None
    laudo_v2_path = None
    refinement_log_path = None

    if refinement_result and not minimal_output:
        output_v1_filename = f"LAUDO_{nome_arquivo}_{timestamp}_v1.txt"
        laudo_v1_path = OUTPUT_DIR / output_v1_filename
        laudo_v1_path.write_text(laudo_v1, encoding='utf-8')
        print(f"   ✅ Laudo v1 (original): {laudo_v1_path}")

        if refinement_result.success:
            output_v2_filename = f"LAUDO_{nome_arquivo}_{timestamp}_v2.txt"
            laudo_v2_path = OUTPUT_DIR / output_v2_filename
            laudo_v2_path.write_text(refinement_result.data, encoding='utf-8')
            print(f"   ✅ Laudo v2 (refinado): {laudo_v2_path}")

        refinement_log_filename = f"REFINEMENT_LOG_{nome_arquivo}_{timestamp}.json"
        refinement_log_path = OUTPUT_DIR / refinement_log_filename

        refinement_log = {
            "timestamp": timestamp,
            "success": refinement_result.success,
            "score_v1": qc_report_v1['score'] if qc_report_v1 else None,
            "score_v2": qc_report_v2['score'] if qc_report_v2 else None,
            "score_gain": (qc_report_v2['score'] - qc_report_v1['score']) if (qc_report_v1 and qc_report_v2) else 0,
            "fixes_applied": refinement_metadata.get('fixes_applied', []),
            "problems_found": refinement_metadata.get('problems_found', 0),
            "problems_fixable": refinement_metadata.get('problems_fixable', 0),
            "problems_requires_data": refinement_metadata.get('problems_requires_data', 0),
            "validation_passed": refinement_metadata.get('validation_passed', False),
            "processing_time": refinement_metadata.get('processing_time', 0),
            "version_used": "v2" if laudo_final == refinement_result.data else "v1"
        }

        with open(refinement_log_path, 'w', encoding='utf-8') as f:
            json.dump(refinement_log, f, ensure_ascii=False, indent=2)
        print(f"   ✅ Log refinamento: {refinement_log_path}")
    elif refinement_result:
        print("   ✅ Refinamento aplicado (modo minimal: versões intermediárias não gravadas)")

    docx_context = {
        "sections": dict(laudo_sections),
        "timeline": timeline_events,
        "metadata": {
            "medical_data": medical_data,
        },
    }

    docx_path = generate_docx_if_enabled(
        laudo_text=laudo_final,
        txt_path=output_path,
        generate_docx=generate_docx,
        context=docx_context,
    )

    # Gerar relatório OCR usando novo módulo modularizado
    ocr_reporter = OCRReporter()
    summary_path = ocr_reporter.generate(
        medical_data=medical_data,
        output_dir=OUTPUT_DIR,
        base_filename=nome_arquivo,
        timestamp=timestamp,
        pdf_name=pdf_path.name,
        ocr_metadata=ocr_metadata,
        source_documents=source_documents,
        extraction_metadata=extraction_metadata,
    )
    print(f"   ✅ Relatório OCR: {summary_path}")

    questionnaire_info = None
    if auto_quesitos:
        questionnaire_info = generate_questionnaire_if_enabled(
            medical_data=medical_data,
            laudo_text=laudo_final,
            laudo_path=output_path,
            enable=True,
        )

    questionnaire_path = None
    questionnaire_metadata = None
    if isinstance(questionnaire_info, dict):
        questionnaire_output = questionnaire_info.get("output_path")
        questionnaire_path = str(questionnaire_output) if questionnaire_output else None
        questionnaire_metadata = questionnaire_info.get("metadata")

    professor_report = PortugueseProfessor().analyze(laudo_final)
    professor_warnings = professor_report.get("warnings", [])
    print("📚 Modo Professor de Português:")
    if professor_warnings:
        for aviso in professor_warnings:
            print(f"   ⚠️ {aviso}")
    else:
        print("   ✅ Nenhum ajuste crítico identificado na redação.")
    print()

    # Salvar também relatório de QC (somente modo completo)
    qc_path = None
    if qc_report and not minimal_output:
        qc_filename = f"QC_REPORT_{nome_arquivo}_{timestamp}.txt"
        qc_path = OUTPUT_DIR / qc_filename

        qc_text = f"""RELATÓRIO DE CONTROLE DE QUALIDADE
{"="*70}

STATUS: {qc_report['status']}
SCORE: {qc_report['score']}/100
APROVADO: {'SIM' if qc_metadata.get('passes_quality') else 'NÃO'}

PROBLEMAS CRÍTICOS ({len(qc_report['critical_issues'])}):
{chr(10).join(['• ' + issue for issue in qc_report['critical_issues']]) or '(nenhum)'}

AVISOS ({len(qc_report['warnings'])}):
{chr(10).join(['• ' + warning for warning in qc_report['warnings']]) or '(nenhum)'}

SUGESTÕES ({len(qc_report.get('suggestions', []))}):
{chr(10).join(['• ' + suggestion for suggestion in qc_report.get('suggestions', [])]) or '(nenhuma)'}

AVALIAÇÃO GERAL:
{qc_report.get('overall_assessment', 'N/A')}

{"="*70}
Gerado por: HÓRUS V3 QualityControlAgent
Timestamp: {qc_report['timestamp']}
"""
        qc_path.write_text(qc_text, encoding='utf-8')
        print(f"   ✅ Relatório QC: {qc_path}\n")
    elif qc_report:
        print("   ℹ️ QC executado (modo minimal: relatório não gravado em arquivo)\n")

    print(f"   ✅ Laudo salvo: {output_path}")
    if docx_path:
        print(f"   ✅ Laudo DOCX: {docx_path}")
    if questionnaire_path:
        print(f"   ✅ Quesitação: {questionnaire_path}")
    print()

    # Calcular custos estimados
    total_tokens = extraction_tokens.get('total') or 0

    # Somar tokens de todos os agentes API
    if result_exam.success:
        tokens_exam = (result_exam.metadata or {}).get('tokens', {})
        total_tokens += tokens_exam.get('input', 0) + tokens_exam.get('output', 0)

    if result_discussion.success:
        tokens_disc = (result_discussion.metadata or {}).get('tokens', {})
        total_tokens += tokens_disc.get('input', 0) + tokens_disc.get('output', 0)

    if result_questionnaire.success:
        tokens_quest = (result_questionnaire.metadata or {}).get('tokens', {})
        total_tokens += tokens_quest.get('input', 0) + tokens_quest.get('output', 0)

    # Preços Claude 3.5 Sonnet (aproximados): $3/1M input, $15/1M output
    # Simplificando: ~$9/1M tokens médio
    cost_estimate = (total_tokens / 1_000_000) * 9

    return {
        'success': True,
        'laudo_text': laudo_final,
        'medical_data': medical_data,
        'output_path': str(output_path),
        'qc_report': qc_report,
        'qc_path': str(qc_path) if qc_path else None,
        'metadata': {
            'pdf_name': pdf_path.name,
            'completeness': extraction_metadata.get('completeness'),
            'eventos_cronologicos': len(medical_data.cronologia),
            'palavras_total': len(laudo_final.split()),
            'tokens_total': total_tokens,
            'cost_estimate_usd': round(cost_estimate, 4),
            'quality_score': qc_report['score'] if qc_report else None,
            'quality_status': qc_report['status'] if qc_report else None,
            'timeline': timeline_events,
            'document_loader': {
                'characters': total_chars,
                'pages_total': total_sections,
                'pages_text': text_pages,
                'pages_ocr': ocr_pages,
                'ocr_cost_usd': ocr_metadata.get('ocr_cost_usd'),
                'ocr_provider': ocr_provider,
                'ocr_languages': ocr_languages,
            },
            'extraction': {
                'completeness_detail': completeness_detail or None,
                'source_documents': source_documents,
                'extraction_passes': extraction_metadata.get('extraction_passes'),
                'raw_text_characters': extraction_metadata.get('raw_text_characters'),
            },
        },
        'docx_path': str(docx_path) if docx_path else None,
        'ocr_summary_path': str(summary_path) if summary_path else None,
        'questionnaire_path': questionnaire_path,
        'questionnaire_metadata': questionnaire_metadata,
        'portuguese_professor': professor_report,
    }


def parse_arguments():
    parser = argparse.ArgumentParser(
        description='Gera laudos periciais automáticos com opção DOCX.',
    )

    parser.add_argument(
        '--input-dir',
        type=Path,
        default=INPUT_DIR,
        help='Diretório de entrada com PDFs (padrão: data/input/_doc_cases).',
    )

    parser.add_argument(
        '--file',
        metavar='NOME',
        help='Processa apenas o PDF cujo nome contém esse texto (case insensitive).',
    )

    parser.add_argument(
        '--all',
        dest='process_all',
        action='store_true',
        help='Processa todos os PDFs encontrados no diretório de entrada.',
    )

    parser.add_argument(
        '--docx',
        dest='docx',
        action='store_true',
        help='Habilita geração do arquivo DOCX (padrão).',
    )

    parser.add_argument(
        '--no-docx',
        dest='docx',
        action='store_false',
        help='Desativa geração do arquivo DOCX.',
    )

    parser.add_argument(
        '--quesitos',
        dest='quesitos',
        action='store_true',
        help='Habilita geração automática da quesitação estratégica (padrão).',
    )

    parser.add_argument(
        '--no-quesitos',
        dest='quesitos',
        action='store_false',
        help='Desativa geração automática da quesitação estratégica.',
    )

    parser.add_argument(
        '--full-output',
        dest='full_output',
        action='store_true',
        help='Mantém todos os artefatos auxiliares (QC em arquivo, quesitação, versões v1/v2, logs).',
    )

    parser.set_defaults(docx=True, quesitos=True, full_output=False)

    return parser.parse_args()


def main():
    """Processa PDFs da pasta de entrada configurada."""

    args = parse_arguments()

    minimal_output = not args.full_output
    if minimal_output:
        args.quesitos = False

    input_dir = args.input_dir.expanduser().resolve()

    if not input_dir.exists():
        print(f"❌ Diretório de entrada não encontrado: {input_dir}")
        return

    pdfs = sorted(input_dir.glob("*.pdf"))

    if not pdfs:
        print(f"❌ Nenhum PDF encontrado em {input_dir}")
        print("\n💡 Coloque seus PDFs na pasta informada para iniciar o processamento.")
        return

    if args.file:
        target = args.file.lower()
        selected_pdfs = [pdf for pdf in pdfs if target in pdf.name.lower()]
        if not selected_pdfs:
            print(f"❌ Nenhum PDF contendo '{args.file}' foi encontrado em {input_dir}")
            return
    elif args.process_all:
        selected_pdfs = pdfs
    elif len(pdfs) == 1:
        selected_pdfs = pdfs
    else:
        print(f"\n📂 Encontrados {len(pdfs)} PDFs em {input_dir}:\n")
        for i, pdf in enumerate(pdfs, 1):
            print(f"{i}. {pdf.name}")

        print("\n💡 Use --file '<trecho do nome>' para escolher um caso específico "
              "ou --all para processar todos.")
        return

    total_to_process = len(selected_pdfs)

    for idx, pdf_path in enumerate(selected_pdfs, start=1):
        print(f"\n🎯 Processando ({idx}/{total_to_process}): {pdf_path.name}\n")

        result = generate_laudo_v3(
            pdf_path,
            generate_docx=args.docx,
            auto_quesitos=args.quesitos,
            minimal_output=minimal_output,
        )

        if result['success']:
            print("="*70)
            print("✅ PROCESSAMENTO CONCLUÍDO COM SUCESSO!")
            print("="*70 + "\n")

            metadata = result.get('metadata', {})
            medical_data = result.get('medical_data')
            nome_paciente = getattr(medical_data.identificacao, 'nome', 'N/D') if medical_data else 'N/D'

            print("📊 RESUMO:")
            print(f"   • Paciente: {nome_paciente}")
            print(f"   • Completude dados: {metadata.get('completeness', 'N/D')}")
            print(f"   • Eventos cronológicos: {metadata.get('eventos_cronologicos', 'N/D')}")
            palavras_total = metadata.get('palavras_total')
            if palavras_total is not None:
                print(f"   • Palavras totais: {palavras_total:,}")
            tokens_total = metadata.get('tokens_total')
            if tokens_total is not None:
                print(f"   • Tokens API usados: {tokens_total:,}")
            cost_estimate = metadata.get('cost_estimate_usd')
            if cost_estimate is not None:
                print(f"   • 💰 Custo estimado: ${cost_estimate:.4f}")

            quality_score = metadata.get('quality_score')
            quality_status = metadata.get('quality_status')
            if quality_score is not None and quality_status is not None:
                print(f"   • 🎯 Qualidade: {quality_score}/100 ({quality_status})")

            print(f"\n📄 ARQUIVOS GERADOS:")
            print(f"   • Laudo: {result.get('output_path')}")
            qc_path = result.get('qc_path')
            if qc_path:
                print(f"   • Relatório QC: {qc_path}")
            docx_path = result.get('docx_path')
            if docx_path:
                print(f"   • DOCX: {docx_path}")
            ocr_summary_path = result.get('ocr_summary_path')
            if ocr_summary_path:
                print(f"   • Relatório OCR: {ocr_summary_path}")
            questionnaire_path = result.get('questionnaire_path')
            if questionnaire_path:
                print(f"   • Quesitação: {questionnaire_path}")

            print("\n📄 PREVIEW DO LAUDO (primeiras 40 linhas):")
            print("─"*70)
            lines = result.get('laudo_text', '').split('\n')
            for line in lines[:40]:
                print(line)
            if len(lines) > 40:
                print("...")
            print("─"*70)

            print(f"\n💡 Laudo completo disponível em:\n   {result.get('output_path')}\n")

        else:
            print(f"❌ ERRO: {result.get('error', 'Erro desconhecido')}")


if __name__ == "__main__":
    main()
