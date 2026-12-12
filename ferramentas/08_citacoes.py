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

from referencias_pdf import padrao_pdf, pagina_do_link, validar_intervalo

RAIZ = Path(__file__).resolve().parent.parent
MD = RAIZ / "documentos_processados" / "markdown"
FONTE_EXT = RAIZ / "fontes_externas"
ANALISES = RAIZ / "eixos" / "analises"
CATALOGO = RAIZ / "documentos_processados" / "catalogo.json"

def main():
    catalogo = json.loads(CATALOGO.read_text(encoding="utf-8"))["documentos"]
    externos = re.compile(padrao_pdf(f.name for f in FONTE_EXT.rglob("*.pdf")))
    erros = []
    n_pares = n_ext = 0
    for md in sorted(ANALISES.rglob("*.md")):
        partes = md.relative_to(ANALISES).parts
        if any(p.startswith("_") for p in partes):
            continue
        texto = md.read_text(encoding="utf-8")
        rel = "/".join(partes)

        vistos = set()
        referencias = []
        for linha in texto.splitlines():
            slug = None
            for item in re.finditer(r"(?:([a-z0-9-]+)\s+)?\[\[p\.(\d+)\]\]", linha):
                if item[1] in catalogo:
                    slug = item[1]
                if not slug:
                    erros.append(f"{rel}: citação sem documento reconhecido: {item[0]}")
                    continue
                referencias.append((slug, item[2]))
        for slug, p in referencias:
            chave = (slug, int(p))
            if chave in vistos:
                continue
            vistos.add(chave)
            n_pares += 1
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
        for alvo in re.findall(r"\]\(\.\./\.\./\.\./fontes_externas/([^)\n]+\.pdf#[^)\n]*)\)", texto):
            pdf = FONTE_EXT / alvo.partition("#")[0]
            if not pdf.is_file() or not pdf.resolve().is_relative_to(FONTE_EXT.resolve()):
                erros.append(f"{rel}: PDF local ausente ou fora do acervo: {alvo}")
                continue
            try:
                with pymupdf.open(pdf) as doc:
                    pagina = pagina_do_link(alvo, doc.page_count)
                chave = (pdf.name, pagina, None)
                if chave not in vistos_ext:
                    vistos_ext.add(chave)
                    n_ext += 1
            except ValueError as erro:
                erros.append(f"{rel}: {erro}")
        for m in externos.finditer(texto):
            nome, p1, p2 = m["pdf"], m["inicio"], m["fim"]
            if not p1:
                continue
            chave = (nome, int(p1), int(p2) if p2 else None)
            if chave in vistos_ext:
                continue
            vistos_ext.add(chave)
            n_ext += 1
            encontrados = list(FONTE_EXT.rglob(nome))
            if len(encontrados) != 1:
                erros.append(f"{rel}: fonte externa ausente ou ambígua: {nome}")
                continue
            with pymupdf.open(encontrados[0]) as doc:
                total = doc.page_count
            try:
                validar_intervalo(m, total)
            except ValueError as erro:
                erros.append(f"{rel}: {erro} ({total} p.)")

        print(f"{rel}: {len(vistos)} citações do acervo, {len(vistos_ext)} externas")

    print(f"citações checadas — acervo: {n_pares} pares slug×página | externas: {n_ext}")
    if erros:
        print("ERROS:")
        for e in erros:
            print(f"  - {e}")
        sys.exit(1)
    print("ok: todas as citações alcançam a fonte declarada")


if __name__ == "__main__":
    main()
