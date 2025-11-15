#!/usr/bin/env python3
"""
Script para expandir a tabela de CIDs com códigos oficiais mais comuns em perícias.

Baseado em:
- CID-10 oficial da OMS/DATASUS
- Anexo III do Decreto 3.048/99
- Experiência prática em perícias médicas previdenciárias
"""

import json
from pathlib import Path

# CIDs MAIS COMUNS EM PERÍCIAS MÉDICAS PREVIDENCIÁRIAS
# Fonte: CID-10 oficial + estatísticas INSS + Decreto 3.048/99

CIDS_EXPANSAO = [
    # ==================================================================
    # CAPÍTULO XIX: LESÕES E TRAUMATISMOS (S00-T98)
    # ==================================================================

    # Fraturas do Membro Superior (S42-S62)
    {
        "codigo": "S42",
        "descricao": "Fratura do ombro e do braço",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "ombro", "úmero", "braço", "trauma"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S42.0",
        "descricao": "Fratura da clavícula",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "clavícula", "ombro", "trauma"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S52",
        "descricao": "Fratura do antebraço",
        "categoria": "traumatismos",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "antebraço", "rádio", "ulna", "punho"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S52.5",
        "descricao": "Fratura da extremidade distal do rádio",
        "categoria": "traumatismos",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "rádio", "distal", "punho", "Colles"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S62",
        "descricao": "Fratura ao nível do punho e da mão",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "punho", "mão", "carpo", "metacarpo"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S62.0",
        "descricao": "Fratura do escafoide",
        "categoria": "traumatismos",
        "frequencia": "media",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "escafoide", "carpo", "punho"],
        "decreto_3048_99": True
    },

    # Fraturas do Membro Inferior (S72-S92)
    {
        "codigo": "S72",
        "descricao": "Fratura do fêmur",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "fêmur", "femur", "coxa", "quadril"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S72.0",
        "descricao": "Fratura do colo do fêmur",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "colo", "fêmur", "quadril", "femur"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S82",
        "descricao": "Fratura da perna, incluindo tornozelo",
        "categoria": "traumatismos",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "perna", "tíbia", "fíbula", "tornozelo"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S82.0",
        "descricao": "Fratura da patela",
        "categoria": "traumatismos",
        "frequencia": "media",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "patela", "rótula", "joelho"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S82.2",
        "descricao": "Fratura da diáfise da tíbia",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "tíbia", "diáfise", "perna"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S82.6",
        "descricao": "Fratura do maléolo lateral",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "maléolo", "tornozelo", "fíbula"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S92",
        "descricao": "Fratura do pé",
        "categoria": "traumatismos",
        "frequencia": "media",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "pé", "metatarso", "calcâneo", "tarso"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S92.0",
        "descricao": "Fratura do calcâneo",
        "categoria": "traumatismos",
        "frequencia": "media",
        "grupo_anexo_iii": "fraturas",
        "keywords": ["fratura", "calcâneo", "calcanhar", "pé"],
        "decreto_3048_99": True
    },

    # Luxações, Entorses e Distensões (S43, S53, S63, S73, S83, S93)
    {
        "codigo": "S43",
        "descricao": "Luxação, entorse e distensão do ombro",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "lesoes_articulares",
        "keywords": ["luxação", "entorse", "ombro", "acromioclavicular"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S43.0",
        "descricao": "Luxação da articulação do ombro",
        "categoria": "traumatismos",
        "frequencia": "media",
        "grupo_anexo_iii": "lesoes_articulares",
        "keywords": ["luxação", "ombro", "glenoumeral", "deslocamento"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S63",
        "descricao": "Luxação, entorse e distensão do punho e mão",
        "categoria": "traumatismos",
        "frequencia": "media",
        "grupo_anexo_iii": "lesoes_articulares",
        "keywords": ["luxação", "entorse", "punho", "mão", "carpo"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S83",
        "descricao": "Luxação, entorse e distensão do joelho",
        "categoria": "traumatismos",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "lesoes_articulares",
        "keywords": ["luxação", "entorse", "joelho", "ligamento", "menisco"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S83.2",
        "descricao": "Ruptura de menisco",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "lesoes_articulares",
        "keywords": ["menisco", "ruptura", "joelho", "lesão", "cartilagem"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S83.5",
        "descricao": "Entorse e distensão do ligamento cruzado do joelho",
        "categoria": "traumatismos",
        "frequencia": "alta",
        "grupo_anexo_iii": "lesoes_articulares",
        "keywords": ["ligamento", "cruzado", "LCA", "LCP", "joelho", "entorse"],
        "decreto_3048_99": True
    },
    {
        "codigo": "S93",
        "descricao": "Luxação, entorse e distensão do tornozelo e pé",
        "categoria": "traumatismos",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "lesoes_articulares",
        "keywords": ["entorse", "tornozelo", "pé", "ligamento", "torção"],
        "decreto_3048_99": True
    },

    # Traumatismos Múltiplos e Não Especificados (T07, T14)
    {
        "codigo": "T07",
        "descricao": "Traumatismos múltiplos não especificados",
        "categoria": "traumatismos",
        "frequencia": "media",
        "grupo_anexo_iii": "politrauma",
        "keywords": ["politrauma", "múltiplos", "traumatismos", "acidente"],
        "decreto_3048_99": True
    },
    {
        "codigo": "T14",
        "descricao": "Traumatismo de região não especificada do corpo",
        "categoria": "traumatismos",
        "frequencia": "baixa",
        "grupo_anexo_iii": "traumatismos_gerais",
        "keywords": ["trauma", "lesão", "não especificado", "geral"],
        "decreto_3048_99": True
    },

    # Sequelas de Traumatismos (T90-T93)
    {
        "codigo": "T90",
        "descricao": "Sequelas de traumatismo da cabeça",
        "categoria": "sequelas",
        "frequencia": "media",
        "grupo_anexo_iii": "sequelas_traumaticas",
        "keywords": ["sequela", "trauma", "cabeça", "TCE", "craniano"],
        "decreto_3048_99": True
    },
    {
        "codigo": "T91",
        "descricao": "Sequelas de traumatismo do pescoço e tronco",
        "categoria": "sequelas",
        "frequencia": "media",
        "grupo_anexo_iii": "sequelas_traumaticas",
        "keywords": ["sequela", "trauma", "pescoço", "tronco", "coluna"],
        "decreto_3048_99": True
    },
    {
        "codigo": "T92",
        "descricao": "Sequelas de traumatismo do membro superior",
        "categoria": "sequelas",
        "frequencia": "alta",
        "grupo_anexo_iii": "sequelas_traumaticas",
        "keywords": ["sequela", "trauma", "membro", "superior", "braço"],
        "decreto_3048_99": True
    },
    {
        "codigo": "T93",
        "descricao": "Sequelas de traumatismo do membro inferior",
        "categoria": "sequelas",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "sequelas_traumaticas",
        "keywords": ["sequela", "trauma", "membro", "inferior", "perna"],
        "decreto_3048_99": True
    },

    # ==================================================================
    # CAPÍTULO XIII: DOENÇAS OSTEOMUSCULARES (M00-M99)
    # ==================================================================

    # Dorsopatias (M40-M54)
    {
        "codigo": "M50",
        "descricao": "Transtornos dos discos cervicais",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "alta",
        "grupo_anexo_iii": "dorsopatias",
        "keywords": ["hérnia", "disco", "cervical", "pescoço", "protrusão"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M50.1",
        "descricao": "Transtorno do disco cervical com radiculopatia",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "alta",
        "grupo_anexo_iii": "dorsopatias",
        "keywords": ["hérnia", "cervical", "radiculopatia", "nervo", "dor"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M51",
        "descricao": "Outros transtornos de discos intervertebrais",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "dorsopatias",
        "keywords": ["hérnia", "disco", "lombar", "protrusão", "coluna"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M51.1",
        "descricao": "Transtornos de discos lombares com radiculopatia",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "dorsopatias",
        "keywords": ["hérnia", "lombar", "ciática", "radiculopatia", "L4", "L5", "S1"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M54",
        "descricao": "Dorsalgia",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "dorsopatias",
        "keywords": ["dor", "costas", "dorsalgia", "coluna", "lombalgia"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M54.2",
        "descricao": "Cervicalgia",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "alta",
        "grupo_anexo_iii": "dorsopatias",
        "keywords": ["dor", "cervical", "pescoço", "cervicalgia"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M54.3",
        "descricao": "Ciática",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "dorsopatias",
        "keywords": ["ciática", "ciatalgia", "nervo", "ciático", "dor"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M54.4",
        "descricao": "Lumbago com ciática",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "dorsopatias",
        "keywords": ["lumbago", "ciática", "lombalgia", "dor", "lombar"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M54.5",
        "descricao": "Dor lombar baixa",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "dorsopatias",
        "keywords": ["lombalgia", "dor", "lombar", "baixa", "costas"],
        "decreto_3048_99": True
    },

    # Transtornos dos Tecidos Moles (M60-M79)
    {
        "codigo": "M65",
        "descricao": "Sinovite e tenossinovite",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "alta",
        "grupo_anexo_iii": "tecidos_moles",
        "keywords": ["sinovite", "tenossinovite", "tendão", "inflamação"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M65.3",
        "descricao": "Dedo em gatilho",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "media",
        "grupo_anexo_iii": "tecidos_moles",
        "keywords": ["dedo", "gatilho", "tendão", "travamento"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M70",
        "descricao": "Transtornos dos tecidos moles por uso excessivo",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "alta",
        "grupo_anexo_iii": "tecidos_moles",
        "keywords": ["bursite", "tendinite", "uso", "excessivo", "LER"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M75",
        "descricao": "Lesões do ombro",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "lesoes_ombro",
        "keywords": ["ombro", "manguito", "rotador", "tendinite", "bursite"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M75.0",
        "descricao": "Capsulite adesiva do ombro",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "media",
        "grupo_anexo_iii": "lesoes_ombro",
        "keywords": ["capsulite", "ombro", "congelado", "adesiva"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M75.1",
        "descricao": "Síndrome do manguito rotador",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "lesoes_ombro",
        "keywords": ["manguito", "rotador", "ruptura", "tendinite", "ombro"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M75.3",
        "descricao": "Tendinite calcificante do ombro",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "media",
        "grupo_anexo_iii": "lesoes_ombro",
        "keywords": ["tendinite", "calcificante", "ombro", "cálcio"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M77",
        "descricao": "Outras entesopatias",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "alta",
        "grupo_anexo_iii": "entesopatias",
        "keywords": ["epicondilite", "fasciite", "entesopatia", "tendão"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M77.0",
        "descricao": "Epicondilite medial",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "media",
        "grupo_anexo_iii": "entesopatias",
        "keywords": ["epicondilite", "medial", "cotovelo", "golfista"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M77.1",
        "descricao": "Epicondilite lateral",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "alta",
        "grupo_anexo_iii": "entesopatias",
        "keywords": ["epicondilite", "lateral", "cotovelo", "tenista"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M79",
        "descricao": "Outros transtornos dos tecidos moles",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "media",
        "grupo_anexo_iii": "tecidos_moles",
        "keywords": ["fibromialgia", "mialgia", "dor", "muscular"],
        "decreto_3048_99": True
    },
    {
        "codigo": "M79.3",
        "descricao": "Paniculite não especificada",
        "categoria": "sistema_musculoesqueletico",
        "frequencia": "baixa",
        "grupo_anexo_iii": "tecidos_moles",
        "keywords": ["paniculite", "gordura", "inflamação", "subcutâneo"],
        "decreto_3048_99": True
    },

    # ==================================================================
    # CAPÍTULO VI: DOENÇAS DO SISTEMA NERVOSO (G00-G99)
    # ==================================================================

    # Transtornos dos Nervos, Raízes e Plexos (G50-G59)
    {
        "codigo": "G56",
        "descricao": "Mononeuropatias dos membros superiores",
        "categoria": "sistema_nervoso",
        "frequencia": "alta",
        "grupo_anexo_iii": "neuropatias",
        "keywords": ["neuropatia", "nervo", "compressão", "membro", "superior"],
        "decreto_3048_99": True
    },
    {
        "codigo": "G56.0",
        "descricao": "Síndrome do túnel do carpo",
        "categoria": "sistema_nervoso",
        "frequencia": "muito_alta",
        "grupo_anexo_iii": "neuropatias",
        "keywords": ["túnel", "carpo", "mediano", "nervo", "compressão", "punho"],
        "decreto_3048_99": True
    },
    {
        "codigo": "G56.2",
        "descricao": "Lesão do nervo ulnar",
        "categoria": "sistema_nervoso",
        "frequencia": "media",
        "grupo_anexo_iii": "neuropatias",
        "keywords": ["ulnar", "nervo", "cotovelo", "compressão", "cubital"],
        "decreto_3048_99": True
    },
    {
        "codigo": "G56.3",
        "descricao": "Lesão do nervo radial",
        "categoria": "sistema_nervoso",
        "frequencia": "media",
        "grupo_anexo_iii": "neuropatias",
        "keywords": ["radial", "nervo", "paralisia", "sábado", "compressão"],
        "decreto_3048_99": True
    },
    {
        "codigo": "G57",
        "descricao": "Mononeuropatias dos membros inferiores",
        "categoria": "sistema_nervoso",
        "frequencia": "media",
        "grupo_anexo_iii": "neuropatias",
        "keywords": ["neuropatia", "nervo", "membro", "inferior", "perna"],
        "decreto_3048_99": True
    },
    {
        "codigo": "G57.0",
        "descricao": "Lesão do nervo ciático",
        "categoria": "sistema_nervoso",
        "frequencia": "alta",
        "grupo_anexo_iii": "neuropatias",
        "keywords": ["ciático", "nervo", "ciatalgia", "compressão"],
        "decreto_3048_99": True
    },
    {
        "codigo": "G57.3",
        "descricao": "Lesão do nervo fibular comum",
        "categoria": "sistema_nervoso",
        "frequencia": "media",
        "grupo_anexo_iii": "neuropatias",
        "keywords": ["fibular", "peroneal", "nervo", "pé", "caído"],
        "decreto_3048_99": True
    },

    # Polineuropatias (G60-G64)
    {
        "codigo": "G62",
        "descricao": "Outras polineuropatias",
        "categoria": "sistema_nervoso",
        "frequencia": "media",
        "grupo_anexo_iii": "polineuropatias",
        "keywords": ["polineuropatia", "neuropatia", "periférica", "múltiplos"],
        "decreto_3048_99": True
    },
    {
        "codigo": "G62.9",
        "descricao": "Polineuropatia não especificada",
        "categoria": "sistema_nervoso",
        "frequencia": "baixa",
        "grupo_anexo_iii": "polineuropatias",
        "keywords": ["polineuropatia", "periférica", "não", "especificada"],
        "decreto_3048_99": True
    },

    # ==================================================================
    # CAPÍTULO V: TRANSTORNOS MENTAIS (F00-F99)
    # ==================================================================

    # Transtornos de Ansiedade e Relacionados ao Estresse
    {
        "codigo": "F32",
        "descricao": "Episódios depressivos",
        "categoria": "transtornos_mentais",
        "frequencia": "alta",
        "grupo_anexo_iii": "transtornos_mentais",
        "keywords": ["depressão", "episódio", "depressivo", "humor"],
        "decreto_3048_99": True
    },
    {
        "codigo": "F33",
        "descricao": "Transtorno depressivo recorrente",
        "categoria": "transtornos_mentais",
        "frequencia": "alta",
        "grupo_anexo_iii": "transtornos_mentais",
        "keywords": ["depressão", "recorrente", "crônica", "episódios"],
        "decreto_3048_99": True
    },
    {
        "codigo": "F41",
        "descricao": "Outros transtornos ansiosos",
        "categoria": "transtornos_mentais",
        "frequencia": "alta",
        "grupo_anexo_iii": "transtornos_mentais",
        "keywords": ["ansiedade", "pânico", "fobia", "generalizada"],
        "decreto_3048_99": True
    },
    {
        "codigo": "F43",
        "descricao": "Reações ao estresse grave e transtornos de adaptação",
        "categoria": "transtornos_mentais",
        "frequencia": "alta",
        "grupo_anexo_iii": "transtornos_mentais",
        "keywords": ["estresse", "TEPT", "trauma", "adaptação", "pós-traumático"],
        "decreto_3048_99": True
    },
    {
        "codigo": "F43.1",
        "descricao": "Estado de estresse pós-traumático",
        "categoria": "transtornos_mentais",
        "frequencia": "media",
        "grupo_anexo_iii": "transtornos_mentais",
        "keywords": ["TEPT", "pós-traumático", "trauma", "estresse"],
        "decreto_3048_99": True
    }
]


def expand_cid_table():
    """Expande a tabela de CIDs com novos códigos."""

    # Carregar tabela atual
    table_path = Path(__file__).parent.parent / "data" / "reference" / "tabela_cid.json"

    with open(table_path, "r", encoding="utf-8") as f:
        current_data = json.load(f)

    print(f"Tabela atual: {current_data['metadata']['total_cids']} CIDs")

    # Obter códigos já existentes
    existing_codes = {cid["codigo"] for cid in current_data["cids_auxilio_acidente"]}

    # Adicionar apenas CIDs novos
    added_count = 0
    for new_cid in CIDS_EXPANSAO:
        if new_cid["codigo"] not in existing_codes:
            current_data["cids_auxilio_acidente"].append(new_cid)
            added_count += 1
            print(f"  + Adicionado: {new_cid['codigo']} - {new_cid['descricao']}")

    # Ordenar por código
    current_data["cids_auxilio_acidente"].sort(key=lambda x: x["codigo"])

    # Atualizar metadata
    current_data["metadata"]["total_cids"] = len(current_data["cids_auxilio_acidente"])
    current_data["metadata"]["versao"] = "2.0"
    current_data["metadata"]["data_atualizacao"] = "2025-10-21"
    current_data["metadata"]["fonte"] = "CID-10 oficial OMS/DATASUS + Experiência Artemis + Decreto 3.048/99"
    current_data["metadata"]["notas"] = (
        "Tabela expandida com CIDs mais frequentes em perícias de auxílio-acidente. "
        "Inclui traumatismos (S/T), doenças osteomusculares (M), sistema nervoso (G) "
        "e transtornos mentais (F). Total de códigos baseados em estatísticas do INSS."
    )

    # Salvar tabela expandida
    with open(table_path, "w", encoding="utf-8") as f:
        json.dump(current_data, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Tabela expandida com sucesso!")
    print(f"   Novos CIDs adicionados: {added_count}")
    print(f"   Total de CIDs agora: {current_data['metadata']['total_cids']}")

    # Estatísticas
    stats = {
        "traumatismos": 0,
        "sistema_musculoesqueletico": 0,
        "sistema_nervoso": 0,
        "transtornos_mentais": 0,
        "sequelas": 0,
        "outros": 0
    }

    for cid in current_data["cids_auxilio_acidente"]:
        categoria = cid.get("categoria", "outros")
        if categoria in stats:
            stats[categoria] += 1
        else:
            stats["outros"] += 1

    print(f"\n📊 Distribuição por categoria:")
    for cat, count in sorted(stats.items(), key=lambda x: x[1], reverse=True):
        if count > 0:
            print(f"   {cat}: {count} CIDs ({count*100/len(current_data['cids_auxilio_acidente']):.1f}%)")


if __name__ == "__main__":
    expand_cid_table()