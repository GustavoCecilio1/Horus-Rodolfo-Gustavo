"""
Módulo de Formatação DOCX para Sistema Hórus V3.4

Converte laudos TXT em documentos DOCX profissionais com:
- Design moderno e limpo
- Formatação consistente
- Tabelas cronológicas
- Layout pronto para uso
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pathlib import Path
import re
from datetime import datetime

from utils.docx import (
    add_cover_page,
    add_footer_all_pages,
    add_header_for_remaining_pages,
    format_quesitos_section as render_questoes_pertinentes,
)


class LaudoDocxFormatter:
    """Formata laudos periciais em DOCX profissional."""

    def __init__(self):
        self.doc = Document()
        self._setup_styles()
        self._ensure_custom_styles()

    def _setup_styles(self):
        """
        Configura estilos globais do documento.

        FASE 0: Preparação e Estrutura Base
        - Fonte: Times New Roman 12pt (padrão jurídico)
        - Espaçamento: 1.5 entrelinhas (legibilidade)
        - Margens: 1.0" (topo/laterais) + 1.2" (fundo para assinatura)

        Pensamento Pericial:
        - Times New Roman: padrão jurídico-médico internacional
        - 1.5 entrelinhas: facilita leitura de documentos longos
        - 1.2" fundo: espaço para assinatura do perito

        Pensamento Dev Sênior:
        - Usar _apply_font_globally() ao final do documento
        - Setup aqui define estilos base (fallback)
        """
        # ========== MARGENS ==========
        sections = self.doc.sections
        for section in sections:
            section.top_margin = Inches(1.0)
            section.bottom_margin = Inches(1.2)  # Aumentado para espaço de assinatura
            section.left_margin = Inches(1.0)
            section.right_margin = Inches(1.0)

    def _ensure_custom_styles(self) -> None:
        styles = self.doc.styles

        # Estilo base
        normal_style = styles['Normal']
        normal_style.font.name = 'Times New Roman'
        normal_style.font.size = Pt(12)
        normal_style.paragraph_format.space_before = Pt(0)
        normal_style.paragraph_format.space_after = Pt(6)
        normal_style.paragraph_format.line_spacing = 1.5

        # Heading 1 padronizado para seções numeradas
        heading1 = styles['Heading 1']
        heading1.font.name = 'Times New Roman'
        heading1.font.size = Pt(14)
        heading1.font.bold = True
        heading1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading1.paragraph_format.space_before = Pt(18)
        heading1.paragraph_format.space_after = Pt(6)

        # Estilo para primeiro bloco da página 2 (identificação)
        if 'BodyFirstPage' not in styles:
            body_first_page = styles.add_style('BodyFirstPage', WD_STYLE_TYPE.PARAGRAPH)
            body_first_page.base_style = normal_style
        else:
            body_first_page = styles['BodyFirstPage']

        body_first_page.font.name = 'Times New Roman'
        body_first_page.font.size = Pt(12)
        body_first_page.paragraph_format.space_before = Pt(0)
        body_first_page.paragraph_format.space_after = Pt(3)
        body_first_page.paragraph_format.line_spacing = 1.5

        # Estilo para itens de referência
        if 'ReferenceItem' not in styles:
            reference_item = styles.add_style('ReferenceItem', WD_STYLE_TYPE.PARAGRAPH)
            reference_item.base_style = normal_style
        else:
            reference_item = styles['ReferenceItem']

        reference_item.font.name = 'Times New Roman'
        reference_item.font.size = Pt(12)
        reference_item.paragraph_format.left_indent = Inches(0.5)
        reference_item.paragraph_format.first_line_indent = Inches(-0.5)
        reference_item.paragraph_format.space_before = Pt(3)
        reference_item.paragraph_format.space_after = Pt(3)
        reference_item.paragraph_format.line_spacing = 1.5
        reference_item.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # ==================== FASE 1: IDENTIFICAÇÃO DO PERICIANDO ====================

    def _normalize_cpf(self, cpf: str) -> str:
        """
        Normaliza CPF para formato XXX.XXX.XXX-XX.

        Pensamento Dev Sênior:
        - CPF pode vir como "03804881165" ou "038.048.811-65"
        - Sempre retornar formatado
        - Validar que tem 11 dígitos
        """
        # Remover tudo que não é dígito
        cpf_clean = re.sub(r'\D', '', cpf)

        # Validar
        if len(cpf_clean) != 11:
            return cpf  # Retornar original se inválido

        # Aplicar máscara: XXX.XXX.XXX-XX
        return f"{cpf_clean[:3]}.{cpf_clean[3:6]}.{cpf_clean[6:9]}-{cpf_clean[9:]}"

    def _is_valid_cpf_format(self, cpf: str) -> bool:
        """
        Valida se CPF tem formato correto (11 dígitos).

        Pensamento Pericial:
        - Validação básica de integridade
        """
        cpf_clean = re.sub(r'\D', '', cpf)
        return len(cpf_clean) == 11

    def _extract_patient_info(self, laudo_text: str) -> dict:
        """
        Extrai informações do paciente do texto do laudo.

        FASE 1: Identificação do Periciando

        Pensamento Dev Sênior:
        - Parse robusto de diferentes formatos
        - Retornar dict com keys padrão
        """
        info = {
            'nome': None,
            'cpf': None,
            'data_nascimento': None
        }

        lines = laudo_text.split('\n')

        for line in lines:
            # Buscar INTERESSADO
            if 'INTERESSADO:' in line:
                info['nome'] = line.split('INTERESSADO:')[-1].strip()

            # Buscar CPF
            elif 'CPF:' in line:
                cpf_raw = line.split('CPF:')[-1].strip()
                info['cpf'] = self._normalize_cpf(cpf_raw)

            # Buscar Data de Nascimento (futuro)
            elif 'Data de Nascimento:' in line or 'Data de nascimento:' in line:
                info['data_nascimento'] = line.split(':')[-1].strip()

        return info

    def _format_patient_identification(self, patient_info: dict, *, include_heading: bool = True):
        """
        Formata seção de identificação do periciando em DOCX.

        FASE 1: Identificação do Periciando

        Estrutura:
        - Cabeçalho: "LAUDO MÉDICO PERICIAL" (14pt negrito centralizado)
        - Dados: Bullets com "● INTERESSADO:" / "● CPF:"

        Pensamento Pericial:
        - Primeira seção após cabeçalho principal
        - Estabelece quem está sendo avaliado
        - CPF = identificação legal única
        """
        # ========== CABEÇALHO: LAUDO MÉDICO PERICIAL ==========
        if include_heading:
            heading = self.doc.add_paragraph('LAUDO MÉDICO PERICIAL', style='Heading 1')
            heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # ========== DADOS COM BULLETS ==========
        # INTERESSADO
        if patient_info.get('nome'):
            p_nome = self.doc.add_paragraph(style='BodyFirstPage')

            # Bullet + INTERESSADO em negrito
            run_bullet = p_nome.add_run('● ')
            run_label = p_nome.add_run('INTERESSADO: ')
            run_label.font.bold = True

            # Nome em normal
            run_nome = p_nome.add_run(patient_info['nome'])

        # CPF
        if patient_info.get('cpf'):
            p_cpf = self.doc.add_paragraph(style='BodyFirstPage')
            p_cpf.paragraph_format.space_after = Pt(12)

            # Bullet + CPF em negrito
            run_bullet = p_cpf.add_run('● ')
            run_label = p_cpf.add_run('CPF: ')
            run_label.font.bold = True

            # CPF em normal
            run_cpf = p_cpf.add_run(patient_info['cpf'])

    # ==================== FASE 2: INTRODUÇÃO ====================

    def _detect_sections(self, laudo_text: str) -> dict:
        """
        Detecta todas as seções numeradas do laudo.

        FASE 2: Introdução

        Pensamento Dev Sênior:
        - Regex: r'^d+\\. ([A-Z][A-Z\\s]+)' para capturar seções
        - Retorna dict com title → posição no texto
        - Case-insensitive em busca, mas preserva original
        - Suporta acentos (como INTRODUÇÃO)
        - Flexível com indentação (espaços iniciais)
        """
        sections = {}

        # Padrão: linha que pode ter indentação, depois número seguido de ponto
        # Permitir acentos: [\\w\\s\\–\\-\\u00C0-\\u00FF]+ captura letras acentuadas
        pattern = r'^\s*(\d+)\.\s*([\w\s\–\-\u00C0-\u00FF]+?)(?:\n|$)'

        matches = re.finditer(pattern, laudo_text, re.MULTILINE)

        for match in matches:
            section_num = match.group(1)
            section_title = match.group(2).strip()
            sections[section_title] = {
                'número': section_num,
                'posição': match.start()
            }

        return sections

    def _extract_section_introducao(self, laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção INTRODUÇÃO.

        FASE 2: Introdução

        Pensamento Pericial:
        - Tudo entre "1. INTRODUÇÃO" e "2. METODOLOGIA" é conteúdo
        - Remove linhas vazias no início/fim
        - Introdução = parágrafo único (não tem subitens)

        Pensamento Dev Sênior:
        - Buscar padrão: /^1\\.\\s*INTRODUÇÃO/m até /^2\\./m
        - Retornar texto limpo
        - Permitir indentação no início da seção (espaços iniciais)
        """
        # Padrão: captura da seção 1 até seção 2 (com flexibilidade de espaçamento)
        # \\s* permite indentação inicial
        pattern = r'\s*1\.\s*INTRODUÇÃO\s*\n(.*?)(?=\n\s*2\.|$)'

        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Se não encontrar padrão exato, tentar variante sem número
        pattern_alt = r'\s*INTRODUÇÃO\s*\n(.*?)(?=\n\s*2\.|$)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    def _format_section_introducao(self, intro_text: str):
        """
        Formata a seção de INTRODUÇÃO no DOCX.

        FASE 2: Introdução

        Estrutura:
        - Título: "1. INTRODUÇÃO" (14pt negrito centralizado)
        - Espaço de 12pt antes
        - Conteúdo: parágrafo justificado, 1.5 espaçamento
        - Espaço de 6pt após título

        Pensamento Pericial:
        - Estabelece competência técnica do perito
        - Define base legal (Lei 8.213/91)
        - Diferencia perícia de parecer simples
        - Tom: Formal, impessoal, referenciador

        Pensamento Dev Sênior:
        - Título em Heading (nível 1)
        - Conteúdo em parágrafo normal
        - Alinhamento justificado
        """
        # ========== ESPAÇO ANTES DA SEÇÃO ==========
        spacing_para = self.doc.add_paragraph()
        spacing_para.paragraph_format.space_after = Pt(12)

        # ========== TÍTULO: 1. INTRODUÇÃO ==========
        heading = self.doc.add_heading('1. INTRODUÇÃO', level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(6)

        # Formatar fonte do título
        if heading.runs:
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.bold = True
            heading.runs[0].font.name = 'Times New Roman'

        # ========== CONTEÚDO: PARÁGRAFO JUSTIFICADO ==========
        if intro_text:
            # Dividir em parágrafos se houver múltiplas quebras
            paragrafos = [p.strip() for p in intro_text.split('\n\n') if p.strip()]

            for paragrafo in paragrafos:
                p = self.doc.add_paragraph(paragrafo)

                # Alinhamento justificado
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

                # Espaçamento
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(8)
                p.paragraph_format.space_before = Pt(0)

                # Aplicar fonte Times New Roman
                for run in p.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)

    # ==================== FASE 4: HISTÓRICO (NARRATIVO - SEM TABELA) ====================

    def _extract_section_historico(self, laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção HISTÓRICO.

        FASE 4: Histórico Narrativo (SEM TABELA)

        Pensamento Pericial:
        - Histórico estabelece NEXO CAUSAL
        - Deve contar cronologia em prosa fluida
        - Datas integradas naturalmente ao texto
        - Referências a documentos médicos preservadas

        Pensamento Dev Sênior:
        - Buscar padrão: /^3\\.\\s*HISTÓRICO/m até /^4\\./m
        - Retornar texto limpo preservando toda estrutura narrativa
        - Suportar subitens (3.1, 3.2, 3.3...)
        """
        # Padrão: captura da seção 3 até seção 4 (com flexibilidade de espaçamento)
        pattern = r'\s*3\.\s*HISTÓRICO\s*\n(.*?)(?=\n\s*4\.|$)'

        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Se não encontrar padrão exato, tentar variante sem número
        pattern_alt = r'\s*HISTÓRICO\s*\n(.*?)(?=\n\s*4\.|$)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    def _extract_section_exame_atual(self, laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção EXAME DO PERICIANDO ou EXAME ATUAL.

        FASE 5: Exame Atual com Hierarquia

        Pensamento Pericial:
        - Exame físico = ACHADOS OBJETIVOS
        - Estrutura hierárquica (Títulos → Subtítulos → Achados)
        - Cada achado deve ser específico e documentado

        Pensamento Dev Sênior:
        - Buscar padrão: /^4\\.\\s*EXAME (DO PERICIANDO|ATUAL)/m até /^5\\./m
        - Preservar todas linhas (bullets, subitens, valores numéricos)
        - Aceita ambas as variações conforme modelo Ártemis
        """
        # Padrão: captura da seção 4 (aceita "EXAME DO PERICIANDO" ou "EXAME ATUAL")
        pattern = r'\s*4\.\s*EXAME\s+(?:DO\s+PERICIANDO|ATUAL)\s*\n(.*?)(?=\n\s*5\.|$)'

        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número (aceita ambas variações)
        pattern_alt = r'\s*EXAME\s+(?:DO\s+PERICIANDO|ATUAL)\s*\n(.*?)(?=\n\s*5\.|$)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    def _detect_exam_subtitles(self, exame_text: str) -> list:
        """
        Detecta subtítulos de exame físico (linhas terminadas com ':').

        FASE 5.2: Detecção de Subtítulos

        Padrão: "Estado Geral:", "Membro Inferior:", "Marcha:", etc.
        """
        subtitulos = []

        # Padrão: linha que começa sem bullet e termina com dois-pontos
        pattern = r'^([A-Z][A-Za-z\s]+):$'

        for line in exame_text.split('\n'):
            line = line.strip()
            if re.match(pattern, line) and not line.startswith('●'):
                subtitulos.append(line)

        return subtitulos

    def _detect_exam_sub_bullets(self, exame_text: str) -> list:
        """
        Detecta sub-bullets do exame (linhas com ● no início).

        FASE 5.4: Detecção de Sub-bullets

        Padrão: "● Inspeção: ...", "● Palpação: ...", etc.
        """
        sub_bullets = []

        for line in exame_text.split('\n'):
            line = line.strip()
            if line.startswith('●'):
                # Extrair texto após o bullet
                texto = line[1:].strip()
                sub_bullets.append(texto)

        return sub_bullets

    def _format_narrative_section(self, section_title: str, content_text: str):
        """
        Formata uma seção narrativa (histórico, discussão, etc).

        FASE 4.2 & 4.3: Formatação Narrativa

        Estrutura:
        - Título: "3. HISTÓRICO" (14pt negrito centralizado)
        - Espaço de 12pt antes
        - Conteúdo: parágrafos justificados, 1.5 espaçamento
        - Espaço de 8pt após título
        - Espaço de 8pt entre parágrafos

        Pensamento Pericial:
        - Narrativa fluida > estrutura tabulada
        - Parágrafos longos facilitam leitura jurídica
        - Preserva datas e referências integradas no texto

        Pensamento Dev Sênior:
        - Dividir em parágrafos por \n\n (quebras duplas)
        - Cada parágrafo justificado
        - Linha spacing 1.5
        """
        # ========== ESPAÇO ANTES DA SEÇÃO ==========
        spacing_para = self.doc.add_paragraph()
        spacing_para.paragraph_format.space_after = Pt(12)

        # ========== TÍTULO DA SEÇÃO ==========
        heading = self.doc.add_heading(section_title, level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(6)

        # Formatar fonte do título
        if heading.runs:
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.bold = True
            heading.runs[0].font.name = 'Times New Roman'

        # ========== CONTEÚDO: PARÁGRAFOS JUSTIFICADOS ==========
        if content_text:
            # Dividir em parágrafos por quebras duplas (\n\n)
            paragrafos = [p.strip() for p in content_text.split('\n\n') if p.strip()]

            for paragrafo in paragrafos:
                p = self.doc.add_paragraph(paragrafo)

                # Alinhamento justificado
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

                # Espaçamento
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(8)
                p.paragraph_format.space_before = Pt(0)

                # Aplicar fonte Times New Roman
                for run in p.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)

    def _format_physical_exam_section(self, exame_text: str):
        """
        Formata seção de EXAME FÍSICO com hierarquia visual.

        FASE 5.3: Formatação Completa do Exame Físico

        Estrutura Hierárquica:
        - Título: "4. EXAME FÍSICO" (Heading, 14pt, negrito, centralizado)
        - Subtítulos: "Estado Geral:" (Parágrafo, negrito, sem indent)
        - Sub-bullets: "● Inspeção:" (Parágrafo, bold rótulo, indent 0.5")
        - Conteúdo: texto após sub-bullet (parágrafo, indent 0.5", justify)

        Pensamento Pericial:
        - Hierarquia visual facilita compreensão jurídica
        - Estrutura: Região → Teste → Achado
        - Valores numéricos preservados (amplitude, força)

        Pensamento Dev Sênior:
        - Detectar subtítulos com regex
        - Criar paragrafos com indentação
        - Preservar bold em rótulos de achados
        """
        # ========== ESPAÇO ANTES DA SEÇÃO ==========
        spacing_para = self.doc.add_paragraph()
        spacing_para.paragraph_format.space_after = Pt(12)

        # ========== TÍTULO: 4. EXAME DO PERICIANDO ==========
        heading = self.doc.add_heading('4. EXAME DO PERICIANDO', level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(6)

        # Formatar fonte do título
        if heading.runs:
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.bold = True
            heading.runs[0].font.name = 'Times New Roman'

        # ========== DETECTAR SUBTÍTULOS E ESTRUTURA ==========
        subtitulos = self._detect_exam_subtitles(exame_text)

        if subtitulos:
            # Exame ESTRUTURADO com hierarquia
            linhas = exame_text.split('\n')

            current_subtitulo = None
            current_subbullets = []

            for linha in linhas:
                linha_strip = linha.strip()

                # É um subtítulo?
                if linha_strip in subtitulos:
                    # Processar subtítulo anterior (se houver)
                    if current_subtitulo:
                        self._add_exam_subtitulo(current_subtitulo, current_subbullets)
                    # Iniciar novo subtítulo
                    current_subtitulo = linha_strip
                    current_subbullets = []

                # É um sub-bullet?
                elif linha_strip.startswith('●') and current_subtitulo:
                    current_subbullets.append(linha_strip)

            # Processar último subtítulo
            if current_subtitulo:
                self._add_exam_subtitulo(current_subtitulo, current_subbullets)

        else:
            # Exame SIMPLES (sem subtítulos) - tratar como parágrafo único
            p = self.doc.add_paragraph(exame_text)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_after = Pt(8)

            for run in p.runs:
                run.font.name = 'Times New Roman'
                run.font.size = Pt(12)

    def _add_exam_subtitulo(self, subtitulo: str, subbullets: list):
        """
        Adiciona subtítulo e seus sub-bullets ao documento.

        FASE 5.2 & 5.3: Formatação Hierárquica

        Estrutura:
        - Subtítulo: "Estado Geral:" (negrito, left_indent=0)
        - Sub-bullet: "● Inspeção: texto..." (bold no rótulo, left_indent=0.5")
        """
        # ========== ADICIONAR SUBTÍTULO (negrito, sem indent) ==========
        p_subtitulo = self.doc.add_paragraph()
        p_subtitulo.paragraph_format.space_after = Pt(6)
        p_subtitulo.paragraph_format.left_indent = Inches(0)

        run_subtitulo = p_subtitulo.add_run(subtitulo)
        run_subtitulo.font.bold = True
        run_subtitulo.font.name = 'Times New Roman'
        run_subtitulo.font.size = Pt(12)

        # ========== ADICIONAR SUB-BULLETS ==========
        for subbullet_raw in subbullets:
            # Remover bullet inicial
            subbullet = subbullet_raw[1:].strip()  # Remove o ●

            # Separar rótulo (antes do ':') do texto (depois)
            if ':' in subbullet:
                rotulo, texto = subbullet.split(':', 1)
                rotulo = rotulo.strip() + ':'
                texto = texto.strip()
            else:
                rotulo = subbullet
                texto = ""

            # ===== PARÁGRAFO DO SUB-BULLET (com indent) =====
            p_subbullet = self.doc.add_paragraph()
            p_subbullet.paragraph_format.space_after = Pt(6)
            p_subbullet.paragraph_format.left_indent = Inches(0.5)

            # Bullet
            run_bullet = p_subbullet.add_run('● ')
            run_bullet.font.name = 'Times New Roman'
            run_bullet.font.size = Pt(12)

            # Rótulo em negrito
            run_rotulo = p_subbullet.add_run(rotulo)
            run_rotulo.font.bold = True
            run_rotulo.font.name = 'Times New Roman'
            run_rotulo.font.size = Pt(12)

            # Texto normal (se houver)
            if texto:
                run_texto = p_subbullet.add_run(' ' + texto)
                run_texto.font.name = 'Times New Roman'
                run_texto.font.size = Pt(12)

                # Justificar parágrafo
                p_subbullet.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # ==================== FASE 6: DISCUSSÃO TÉCNICA (ARGUMENTAÇÃO LEGAL) ====================

    def _extract_section_discussao(self, laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção DISCUSSÃO TÉCNICA.

        FASE 6: Discussão Técnica (Argumentação Legal)

        Pensamento Pericial:
        - MAIS IMPORTANTE: Fundamentação técnico-científica
        - SEM subtítulos internos ("Análise:", "Conclusão:")
        - Parágrafos longos (3-4), contínuos e argumentativos
        - Tom: Pró-periciando, técnico, assertivo
        - Correlação: Profissão → Sequelas → Incapacidade

        Pensamento Dev Sênior:
        - Buscar padrão: /^5\\.\\s*DISCUSSÃO/m até /^6\\./m
        - Retornar texto limpo preservando toda estrutura narrativa
        - Validar ausência de subtítulos internos
        """
        # Padrão: captura da seção 5 até seção 6
        pattern = r'\s*5\.\s*DISCUSSÃO\s+TÉCNICA\s*\n(.*?)(?=\n\s*6\.|$)'

        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'\s*DISCUSSÃO\s+TÉCNICA\s*\n(.*?)(?=\n\s*6\.|$)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    def _format_technical_discussion_section(self, discussion_text: str):
        """
        Formata seção de DISCUSSÃO TÉCNICA no DOCX.

        FASE 6: Discussão Técnica (Argumentação Legal)

        Estrutura:
        - Título: "5. DISCUSSÃO TÉCNICA" (14pt negrito centralizado)
        - Espaço de 12pt antes
        - Conteúdo: parágrafos justificados, 1.5 espaçamento
        - Espaço de 10pt após título (maior que histórico)
        - Espaço de 10pt entre parágrafos (maior - seção importante)

        Pensamento Pericial:
        - DISCUSSÃO é o "coração" do laudo
        - Argumentação fluida > subdivisões
        - Texto corrido facilita leitura por magistrados
        - SEM subtítulos internos

        Pensamento Dev Sênior:
        - Dividir em parágrafos por \n\n
        - Cada parágrafo justificado (argumentação formal)
        - Linha spacing 1.5
        - Espaçamento generoso (10pt) para seção crítica
        """
        # ========== ESPAÇO ANTES DA SEÇÃO ==========
        spacing_para = self.doc.add_paragraph()
        spacing_para.paragraph_format.space_after = Pt(12)

        # ========== TÍTULO: 5. DISCUSSÃO TÉCNICA ==========
        heading = self.doc.add_heading('5. DISCUSSÃO TÉCNICA', level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(10)  # Maior que histórico

        # Formatar fonte do título
        if heading.runs:
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.bold = True
            heading.runs[0].font.name = 'Times New Roman'

        # ========== CONTEÚDO: PARÁGRAFOS ARGUMENTATIVOS ==========
        if discussion_text:
            # Dividir em parágrafos por quebras duplas (\n\n)
            paragrafos = [p.strip() for p in discussion_text.split('\n\n') if p.strip()]

            for paragrafo in paragrafos:
                p = self.doc.add_paragraph(paragrafo)

                # Alinhamento justificado (formato formal/jurídico)
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

                # Espaçamento generoso (seção crítica)
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(10)  # Maior que histórico
                p.paragraph_format.space_before = Pt(0)

                # Aplicar fonte Times New Roman
                for run in p.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)

    # ==================== FASE 7: QUESITOS JUDICIAIS ====================

    def _extract_section_quesitos(self, laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção QUESITOS do laudo.

        FASE 7: Quesitos Judiciais (Argumentação Estratégica)

        Contexto Pericial:
        - Seção 6: QUESITOS JUDICIAIS (ou "QUESTÕES")
        - Formato: Questionários judiciais respondidos estrategicamente
        - Estrutura: QUESITO N: [Pergunta] Resposta argumentada
        - Padrão: Modelo Antonio Lima (Quesitos Estratégicos Suplementares)

        Pensamento Dev Sênior:
        - Regex dupla: com/sem numeração
        - Captura até próxima seção ou EOF
        - usa DOTALL para capturar múltiplas linhas corretamente
        - Linhas: 40
        """
        # Padrão: captura da seção 6 QUESITOS até próxima seção ou EOF (com DOTALL)
        # Busca "6. RESPOSTAS" e suas variações, depois captura tudo até "7." ou EOF
        pattern = r'6\.\s*(?:RESPOSTAS\s+(?:DE\s+)?(?:QUESTÕES\s+PERTINENTES|AOS?\s+QUESITOS(?:\s+MÉDICO-PERICIAIS)?)|QUESITOS?|QUESTÕES\s+PERTINENTES)\s*\n(.*?)(?=\n\s*7\.|$)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Variante sem número
        pattern_alt = r'(?:RESPOSTAS\s+(?:DE\s+)?(?:QUESTÕES\s+PERTINENTES|AOS?\s+QUESITOS(?:\s+MÉDICO-PERICIAIS)?)|QUESITOS?|QUESTÕES\s+PERTINENTES)\s*\n(.*?)(?=\n\s*(?:7\.|CONCLUS|REFER)|\Z)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    def _extract_quesitos_numerados(self, quesitos_text: str) -> list:
        """
        Extrai quesitos numerados (QUESITO 1, 2, 3, etc) do texto.

        FASE 7: Quesitos Judiciais

        Padrão: QUESITO N: [conteúdo até próximo QUESITO]

        Pensamento Dev Sênior:
        - Regex: r'QUESITO\s+(\d+):\s*([\s\S]+?)(?=QUESITO\s+\d+:|$)'
        - [\s\S] captura qualquer caractere incluindo newlines (melhor que .+ com DOTALL)
        - Multiline e DOTALL para capturar conteúdo completo
        - Retorna lista de strings (cada quesito completo)
        - Linhas: 25
        """
        # Usa [\s\S] para capturar TODO caractere incluindo newlines
        pattern = r'QUESITO\s+(\d+):\s*([\s\S]+?)(?=QUESITO\s+\d+:|$)'
        matches = re.finditer(pattern, quesitos_text, re.MULTILINE)

        quesitos = []
        for match in matches:
            numero = match.group(1)
            conteudo = match.group(2).strip()
            quesitos.append(f"QUESITO {numero}: {conteudo}")

        return quesitos

    def _parse_quesitos(self, quesitos_text: str) -> list:
        """Retorna quesitos como lista de dicts com número, pergunta e resposta."""

        parsed = []

        text = quesitos_text.strip()
        if text.lower().startswith('6.'):
            text = '\n'.join(text.splitlines()[1:])

        pattern = re.compile(
            r"QUESITO\s+(\d+)[:\-]?\s*(.+?)\?\s*R[:\-]?\s*(.+?)(?=\n\s*QUESITO\s+\d+[:\-]?|\Z)",
            re.DOTALL | re.IGNORECASE,
        )

        for numero, pergunta, resposta in pattern.findall(text):
            parsed.append(
                {
                    'numero': numero.strip(),
                    'pergunta': ' '.join(pergunta.split()).strip(),
                    'resposta': ' '.join(resposta.split()).strip(),
                }
            )

        if parsed:
            return parsed

        pattern_fallback = re.compile(
            r"(\d+)\.\s*(.+?)\?\s*(.+?)(?=\n\s*\d+\.\s|\Z)",
            re.DOTALL,
        )

        for numero, pergunta, resposta in pattern_fallback.findall(text):
            parsed.append(
                {
                    'numero': numero.strip(),
                    'pergunta': ' '.join(pergunta.split()).strip(),
                    'resposta': ' '.join(resposta.split()).strip(),
                }
            )

        return parsed


    def _format_quesitos_section(self, quesitos_text: str):
        """Wrapper para compatibilidade: usa novo formato de Questões Pertinentes."""

        render_questoes_pertinentes(self.doc, quesitos_text)

    # ==================== FASE 8: CONCLUSÃO ====================

    def _extract_section_conclusao(self, laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção CONCLUSÃO do laudo.

        FASE 8: Conclusão (3 parágrafos estruturados)

        Contexto Pericial:
        - Seção 7: CONCLUSÃO
        - Formato: 3 parágrafos obrigatórios
          * P1 (25-45 palavras): "Após análise detalhada..." + apresentação de sequelas
          * P2 (35-55 palavras): "Estas sequelas caracterizam-se..." + redução capacidade
          * P3 (35-65 palavras): "O quadro clínico..." + Lei 8.213/91 art. 86 + Decreto 3.048/99
        - Requisito legal: Lei 8.213/91 art. 86 + Decreto 3.048/99 Anexo III

        Pensamento Dev Sênior:
        - Regex dupla: com/sem numeração
        - Captura até próxima seção ou EOF
        - DOTALL para capturar múltiplas linhas
        - Retorna string com todo conteúdo da conclusão
        """
        # Padrão 1: captura da seção "7. CONCLUSÃO" até próxima seção ou EOF
        pattern = r'7\.\s*CONCLUS[ÃA]O\s*\n(.*?)(?=\n\s*(?:8\.|REFER|ASSIN)|\Z)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Padrão 2: variante sem número (CONCLUSÃO diretamente)
        pattern_alt = r'CONCLUS[ÃA]O\s*\n(.*?)(?=\n\s*(?:REFER|ASSIN|CONCLUS)|\Z)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    def _extract_paragrafos_conclusao(self, conclusao_text: str) -> list:
        """
        Extrai os 3 parágrafos da seção CONCLUSÃO.

        FASE 8: Conclusão

        Padrão: A conclusão SEMPRE contém 3 parágrafos separados por 2+ saltos de linha.
        - Parágrafo 1: "Após análise detalhada..." (25-45 palavras)
        - Parágrafo 2: "Estas sequelas caracterizam-se..." (35-55 palavras)
        - Parágrafo 3: "O quadro clínico..." (35-65 palavras)

        Retorna: Lista de dicts com {"texto": str, "word_count": int}

        Pensamento Dev Sênior:
        - Split por múltiplos saltos de linha (\n\n+)
        - Valida exatamente 3 parágrafos
        - Calcula word count para cada parágrafo
        """
        # Split por múltiplos saltos de linha
        paragrafos_raw = [p.strip() for p in re.split(r'\n\n+', conclusao_text) if p.strip()]

        # Validar exatamente 3 parágrafos
        if len(paragrafos_raw) != 3:
            # Se não tiver exatamente 3, tenta dividir por heurística (linhas vazias)
            # Fallback: assumir que os primeiros 3 blocos maiores são os parágrafos
            paragrafos_raw = [p.strip() for p in conclusao_text.split('\n\n') if p.strip()]

        # Pegar apenas os primeiros 3
        paragrafos_raw = paragrafos_raw[:3]

        # Completar com parágrafos vazios se necessário
        while len(paragrafos_raw) < 3:
            paragrafos_raw.append("")

        # Converter para dicts com word count
        paragrafos = []
        for texto in paragrafos_raw:
            word_count = len(texto.split()) if texto else 0
            paragrafos.append({
                "texto": texto,
                "word_count": word_count
            })

        return paragrafos

    def _format_conclusao_section(self, conclusao_text: str):
        """
        Formata seção de CONCLUSÃO no DOCX.

        FASE 8: Conclusão (3 parágrafos estruturados)

        Formato:
        - Título: "6. CONCLUSÃO" (14pt, negrito, centralizado)
        - 3 parágrafos: justificados, 1.5 entrelinhas
        - Espaçamento: 12pt antes/depois de cada parágrafo
        - Fonte: Times New Roman 12pt

        Pensamento Pericial:
        - Conclusão é a síntese jurídico-médica do laudo
        - Deve ser BREVE (3 parágrafos apenas)
        - Requisito legal obrigatório: Lei 8.213/91 art. 86 + Decreto 3.048/99
        - Tom: Assertivo, técnico-legal, conclusivo

        Pensamento Dev Sênior:
        - Extrai 3 parágrafos estruturados
        - Formata cada um justificado
        - Preserva estrutura original
        """
        # ========== ESPAÇO ANTES DA SEÇÃO ==========
        spacing_para = self.doc.add_paragraph()
        spacing_para.paragraph_format.space_after = Pt(12)

        # ========== TÍTULO: 7. CONCLUSÃO ==========
        heading = self.doc.add_heading('7. CONCLUSÃO', level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(12)

        if heading.runs:
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.bold = True
            heading.runs[0].font.name = 'Times New Roman'

        # ========== EXTRAIR 3 PARÁGRAFOS ==========
        paragrafos = self._extract_paragrafos_conclusao(conclusao_text)

        for i, para_dict in enumerate(paragrafos):
            texto = para_dict.get("texto", "")

            if texto:
                # ========== PARÁGRAFO JUSTIFICADO ==========
                p = self.doc.add_paragraph(texto)
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(12)

                for run in p.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)

    # ==================== FASE 9: REFERÊNCIAS BIBLIOGRÁFICAS ====================

    def _extract_section_referencias(self, laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção REFERÊNCIAS BIBLIOGRÁFICAS.

        FASE 9: Referências Bibliográficas (ABNT/Vancouver)

        Contexto Pericial:
        - Última seção do laudo (após Conclusão)
        - Formato: Lista numerada de referências (1-N)
        - Padrão ABNT: Legislação + Literatura científica
        - Obrigatórias: Lei 8.213/91 + Decreto 3.048/99

        Pensamento Dev Sênior:
        - Regex: captura da seção "8. REFERÊNCIAS" até EOF
        - Suporta variações: "REFERÊNCIAS" / "REFERENCIAS"
        - Última seção do documento (sem próxima seção)
        - Retorna string com todas as referências
        """
        # Padrão 1: captura da seção "8. REFERÊNCIAS BIBLIOGRÁFICAS" até EOF
        pattern = r'8\.\s*REFER[EÊ]NCIAS\s+BIBLIOGR[ÁA]FICAS\s*\n(.*?)(?=\Z)'
        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Padrão 2: variante sem número
        pattern_alt = r'REFER[EÊ]NCIAS\s+BIBLIOGR[ÁA]FICAS\s*\n(.*?)(?=\Z)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    def _extract_referencias_numeradas(self, refs_text: str) -> list:
        """
        Extrai referências numeradas (1, 2, 3, etc) do texto.

        FASE 9: Referências Bibliográficas

        Padrão: Cada referência começa com "N. " onde N é um número

        Pensamento Dev Sênior:
        - Regex: r'^\\s*(\\d+)\\.\\s+(.+?)(?=^\\s*\\d+\\.|$)'
        - MULTILINE + DOTALL para capturar referências completas
        - Retorna lista de strings (cada referência completa)
        """
        # Regex: captura número + conteúdo até próxima referência ou EOF
        pattern = r'^\s*(\d+)\.\s+(.+?)(?=^\s*\d+\.|$)'
        matches = re.finditer(pattern, refs_text, re.MULTILINE | re.DOTALL)

        referencias = []
        for match in matches:
            numero = match.group(1)
            conteudo = match.group(2).strip()
            # Retornar com número para manter formato original
            referencias.append(f"{numero}. {conteudo}")

        return referencias

    def _detect_titulos_italico(self, refs_text: str) -> list:
        """
        Detecta títulos de obras que devem ser formatados em itálico.

        FASE 9.3: Parsing Bibliográfico

        Padrão ABNT: Títulos de livros/obras em itálico
        - Após ano (YYYY) ou após ":"
        - Entre pontos ou até "Edition"
        - Capitalização: Title Case

        Pensamento Pericial:
        - Legislação: NÃO usa itálico (ex: "Decreto nº 3.048")
        - Livros científicos: itálico (ex: "Clinically Oriented Anatomy")
        - Documentos oficiais: itálico no título (ex: "CIF: Classificação...")

        Pensamento Dev Sênior:
        - Detectar padrão: após (YYYY). até ponto final
        - Excluir: "BRASIL", "Decreto", "Lei" (legislação)
        - Incluir: palavras capitalizadas após ano
        """
        titulos = []

        # Padrão 1: Título após ano (YYYY). até ponto ou Edition
        # Ex: "(2018). Clinically Oriented Anatomy. 8th Edition"
        pattern1 = r'\(\d{4}\)\.\s+([A-Z][^.]+?)(?:\.|$)'
        matches1 = re.finditer(pattern1, refs_text)

        for match in matches1:
            titulo = match.group(1).strip()
            # Excluir se contém palavras de legislação
            if not any(word in titulo for word in ['BRASIL', 'Decreto', 'Lei', 'Aprova', 'Regulamento']):
                # Pegar até "Edition" se houver
                if 'Edition' in titulo:
                    titulo = titulo.split('Edition')[0].strip()
                titulos.append(titulo)

        # Padrão 2: Título após ":" (documentos oficiais)
        # Ex: "CIF: Classificação Internacional de Funcionalidade"
        pattern2 = r':\s+([A-Z][^.]+?)(?:\.|$)'
        matches2 = re.finditer(pattern2, refs_text)

        for match in matches2:
            titulo = match.group(1).strip()
            # Excluir se contém palavras de legislação
            if not any(word in titulo for word in ['BRASIL', 'Decreto', 'Lei', 'Aprova']):
                titulos.append(titulo)

        return titulos

    def _format_referencias_section(self, refs_text: str):
        """
        Formata seção de REFERÊNCIAS BIBLIOGRÁFICAS no DOCX.

        FASE 9: Referências Bibliográficas (ABNT/Vancouver)

        Formato:
        - Título: "8. REFERÊNCIAS BIBLIOGRÁFICAS" (14pt, negrito, centralizado)
        - Lista numerada (1-N)
        - Hanging indent: 0.5" (primeira linha normal, resto indentado)
        - Títulos de obras em itálico
        - Espaçamento: 10pt entre referências
        - Alinhamento: Justificado

        Pensamento Pericial:
        - Referências validam tecnicamente as conclusões
        - Base legal obrigatória: Lei 8.213/91 + Decreto 3.048/99
        - Literatura científica demonstra rigor acadêmico
        - Padrão ABNT facilita auditoria jurídica

        Pensamento Dev Sênior:
        - Extrair referências numeradas
        - Detectar títulos para itálico
        - Aplicar hanging indent com left_indent
        - Preservar estrutura original das referências
        """
        if not refs_text:
            return

        # ========== ESPAÇO ANTES DA SEÇÃO ==========
        spacing_para = self.doc.add_paragraph()
        spacing_para.paragraph_format.space_after = Pt(12)

        # ========== TÍTULO: 8. REFERÊNCIAS BIBLIOGRÁFICAS ==========
        heading = self.doc.add_heading('8. REFERÊNCIAS BIBLIOGRÁFICAS', level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(12)

        if heading.runs:
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.bold = True
            heading.runs[0].font.name = 'Times New Roman'

        # ========== EXTRAIR REFERÊNCIAS NUMERADAS ==========
        referencias = self._extract_referencias_numeradas(refs_text)

        # Detectar títulos que devem ter itálico
        titulos_italico = self._detect_titulos_italico(refs_text)

        # ========== FORMATAR CADA REFERÊNCIA ==========
        for ref in referencias:
            p = self.doc.add_paragraph(style='ReferenceItem')

            # ===== APLICAR TEXTO COM ITÁLICO SELETIVO =====
            # Dividir a referência em partes e aplicar itálico onde necessário
            texto_restante = ref

            # Procurar cada título de obra na referência
            for titulo in titulos_italico:
                if titulo in texto_restante:
                    # Dividir em: antes do título, título, depois do título
                    partes = texto_restante.split(titulo, 1)

                    if len(partes) == 2:
                        # Adicionar parte antes (normal)
                        if partes[0]:
                            run_before = p.add_run(partes[0])
                            run_before.font.name = 'Times New Roman'
                            run_before.font.size = Pt(12)

                        # Adicionar título (itálico)
                        run_title = p.add_run(titulo)
                        run_title.font.name = 'Times New Roman'
                        run_title.font.size = Pt(12)
                        run_title.font.italic = True

                        # Atualizar texto restante
                        texto_restante = partes[1]

            # Adicionar texto restante (normal)
            if texto_restante:
                run_rest = p.add_run(texto_restante)
                run_rest.font.name = 'Times New Roman'
                run_rest.font.size = Pt(12)

            # Se nenhum título foi encontrado, adicionar referência completa
            if not p.runs:
                run_full = p.add_run(ref)
                run_full.font.name = 'Times New Roman'
                run_full.font.size = Pt(12)

    # ==================== FASE 3: METODOLOGIA ====================

    def _detect_subitens_section(self, section_text: str, section_num: str) -> list:
        """
        Detecta subitens numerados dentro de uma seção.

        FASE 3: Metodologia

        Pensamento Dev Sênior:
        - Subitens: r'^{section_num}\\.\\d+' (ex: 2.1, 2.2, 2.3)
        - Introdução = sem subitens
        - Metodologia = COM subitens
        - Retorna lista de (número, título)
        """
        subitens = []

        # Padrão: seção.subseção (ex: 2.1, 2.2)
        pattern = rf'^\s*{re.escape(section_num)}\.(\d+)\s+([\w\s\–\-\u00C0-\u00FF]+?)(?:\n|$)'

        matches = re.finditer(pattern, section_text, re.MULTILINE)

        for match in matches:
            subitem_num = match.group(1)
            subitem_title = match.group(2).strip()
            subitens.append({
                'número': f"{section_num}.{subitem_num}",
                'título': subitem_title,
                'posição': match.start()
            })

        return subitens

    def _extract_section_metodologia(self, laudo_text: str) -> str:
        """
        Extrai o conteúdo da seção METODOLOGIA (com subitens).

        FASE 3: Metodologia

        Pensamento Pericial:
        - Tudo entre "2. METODOLOGIA" e "3. HISTÓRICO" é conteúdo
        - Preserva estrutura de subitens (2.1, 2.2, 2.3...)
        - Diferente de Introdução: tem subitens

        Pensamento Dev Sênior:
        - Buscar padrão: /^2\\.\\s*METODOLOGIA/m até /^3\\./m
        - Retornar texto limpo preservando subitens
        """
        # Padrão: captura da seção 2 até seção 3 (aceita METODOLOGIA ou METODOLOGIA UTILIZADA)
        pattern = r'\s*2\.\s*METODOLOGIA(?:\s+UTILIZADA)?\s*\n(.*?)(?=\n\s*3\.|$)'

        match = re.search(pattern, laudo_text, re.IGNORECASE | re.DOTALL)

        if match:
            content = match.group(1).strip()
            if content:
                return content

        # Se não encontrar padrão exato, tentar variante sem número
        pattern_alt = r'\s*METODOLOGIA(?:\s+UTILIZADA)?\s*\n(.*?)(?=\n\s*3\.|\n\s*[A-Z]{2,}|\Z)'
        match_alt = re.search(pattern_alt, laudo_text, re.IGNORECASE | re.DOTALL)

        if match_alt:
            content_alt = match_alt.group(1).strip()
            if content_alt:
                return content_alt

        return ""

    def _format_section_metodologia(self, metodo_text: str):
        """
        Formata a seção de METODOLOGIA no DOCX (com subitens).

        FASE 3: Metodologia

        Estrutura:
        - Título: "2. METODOLOGIA" (14pt negrito centralizado)
        - Espaço de 12pt antes
        - Subitens: 2.1, 2.2, 2.3... (com títulos)
          - Formato: "● 2.1 Título" (bullet opcional)
          - Conteúdo: parágrafo justificado indentado
        - Espaço de 6pt entre subitens

        Pensamento Pericial:
        - COMO foi realizada a perícia
        - QUAIS técnicas foram usadas
        - ORDEM dos procedimentos
        - Prova de competência técnica

        Pensamento Dev Sênior:
        - Título em Heading (nível 1)
        - Subitens em paragraph com indentação
        - Detectar subitens automaticamente
        """
        # ========== ESPAÇO ANTES DA SEÇÃO ==========
        spacing_para = self.doc.add_paragraph()
        spacing_para.paragraph_format.space_after = Pt(12)

        # ========== TÍTULO: 2. METODOLOGIA ==========
        heading = self.doc.add_heading('2. METODOLOGIA UTILIZADA', level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.paragraph_format.space_before = Pt(12)
        heading.paragraph_format.space_after = Pt(6)

        # Formatar fonte do título
        if heading.runs:
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.bold = True
            heading.runs[0].font.name = 'Times New Roman'

        # ========== SUBITENS: DETECÇÃO E FORMATAÇÃO ==========
        if metodo_text:
            # Detectar subitens (2.1, 2.2, 2.3...)
            subitens = self._detect_subitens_section(metodo_text, section_num='2')

            if subitens:
                # Processar cada subitem
                for i, subitem in enumerate(subitens):
                    # Extrair conteúdo do subitem
                    subitem_num = subitem['número']
                    subitem_title = subitem['título']

                    # Encontrar conteúdo até próximo subitem
                    if i < len(subitens) - 1:
                        # Há próximo subitem: extrair até ele
                        pattern = rf'{re.escape(subitem_num)}\s+.*?(?=\n\s*{re.escape(subitens[i+1]["número"])}|$)'
                    else:
                        # Último subitem: extrair até fim
                        pattern = rf'{re.escape(subitem_num)}\s+.*?(?=$|\Z)'

                    subitem_match = re.search(pattern, metodo_text, re.DOTALL)

                    # ===== PARÁGRAFO DO SUBITEM =====
                    # Número + título (sem bullet conforme modelo Ártemis)
                    p_subitem = self.doc.add_paragraph()
                    p_subitem.paragraph_format.space_after = Pt(6)
                    p_subitem.paragraph_format.left_indent = Inches(0)

                    run_num_title = p_subitem.add_run(f"{subitem_num} {subitem_title}")
                    run_num_title.font.bold = True
                    run_num_title.font.name = 'Times New Roman'
                    run_num_title.font.size = Pt(12)

                    # ===== CONTEÚDO DO SUBITEM =====
                    if subitem_match:
                        # Extrair linhas após o título
                        content_raw = subitem_match.group(0)
                        # Remover título (primeira linha)
                        lines = content_raw.split('\n')
                        content = '\n'.join(lines[1:]).strip()

                        if content:
                            p_content = self.doc.add_paragraph(content)
                            p_content.paragraph_format.left_indent = Inches(0.5)
                            p_content.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                            p_content.paragraph_format.line_spacing = 1.5
                            p_content.paragraph_format.space_after = Pt(8)

                            for run in p_content.runs:
                                run.font.name = 'Times New Roman'
                                run.font.size = Pt(12)
            else:
                # Sem subitens detectados: tratar como parágrafo único
                p = self.doc.add_paragraph(metodo_text)
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(8)

                for run in p.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)

    def _add_horizontal_line(self):
        """Adiciona linha horizontal decorativa."""
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)

        # Criar borda inferior
        pPr = p._element.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '12')  # Espessura
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), '4472C4')  # Azul profissional
        pBdr.append(bottom)
        pPr.append(pBdr)

    def _parse_laudo_sections(self, laudo_text: str) -> dict:
        """Extrai seções do laudo TXT."""
        sections = {}
        current_section = "header"
        current_content = []

        lines = laudo_text.split('\n')

        skip_until_sumario = True  # Pular cabeçalho inicial

        for line in lines:
            # Quando encontrar SUMÁRIO, começar a processar
            if 'SUMÁRIO EXECUTIVO' in line or 'SUMÁRIO' in line:
                skip_until_sumario = False
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                current_section = "SUMÁRIO EXECUTIVO"
                current_content = []
                continue

            # Pular linhas do cabeçalho inicial (antes do sumário)
            if skip_until_sumario:
                continue

            # Detectar início de seção numerada
            if line.strip().startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.')):
                # Salvar seção anterior
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                current_section = line.strip()
                current_content = []
            else:
                current_content.append(line)

        # Salvar última seção
        if current_content:
            sections[current_section] = '\n'.join(current_content)

        return sections

    def _extract_patient_info(self, laudo_text: str) -> dict:
        """Extrai informações do paciente do cabeçalho."""
        info = {
            'nome': None,
            'cpf': None,
            'data_avaliacao': None
        }

        # Buscar nas primeiras linhas antes do SUMÁRIO
        lines = laudo_text.split('\n')

        # Parar de buscar quando encontrar SUMÁRIO para não pegar info duplicada
        for i, line in enumerate(lines[:30]):
            if 'SUMÁRIO EXECUTIVO' in line or 'SUMÁRIO' in line:
                break

            if 'INTERESSADO:' in line:
                info['nome'] = line.split('INTERESSADO:')[-1].strip()
            elif 'CPF:' in line:
                info['cpf'] = line.split('CPF:')[-1].strip()
            elif 'Data da avaliação:' in line:
                info['data_avaliacao'] = line.split('Data da avaliação:')[-1].strip()

        return info

    def _extract_indice(self, laudo_text: str) -> list:
        """Extrai o índice do laudo."""
        lines = laudo_text.split('\n')
        indice_items = []
        in_indice = False

        for line in lines:
            # Detectar início do índice
            if 'ÍNDICE DO LAUDO:' in line or 'ÍNDICE:' in line:
                in_indice = True
                continue

            # Detectar fim do índice (próxima seção em maiúsculas ou linha vazia seguida de maiúsculas)
            if in_indice and (line.strip().startswith('CONCLUSÃO ANTECIPADA') or line.strip().startswith('──────')):
                break

            # Extrair itens do índice (linhas numeradas)
            if in_indice and re.match(r'^\d+\.', line.strip()):
                indice_items.append(line.strip())

        return indice_items

    def _extract_cronologia(self, historico_text: str) -> list:
        """Extrai eventos cronológicos do histórico."""
        eventos = []

        # Padrão: data seguida de descrição
        pattern = r'•?\s*(\d{2}/\d{2}/\d{4})[:\-]?\s*(.+?)(?=\n•?\s*\d{2}/\d{2}/\d{4}|\n\n|$)'

        matches = re.finditer(pattern, historico_text, re.DOTALL)

        for match in matches:
            data = match.group(1)
            descricao = match.group(2).strip()
            descricao = ' '.join(descricao.split())  # Remove múltiplos espaços
            eventos.append({'data': data, 'descricao': descricao})

        return eventos

    def format_laudo_narrativo(self, laudo_text: str, output_path: Path):
        """
        Formata laudo em DOCX profissional usando HISTÓRICO NARRATIVO (sem tabela).

        FASE 4 & 5: Histórico Narrativo + Exame Físico Hierárquico

        Este é o novo formato "puro" que:
        - ✅ Não gera NENHUMA tabela
        - ✅ Histórico em parágrafos narrativos
        - ✅ Exame físico com hierarquia visual
        - ✅ Preserva datas e referências médicas

        Args:
            laudo_text: Texto completo do laudo
            output_path: Caminho para salvar o DOCX
        """
        # Extrair informações
        patient_info = self._extract_patient_info(laudo_text)

        add_cover_page(self.doc)
        add_header_for_remaining_pages(self.doc)
        add_footer_all_pages(self.doc)

        self._format_patient_identification(patient_info, include_heading=False)

        # Extrair seções
        intro_text = self._extract_section_introducao(laudo_text)
        metodo_text = self._extract_section_metodologia(laudo_text)
        historico_text = self._extract_section_historico(laudo_text)
        exame_text = self._extract_section_exame_atual(laudo_text)
        discussao_text = self._extract_section_discussao(laudo_text)

        # PROCESSAR SEÇÕES COM NOVOS MÉTODOS

        # 1. INTRODUÇÃO
        if intro_text:
            self._format_section_introducao(intro_text)

        # 2. METODOLOGIA
        if metodo_text:
            self._format_section_metodologia(metodo_text)

        # 3. HISTÓRICO (NOVO - narrativo, sem tabela!)
        if historico_text:
            self._format_narrative_section('3. HISTÓRICO', historico_text)

        # 4. EXAME FÍSICO (NOVO - com hierarquia!)
        if exame_text:
            self._format_physical_exam_section(exame_text)

        # 5. DISCUSSÃO TÉCNICA (NOVO - argumentação legal!)
        if discussao_text:
            self._format_technical_discussion_section(discussao_text)

        # 6. QUESITOS JUDICIAIS (NOVO - formato Antonio Lima!)
        quesitos_text = self._extract_section_quesitos(laudo_text)
        if quesitos_text:
            self._format_quesitos_section(quesitos_text)

        # 7. CONCLUSÃO (FASE 8 - 3 parágrafos assertivos!)
        conclusao_text = self._extract_section_conclusao(laudo_text)
        if conclusao_text:
            self._format_conclusao_section(conclusao_text)

        # 8. REFERÊNCIAS BIBLIOGRÁFICAS (FASE 9 - ABNT/Vancouver!)
        refs_text = self._extract_section_referencias(laudo_text)
        if refs_text:
            self._format_referencias_section(refs_text)

        # NOTA: Assinatura digital NÃO incluída (conforme solicitado)
        # Nomes de peritos NÃO aparecem no documento (genérico)

        # Aplicar fonte global
        self._apply_font_globally()

        # Salvar
        self.doc.save(output_path)

    def format_laudo(self, laudo_text: str, output_path: Path):
        """
        Formata laudo completo em DOCX profissional.

        Args:
            laudo_text: Texto completo do laudo
            output_path: Caminho para salvar o DOCX
        """
        # Extrair informações
        patient_info = self._extract_patient_info(laudo_text)
        indice_items = self._extract_indice(laudo_text)
        sections = self._parse_laudo_sections(laudo_text)

        # CABEÇALHO
        heading = self.doc.add_heading('PARECER TÉCNICO MÉDICO PERICIAL', level=0)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.runs[0].font.size = Pt(16)
        heading.runs[0].font.color.rgb = RGBColor(68, 114, 196)  # Azul profissional
        heading.runs[0].font.bold = True

        self._add_horizontal_line()

        # IDENTIFICAÇÃO
        if patient_info['nome']:
            p = self.doc.add_paragraph()
            p.add_run('INTERESSADO: ').font.bold = True
            p.add_run(patient_info['nome'])
            p.style = 'Normal'
            p.paragraph_format.space_after = Pt(3)

        if patient_info['cpf']:
            p = self.doc.add_paragraph()
            p.add_run('CPF: ').font.bold = True
            p.add_run(patient_info['cpf'])
            p.paragraph_format.space_after = Pt(3)

        if patient_info['data_avaliacao']:
            p = self.doc.add_paragraph()
            p.add_run('Data da avaliação: ').font.bold = True
            p.add_run(patient_info['data_avaliacao'])
            p.paragraph_format.space_after = Pt(12)

        self._add_horizontal_line()

        # ÍNDICE (se disponível)
        if indice_items:
            indice_heading = self.doc.add_heading('ÍNDICE', level=1)
            indice_heading.runs[0].font.size = Pt(14)
            indice_heading.runs[0].font.color.rgb = RGBColor(68, 114, 196)
            indice_heading.paragraph_format.space_before = Pt(12)
            indice_heading.paragraph_format.space_after = Pt(6)

            for item in indice_items:
                p = self.doc.add_paragraph(item)
                p.paragraph_format.left_indent = Inches(0.25)
                p.paragraph_format.space_after = Pt(3)
                # Aplicar fonte
                for run in p.runs:
                    run.font.name = 'Arial'
                    run.font.size = Pt(11)

            self._add_horizontal_line()

        # PROCESSAR SEÇÕES
        for section_title, content in sections.items():
            if section_title == "header" or not content.strip():
                continue

            # Título da seção
            heading = self.doc.add_heading(section_title, level=1)
            heading.runs[0].font.size = Pt(14)
            heading.runs[0].font.color.rgb = RGBColor(68, 114, 196)
            heading.paragraph_format.space_before = Pt(12)
            heading.paragraph_format.space_after = Pt(6)

            # Verificar se é HISTÓRICO DO CASO (para tabela cronológica)
            if 'HISTÓRICO' in section_title.upper():
                eventos = self._extract_cronologia(content)

                if eventos and len(eventos) >= 2:
                    # Criar tabela cronológica
                    table = self.doc.add_table(rows=1, cols=2)
                    table.style = 'Light Grid Accent 1'

                    # Cabeçalho
                    hdr_cells = table.rows[0].cells
                    hdr_cells[0].text = 'Data'
                    hdr_cells[1].text = 'Evento'

                    # Formatar cabeçalho
                    for cell in hdr_cells:
                        for paragraph in cell.paragraphs:
                            for run in paragraph.runs:
                                run.font.bold = True
                                run.font.size = Pt(11)
                                run.font.color.rgb = RGBColor(255, 255, 255)
                        # Cor de fundo do cabeçalho
                        shading_elm = OxmlElement('w:shd')
                        shading_elm.set(qn('w:fill'), '4472C4')
                        cell._element.get_or_add_tcPr().append(shading_elm)

                    # Adicionar eventos
                    for evento in eventos:
                        row_cells = table.add_row().cells
                        row_cells[0].text = evento['data']
                        row_cells[1].text = evento['descricao']

                        # Formatar células
                        for cell in row_cells:
                            for paragraph in cell.paragraphs:
                                paragraph.paragraph_format.space_after = Pt(3)
                                for run in paragraph.runs:
                                    run.font.size = Pt(11)

                    # Ajustar largura das colunas
                    for row in table.rows:
                        row.cells[0].width = Inches(1.2)
                        row.cells[1].width = Inches(5.0)

                    self.doc.add_paragraph()  # Espaço após tabela
                else:
                    # Fallback para texto normal se não conseguir extrair eventos
                    self._add_formatted_content(content)
            else:
                # Conteúdo normal
                self._add_formatted_content(content)

        # RODAPÉ com espaço para assinatura
        self.doc.add_page_break()

        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(72)  # 1 polegada
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Linha de assinatura
        p.add_run('_' * 50)
        p.add_run('\n')
        p.add_run('Assinatura do Perito Médico\n').font.bold = True
        p.add_run('\n')
        p.add_run('CRM: _______________')

        # Aplicar fonte Arial 12pt em todo o documento
        self._apply_font_globally()

        # Salvar
        self.doc.save(output_path)

    def _add_formatted_content(self, content: str):
        """Adiciona conteúdo formatado ao documento."""
        paragraphs = content.split('\n\n')

        for para_text in paragraphs:
            if not para_text.strip():
                continue

            p = self.doc.add_paragraph(para_text.strip())
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.15
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def _apply_font_globally(self):
        """
        Aplica Times New Roman 12pt em todo o documento + espaçamento 1.5.

        FASE 0: Preparação e Estrutura Base
        - Fonte: Times New Roman (padrão jurídico)
        - Tamanho: 12pt para corpo, 11pt em tabelas
        - Espaçamento: 1.5 entrelinhas, 8pt entre parágrafos

        Pensamento Dev Sênior:
        - Aplicar ao final do documento (após toda composição)
        - Garante consistência global
        """
        for paragraph in self.doc.paragraphs:
            # Espaçamento de parágrafo
            if paragraph.paragraph_format.line_spacing is None:
                paragraph.paragraph_format.line_spacing = 1.5
            if paragraph.paragraph_format.space_after is None:
                paragraph.paragraph_format.space_after = Pt(8)

            # Fonte
            for run in paragraph.runs:
                try:
                    run.font.name = 'Times New Roman'
                except:
                    run.font.name = 'Times'  # Fallback

                if run.font.size is None or run.font.size == Pt(0):
                    run.font.size = Pt(12)

        # Aplicar nas tabelas também (11pt)
        for table in self.doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        # Espaçamento
                        if paragraph.paragraph_format.line_spacing is None:
                            paragraph.paragraph_format.line_spacing = 1.5

                        # Fonte
                        for run in paragraph.runs:
                            try:
                                run.font.name = 'Times New Roman'
                            except:
                                run.font.name = 'Times'

                            if run.font.size is None or run.font.size == Pt(0):
                                run.font.size = Pt(11)


class QuesitacaoDocxFormatter:
    """Formata quesitação estratégica em DOCX profissional."""

    def __init__(self):
        self.doc = Document()
        self._setup_styles()

    def _setup_styles(self):
        """Configura estilos do documento."""
        sections = self.doc.sections
        for section in sections:
            section.top_margin = Inches(1.0)
            section.bottom_margin = Inches(1.0)
            section.left_margin = Inches(1.0)
            section.right_margin = Inches(1.0)

    def format_quesitacao(self, quesitacao_text: str, output_path: Path):
        """
        Formata quesitação em DOCX profissional (1 página).

        Args:
            quesitacao_text: Texto da quesitação
            output_path: Caminho para salvar o DOCX
        """
        # Extrair nome do paciente do título
        lines = quesitacao_text.split('\n')
        titulo = lines[0] if lines else "QUESITAÇÃO"

        # CABEÇALHO
        heading = self.doc.add_heading(titulo, level=0)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.runs[0].font.size = Pt(14)
        heading.runs[0].font.color.rgb = RGBColor(68, 114, 196)
        heading.runs[0].font.bold = True
        heading.paragraph_format.space_after = Pt(12)

        # Linha decorativa
        p = self.doc.add_paragraph()
        pPr = p._element.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '12')
        bottom.set(qn('w:color'), '4472C4')
        pBdr.append(bottom)
        pPr.append(pBdr)

        # Extrair quesitos (numerados)
        quesitos = []
        current_quesito = []

        for line in lines[2:]:  # Pular título e linha vazia
            if re.match(r'^\d+\.', line.strip()):
                # Salvar quesito anterior
                if current_quesito:
                    quesitos.append('\n'.join(current_quesito))
                current_quesito = [line.strip()]
            elif line.strip():
                current_quesito.append(line.strip())

        # Salvar último quesito
        if current_quesito:
            quesitos.append('\n'.join(current_quesito))

        # Adicionar quesitos formatados
        for i, quesito in enumerate(quesitos, 1):
            # Número do quesito em negrito
            p = self.doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)

            # Número em negrito
            run_num = p.add_run(f'{i}. ')
            run_num.font.bold = True
            run_num.font.size = Pt(12)
            run_num.font.name = 'Arial'

            # Texto do quesito
            quesito_texto = quesito.split('.', 1)[1] if '.' in quesito else quesito
            run_text = p.add_run(quesito_texto.strip())
            run_text.font.size = Pt(12)
            run_text.font.name = 'Arial'

            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.15

            # Espaço para resposta
            p_resp = self.doc.add_paragraph()
            p_resp.paragraph_format.space_before = Pt(6)
            p_resp.paragraph_format.space_after = Pt(12)
            p_resp.paragraph_format.left_indent = Inches(0.5)

            run_label = p_resp.add_run('RESPOSTA: ')
            run_label.font.bold = True
            run_label.font.size = Pt(11)
            run_label.font.name = 'Arial'

            run_line = p_resp.add_run('_' * 70)
            run_line.font.size = Pt(11)
            run_line.font.name = 'Arial'

        # Salvar (SEM assinatura - quesitação é para advogados)
        self.doc.save(output_path)
