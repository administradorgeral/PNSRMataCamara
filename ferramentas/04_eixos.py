# -*- coding: utf-8 -*-
"""Valida eixos e vínculos e gera eixos/indice.json (visão mesclada).

Fontes: eixos/eixos.yaml + eixos/vinculos.yaml + documentos_processados/catalogo.json
Checagens:
  - ids de eixo únicos e não vazios
  - todo slug em vínculos existe no catálogo
  - todo eixo citado em vínculos está definido
  - seções: de<=ate, dentro do nº de páginas do documento, eixo definido
  - nenhum slug vinculado duas vezes ao mesmo eixo
Saída: eixos/indice.json (por eixo -> docs/seções; por doc -> eixos; pendentes)
Exit 1 em erro de integridade.
"""
import json
import sys
from datetime import date
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
EIXOS_YAML = RAIZ / "eixos" / "eixos.yaml"
VINCULOS_YAML = RAIZ / "eixos" / "vinculos.yaml"
CATALOGO = RAIZ / "documentos_processados" / "catalogo.json"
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

    pendentes = sorted(s for s in catalogo if s not in por_doc)
    eixos_vazios = sorted(e for e, d in por_eixo.items() if not d["documentos"])

    if erros:
        print("ERROS de integridade:")
        for e in erros:
            print(f"  - {e}")
        sys.exit(1)

    indice = {
        "gerado_em": date.today().isoformat(),
        "fontes": ["eixos/eixos.yaml", "eixos/vinculos.yaml", "documentos_processados/catalogo.json"],
        "eixos": {
            e["id"]: {
                "nome": e["nome"],
                "documentos": sorted(por_eixo[e["id"]]["documentos"]),
                "secoes": por_eixo[e["id"]]["secoes"],
            }
            for e in eixos["eixos"]
        },
        "documentos": por_doc,
        "pendentes": pendentes,
        "eixos_vazios": eixos_vazios,
    }
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"eixos: {len(ids_eixos)} | documentos vinculados: {len(por_doc)}/{len(catalogo)} | pendentes: {len(pendentes)}")
    for e in ids_eixos:
        n_docs = len(por_eixo[e]["documentos"])
        n_sec = len(por_eixo[e]["secoes"])
        print(f"  {e:<22} docs={n_docs:>2} secoes={n_sec}")
    if pendentes:
        print("pendentes (sem vínculo):")
        for p in pendentes:
            print(f"  - {p}")
    if eixos_vazios:
        print("eixos sem documentos (lacuna, não erro):", ", ".join(eixos_vazios))
    print(f"índice: {INDICE}")


if __name__ == "__main__":
    main()
