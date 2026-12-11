# -*- coding: utf-8 -*-
"""Checa as citações das análises (eixos/analises/) contra as fontes reais.

Convenção (ver eixos/analises/_MODELO.md):
  - ACERVO:  `slug [[p.N]]`      — slug do catálogo; a página N precisa existir
                                    como âncora isolada ou imagem integral catalogada.
  - EXTERNO: `arquivo.pdf, p.N`  — arquivo em fontes_externas/; o PDF precisa
                                    ter ≥ N páginas (intervalo `p.N-M` exige ambas).

Saída: resumo por análise; exit 1 em qualquer erro. Leve de propósito: checa
EXISTÊNCIA e ALCANCE da citação, nunca o mérito (D8).
"""
import json
import re
import sys
from pathlib import Path

import pymupdf

RAIZ = Path(__file__).resolve().parent.parent
MD = RAIZ / "documentos_processados" / "markdown"
FONTE_EXT = RAIZ / "fontes_externas"
ANALISES = RAIZ / "eixos" / "analises"
CATALOGO = RAIZ / "documentos_processados" / "catalogo.json"

RX_ACERVO = re.compile(r"([a-z0-9][a-z0-9\-]{3,})\s+\[\[p\.(\d+)\]\]")
RX_EXTERNO = re.compile(r"([a-z0-9][a-z0-9\-]*\.pdf),?\s+p\.(\d+)(?:\s*-\s*(\d+))?")


def main():
    catalogo = json.loads(CATALOGO.read_text(encoding="utf-8"))["documentos"]
    erros = []
    n_pares = n_ext = 0
    for md in sorted(ANALISES.rglob("*.md")):
        partes = md.relative_to(ANALISES).parts
        if any(p.startswith("_") for p in partes):
            continue
        texto = md.read_text(encoding="utf-8")
        rel = "/".join(partes)

        vistos = set()
        for slug, p in RX_ACERVO.findall(texto):
            chave = (slug, int(p))
            if chave in vistos:
                continue
            vistos.add(chave)
            n_pares += 1
            if slug not in catalogo:
                erros.append(f"{rel}: slug fora do catálogo: {slug} [[p.{p}]]")
                continue
            arquivo = MD / f"{slug}.md"
            if not arquivo.exists():
                erros.append(f"{rel}: markdown ausente para {slug}")
                continue
            doc = catalogo[slug]
            saidas = doc["saidas"]
            imagens = [*saidas.get("placas", []), *saidas.get("mapas", [])]
            tem_imagem = any(Path(i).name == f"{slug}__p{p}.png" and
                             (CATALOGO.parent / i).is_file() for i in imagens)
            marca = rf"^\[\[p\.{p}\]\][ \t]*$"
            if not (1 <= int(p) <= doc["paginas"] and
                    (tem_imagem or re.search(marca, arquivo.read_text(encoding="utf-8"), re.M))):
                erros.append(f"{rel}: página fora do documento: {slug} [[p.{p}]]")

        vistos_ext = set()
        for nome, p1, p2 in RX_EXTERNO.findall(texto):
            chave = (nome, int(p1), int(p2) if p2 else None)
            if chave in vistos_ext:
                continue
            vistos_ext.add(chave)
            n_ext += 1
            encontrados = list(FONTE_EXT.rglob(nome))
            if not encontrados:
                erros.append(f"{rel}: fonte externa ausente: {nome}")
                continue
            with pymupdf.open(encontrados[0]) as doc:
                total = doc.page_count
            for p in [int(p1), int(p2)] if p2 else [int(p1)]:
                if not (1 <= p <= total):
                    erros.append(f"{rel}: página {p} fora do PDF {nome} ({total} p.)")

    print(f"citações checadas — acervo: {n_pares} pares slug×página | externas: {n_ext}")
    if erros:
        print("ERROS:")
        for e in erros:
            print(f"  - {e}")
        sys.exit(1)
    print("ok: todas as citações alcançam a fonte declarada")


if __name__ == "__main__":
    main()
