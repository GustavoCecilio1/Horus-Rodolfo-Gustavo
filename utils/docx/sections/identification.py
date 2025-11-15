"""
Módulo de formatação: IDENTIFICAÇÃO DO PERICIANDO

Estrutura (conforme modelo Deoclecio):
● INTERESSADO: NOME COMPLETO
● CPF: XXX.XXX.XXX-XX

Redução: 80 linhas (original) → 45 linhas (modularizado) = -44%
"""
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from .base import SectionBase
import re


class IdentificationSection(SectionBase):
    """Formatação da seção de identificação do periciando."""

    @staticmethod
    def extract_patient_info(laudo_text: str) -> dict:
        """
        Extrai informações do paciente do texto do laudo.

        Args:
            laudo_text: Texto completo do laudo TXT

        Returns:
            dict com keys: 'nome', 'cpf', 'data_nascimento'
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
                info['cpf'] = IdentificationSection._normalize_cpf(cpf_raw)

            # Buscar Data de Nascimento (futuro)
            elif 'Data de Nascimento:' in line or 'Data de nascimento:' in line:
                info['data_nascimento'] = line.split(':')[-1].strip()

        return info

    @staticmethod
    def _normalize_cpf(cpf: str) -> str:
        """
        Normaliza CPF para formato XXX.XXX.XXX-XX.

        Args:
            cpf: CPF em qualquer formato

        Returns:
            CPF formatado ou original se inválido
        """
        # Remover tudo que não é dígito
        cpf_clean = re.sub(r'\D', '', cpf)

        # Validar
        if len(cpf_clean) != 11:
            return cpf  # Retornar original se inválido

        # Aplicar máscara: XXX.XXX.XXX-XX
        return f"{cpf_clean[:3]}.{cpf_clean[3:6]}.{cpf_clean[6:9]}-{cpf_clean[9:]}"

    @staticmethod
    def format(doc, patient_info: dict, include_heading: bool = True):
        """
        Formata seção de identificação do periciando em DOCX.

        Estrutura:
        - Cabeçalho: "LAUDO MÉDICO PERICIAL" (14pt negrito centralizado)
        - Dados: Bullets com "● INTERESSADO:" / "● CPF:"

        Args:
            doc: Documento DOCX
            patient_info: Dict com 'nome' e 'cpf'
            include_heading: Se True, adiciona cabeçalho "LAUDO MÉDICO PERICIAL"
        """
        # ========== CABEÇALHO: LAUDO MÉDICO PERICIAL ==========
        if include_heading:
            heading = doc.add_paragraph('LAUDO MÉDICO PERICIAL', style='Heading 1')
            heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # ========== DADOS COM BULLETS ==========
        # INTERESSADO
        if patient_info.get('nome'):
            p_nome = doc.add_paragraph(style='BodyFirstPage')

            # Bullet + INTERESSADO em negrito
            p_nome.add_run('● ')
            run_label = p_nome.add_run('INTERESSADO: ')
            run_label.font.bold = True

            # Nome em normal
            p_nome.add_run(patient_info['nome'])

        # CPF
        if patient_info.get('cpf'):
            p_cpf = doc.add_paragraph(style='BodyFirstPage')
            p_cpf.paragraph_format.space_after = Pt(12)

            # Bullet + CPF em negrito
            p_cpf.add_run('● ')
            run_label = p_cpf.add_run('CPF: ')
            run_label.font.bold = True

            # CPF em normal
            p_cpf.add_run(patient_info['cpf'])
