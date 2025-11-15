# 📚 DADOS DE REFERÊNCIA - HÓRUS

**Propósito:** Esta pasta contém dados de referência utilizados pelos agentes do sistema Hórus para validação, enriquecimento e conformidade legal.

---

## 📁 Arquivos Disponíveis

### 1. `tabela_cid.json`

**Descrição:** Tabela de CIDs (Classificação Internacional de Doenças) mais frequentes em perícias de auxílio-acidente.

**Estrutura:**
```json
{
  "cids_auxilio_acidente": [
    {
      "codigo": "M51",
      "descricao": "Outros transtornos de discos intervertebrais (hérnia de disco lombar)",
      "categoria": "sistema_musculoesqueletico",
      "frequencia": "muito_alta",
      "grupo_anexo_iii": "hernia_disco_lombar",
      "keywords": ["hérnia", "disco", "lombar", "intervertebral", "ciática"],
      "decreto_3048_99": true
    }
  ],
  "metadata": { ... }
}
```

**Campos:**
- `codigo` - Código CID-10 oficial (ex: "M51", "S72")
- `descricao` - Nome da doença/lesão em português
- `categoria` - Agrupamento por sistema (musculoesquelético, traumatismos, etc)
- `frequencia` - Prevalência em perícias ("muito_alta", "alta")
- `grupo_anexo_iii` - Classificação do Decreto 3.048/99
- `keywords` - Lista de termos para busca/matching automático
- `decreto_3048_99` - Boolean indicando conformidade com legislação

**Uso:**
- **ClaudeExtractorAgent:** Extrair e validar CID do PDF
- **QualityControlAgent:** Verificar se CID está na lista oficial
- **TechnicalDiscussionAgent:** Fundamentar argumentação técnica

**Estatísticas:**
- Total: 31 CIDs catalogados
- Musculoesquelético: 17 (54,8%)
- Traumatismos: 9 (29,0%)
- Transtornos mentais: 4 (12,9%)

**Fonte:** Experiência prática Artemis Perícias + Decreto 3.048/99 Anexo III

---

## 🔄 Atualização dos Dados

### Quando Atualizar?

1. **Novo CID frequente** aparece em > 5 casos reais
2. **Mudança legislativa** (alteração do Decreto 3.048/99)
3. **Feedback do Dr. Rodolfo** sobre CIDs relevantes faltando
4. **Erro de catalogação** identificado

### Como Atualizar?

1. Editar arquivo `tabela_cid.json`
2. Adicionar novo CID seguindo estrutura existente
3. Atualizar `metadata.total_cids`
4. Atualizar `metadata.data_atualizacao`
5. Commitar com mensagem: `chore(reference): adiciona CID XYZ à tabela`

**Exemplo de novo CID:**
```json
{
  "codigo": "S42",
  "descricao": "Fratura do ombro e do braço",
  "categoria": "traumatismos",
  "frequencia": "alta",
  "grupo_anexo_iii": "fraturas_membro_superior",
  "keywords": ["fratura", "ombro", "clavícula", "úmero"],
  "decreto_3048_99": true
}
```

---

## 📖 Glossário de Categorias

**Categorias Disponíveis:**
- `sistema_musculoesqueletico` - Ossos, músculos, articulações, tendões
- `traumatismos` - Fraturas, luxações, traumatismos diversos (S00-T98)
- `transtornos_mentais` - Depressão, TEPT, ansiedade, burnout (F00-F99)
- `sistema_nervoso` - Síndrome túnel do carpo, neuropatias (G00-G99)
- `doencas_ouvido` - PAIR, perda auditiva (H60-H95)
- `sistema_respiratorio` - Pneumoconiose, doenças ocupacionais (J00-J99)

**Frequências:**
- `muito_alta` - Aparece em >30% dos casos
- `alta` - Aparece em 10-30% dos casos
- `media` - Aparece em 3-10% dos casos (não usado ainda)
- `baixa` - Aparece em <3% dos casos (não usado ainda)

---

## 🔗 Referências Legais

**Decreto 3.048/99 - Anexo III**
Regulamenta o auxílio-acidente e lista as patologias que podem gerar redução permanente da capacidade laborativa.

**Lei 8.213/91 - Art. 86**
Define o benefício de auxílio-acidente para segurados que sofreram acidente de qualquer natureza.

---

## 🚀 Evolução Futura

**Planejado para esta pasta:**

1. **tabela_medicamentos.json** - Lista de medicamentos comuns em tratamentos pós-acidente
2. **tabela_procedimentos.json** - Códigos TUSS de procedimentos médicos
3. **decretos/** - Textos completos de decretos e leis em TXT/PDF
4. **templates_medicos/** - Templates de relatórios médicos padrão
5. **tabela_profissoes.json** - CBO com análise de demanda física por profissão

---

**Última atualização:** 19/10/2025
**Mantenedor:** Dr. Rodolfo + Claude Code
**Versão:** 1.0
