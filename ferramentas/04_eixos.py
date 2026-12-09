# -*- coding: utf-8 -*-
"""Valida eixos e vínculos e gera eixos/indice.json (visão mesclada).

Fontes: eixos/eixos.yaml + eixos/vinculos.yaml + eixos/normas.yaml +
documentos_processados/catalogo.json
Checagens:
  - ids de eixo únicos e não vazios
  - todo slug em vínculos existe no catálogo
  - todo eixo citado em vínculos está definido
  - seções: de<=ate, dentro do nº de páginas do documento, eixo definido
  - nenhum slug vinculado duas vezes ao mesmo eixo
  - normas: id único, tipo/esfera válidos, assunto e base obrigatórios, eixo
    definido, citação com slug existente e página dentro do documento
Saída: eixos/indice.json (por eixo -> docs/seções/normas; por doc -> eixos;
normas; pendentes)
Exit 1 em erro de integridade.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
EIXOS_YAML = RAIZ / "eixos" / "eixos.yaml"
VINCULOS_YAML = RAIZ / "eixos" / "vinculos.yaml"
NORMAS_YAML = RAIZ / "eixos" / "normas.yaml"
CATALOGO = RAIZ / "documentos_processados" / "catalogo.json"
TIPOS_NORMA = {"lei", "decreto", "portaria", "resolucao", "plano", "lista", "projeto-de-lei"}
ESFERAS = {"federal", "estadual", "municipal"}
SECOES_OBRIGATORIAS = [
    "## Achados",
    "## Relações entre eixos",
    "## Lacunas do acervo",
    "## Qualidade da evidência",
    "## Conclusão",
]
TERMOS_RELACAO = {"harmonia", "complementaridade", "tensão", "conflito"}


def validar_analises(erros):
    """Valida as análises em eixos/analises/ contra o modelo (leve: estrutura,
    não mérito). Arquivos iniciados com '_' e pastas '_*' são fora de escopo."""
    raiz = RAIZ / "eixos" / "analises"
    if not raiz.exists():
        return 0
    n = 0
    for md in sorted(raiz.rglob("*.md")):
        partes = md.relative_to(raiz).parts
        if any(p.startswith("_") for p in partes):
            continue
        n += 1
        rel = "/".join(partes)
        texto = md.read_text(encoding="utf-8")
        for secao in SECOES_OBRIGATORIAS:
            if secao not in texto:
                erros.append(f"análise {rel}: seção ausente: {secao}")
        m = re.search(r"## Relações entre eixos\s*\n(.*?)(?=\n## |\Z)", texto, re.S)
        if m:
            itens = [ln for ln in m.group(1).splitlines() if ln.strip().startswith("-")]
            if not itens:
                erros.append(f"análise {rel}: 'Relações entre eixos' sem item (use '- nenhuma identificada' se for o caso)")
            for ln in itens:
                if not any(t in ln for t in TERMOS_RELACAO):
                    erros.append(f"análise {rel}: relação sem termo do vocabulário fechado: {ln.strip()[:70]}")
    return n
INDICE = RAIZ / "eixos" / "indice.json"


def main():
    erros = []
    eixos = yaml.safe_load(EIXOS_YAML.read_text(encoding="utf-8"))
    vinculos = yaml.safe_load(VINCULOS_YAML.read_text(encoding="utf-8"))
    catalogo = json.loads(CATALOGO.read_text(encoding="utf-8"))["documentos"]

    ids_eixos = [e["id"] for e in eixos.get("eixos", [])]
    if len(ids_eixos) != len(set(ids_eixos)):
        erros.append("ids de eixo duplicados em eixos.yaml")
    set_eixos = set(ids_eixos)

    docs_vinculos = vinculos.get("documentos", {}) or {}
    por_eixo = {e: {"documentos": [], "secoes": []} for e in ids_eixos}
    por_doc = {}

    for slug, v in docs_vinculos.items():
        if slug not in catalogo:
            erros.append(f"vínculo de slug inexistente no catálogo: {slug}")
            continue
        paginas = catalogo[slug].get("paginas", 0)
        lista = v.get("eixos") or []
        if len(lista) != len(set(lista)):
            erros.append(f"{slug}: eixo repetido no vínculo")
        if not lista:
            erros.append(f"{slug}: vínculo sem eixos (remova ou preencha)")
        for e in lista:
            if e not in set_eixos:
                erros.append(f"{slug}: eixo não definido em eixos.yaml: {e}")
                continue
            por_eixo[e]["documentos"].append(slug)
        por_doc[slug] = sorted(lista)
        if not str(v.get("base", "")).strip():
            erros.append(f"{slug}: vínculo sem 'base' (justificativa obrigatória)")
        for s in v.get("secoes") or []:
            e = s.get("eixo")
            de, ate = s.get("de"), s.get("ate")
            if e not in set_eixos:
                erros.append(f"{slug}: seção com eixo não definido: {e}")
            elif e not in lista:
                erros.append(f"{slug}: seção de eixo {e} não listado no vínculo do documento")
            if not (isinstance(de, int) and isinstance(ate, int) and 1 <= de <= ate <= paginas):
                erros.append(f"{slug}: seção inválida (de={de}, ate={ate}, paginas={paginas})")
                continue
            por_eixo.setdefault(e, {"documentos": [], "secoes": []})["secoes"].append(
                {"documento": slug, "de": de, "ate": ate, "nota": s.get("nota", "")}
            )

    # normas.yaml — caderno de normas citadas no acervo (abastecimento dos eixos)
    norm_por_eixo = {e: [] for e in ids_eixos}
    normas = []
    if not NORMAS_YAML.exists():
        erros.append("eixos/normas.yaml ausente (o caderno de normas é parte do sistema)")
    else:
        normas_yaml = yaml.safe_load(NORMAS_YAML.read_text(encoding="utf-8"))
        normas = normas_yaml.get("normas", []) or []
        ids_normas = [n.get("id", "") for n in normas]
        if len(ids_normas) != len(set(ids_normas)):
            erros.append("ids de norma duplicados em normas.yaml")
        for n in normas:
            nid = str(n.get("id", "")).strip() or "(sem id)"
            if not str(n.get("id", "")).strip():
                erros.append("norma sem id")
                continue
            if n.get("tipo") not in TIPOS_NORMA:
                erros.append(f"norma {nid}: tipo inválido: {n.get('tipo')}")
            if n.get("esfera") not in ESFERAS:
                erros.append(f"norma {nid}: esfera inválida: {n.get('esfera')}")
            if not str(n.get("assunto", "")).strip():
                erros.append(f"norma {nid}: sem assunto")
            if not str(n.get("base", "")).strip():
                erros.append(f"norma {nid}: sem 'base' (justificativa obrigatória)")
            eixos_norma = n.get("eixos") or []
            if not eixos_norma:
                erros.append(f"norma {nid}: sem eixos (remova ou preencha)")
            for e in eixos_norma:
                if e not in set_eixos:
                    erros.append(f"norma {nid}: eixo não definido em eixos.yaml: {e}")
                else:
                    norm_por_eixo[e].append(n.get("id"))
            citacoes = n.get("citacoes") or []
            fonte_externa = str(n.get("fonte_externa", "")).strip()
            if not citacoes and not fonte_externa:
                erros.append(f"norma {nid}: sem citações nem 'fonte_externa' (toda norma vem do acervo citada ou de fonte externa declarada)")
            for c in citacoes:
                slug = c.get("slug")
                p = c.get("p")
                if slug not in catalogo:
                    erros.append(f"norma {nid}: citação com slug inexistente no catálogo: {slug}")
                    continue
                paginas = catalogo[slug].get("paginas", 0)
                if not (isinstance(p, int) and 1 <= p <= paginas):
                    erros.append(f"norma {nid}: página inválida em {slug}: p={p} (paginas={paginas})")

    n_analises = validar_analises(erros)

    pendentes = sorted(s for s in catalogo if s not in por_doc)
    eixos_vazios = sorted(e for e, d in por_eixo.items() if not d["documentos"])

    if erros:
        print("ERROS de integridade:")
        for e in erros:
            print(f"  - {e}")
        sys.exit(1)

    indice = {
        "gerado_em": date.today().isoformat(),
        "fontes": [
            "eixos/eixos.yaml",
            "eixos/vinculos.yaml",
            "eixos/normas.yaml",
            "documentos_processados/catalogo.json",
        ],
        "eixos": {
            e["id"]: {
                "nome": e["nome"],
                "documentos": sorted(por_eixo[e["id"]]["documentos"]),
                "secoes": por_eixo[e["id"]]["secoes"],
                "normas": norm_por_eixo[e["id"]],
            }
            for e in eixos["eixos"]
        },
        "normas": [
            {
                "id": n.get("id"),
                "tipo": n.get("tipo"),
                "esfera": n.get("esfera"),
                "data": n.get("data"),
                "assunto": n.get("assunto"),
                "citacoes": n.get("citacoes"),
                "eixos": n.get("eixos"),
            }
            for n in sorted(normas, key=lambda x: x.get("id", ""))
        ],
        "documentos": por_doc,
        "pendentes": pendentes,
        "eixos_vazios": eixos_vazios,
    }
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"eixos: {len(ids_eixos)} | documentos vinculados: {len(por_doc)}/{len(catalogo)} | pendentes: {len(pendentes)}")
    por_esfera = {"federal": 0, "estadual": 0, "municipal": 0}
    for n in normas:
        if n.get("esfera") in por_esfera:
            por_esfera[n["esfera"]] += 1
    print(f"normas citadas no acervo: {len(normas)} (federal {por_esfera['federal']}, estadual {por_esfera['estadual']}, municipal {por_esfera['municipal']}) | análises: {n_analises}")
    for e in ids_eixos:
        n_docs = len(por_eixo[e]["documentos"])
        n_sec = len(por_eixo[e]["secoes"])
        n_norm = len(norm_por_eixo[e])
        print(f"  {e:<22} docs={n_docs:>2} secoes={n_sec:>2} normas={n_norm}")
    if pendentes:
        print("pendentes (sem vínculo):")
        for p in pendentes:
            print(f"  - {p}")
    if eixos_vazios:
        print("eixos sem documentos (lacuna, não erro):", ", ".join(eixos_vazios))
    print(f"índice: {INDICE}")


if __name__ == "__main__":
    main()
