# -*- coding: utf-8 -*-
"""Triagem dos PDFs de documentos_iniciais.

Para cada PDF mede: paginas, texto nativo por pagina, imagens por pagina,
sumario (TOC), produtor/criador e classifica o documento:
  nativo      -> texto eletronico na maior parte das paginas
  digitalizado-> paginas de imagem (precisa OCR)
  misto       -> parte texto, parte imagem
  mapa        -> documento cartografico (pouco texto, muitas imagens vetoriais/raster)
Gera documentos_processados/triagem.json e imprime resumo.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

import pymupdf

RAIZ = Path(__file__).resolve().parent.parent
ORIGEM = RAIZ / "documentos_iniciais"
DESTINO = RAIZ / "documentos_processados"
DESTINO.mkdir(parents=True, exist_ok=True)

LIM_CHARS_PAG = 60      # abaixo disso a pagina e considerada "sem texto"
LIM_FRAC_TEXTO = 0.5    # fracao de paginas com texto para classificar como nativo


def classificar(n_pag, paginas_com_texto, imagens_totais):
    frac = paginas_com_texto / max(n_pag, 1)
    if frac < 0.1 and imagens_totais >= n_pag:
        return "digitalizado"
    if frac < LIM_FRAC_TEXTO:
        return "misto"
    if frac >= LIM_FRAC_TEXTO and imagens_totais > n_pag * 3:
        return "nativo_imagens"
    return "nativo"


def main():
    resultados = []
    for pdf in sorted(ORIGEM.glob("*.pdf")):
        info = {
            "arquivo": pdf.name,
            "bytes": pdf.stat().st_size,
            "sha256_12": hashlib.sha256(pdf.read_bytes()).hexdigest()[:12],
        }
        try:
            doc = pymupdf.open(pdf)
        except Exception as e:  # noqa: BLE001
            info["erro"] = str(e)
            resultados.append(info)
            continue
        meta = doc.metadata or {}
        toc = doc.get_toc(simple=True)
        chars = []
        imagens = 0
        pags_com_texto = 0
        for pg in doc:
            t = pg.get_text("text").strip()
            chars.append(len(t))
            if len(t) >= LIM_CHARS_PAG:
                pags_com_texto += 1
            imagens += len(pg.get_images(full=False))
        n = len(chars)
        info.update({
            "paginas": n,
            "chars_total": sum(chars),
            "chars_med_pagina": round(sum(chars) / max(n, 1)),
            "paginas_com_texto": pags_com_texto,
            "imagens": imagens,
            "toc_entradas": len(toc),
            "produtor": meta.get("producer") or "",
            "criador": meta.get("creator") or "",
            "tem_cid_garbled": False,
        })
        # detecta texto corrompido (codigos CID sem mapeamento)
        amostra = doc[0].get_text("text") + (doc[n // 2].get_text("text") if n > 1 else "")
        if re.search(r"\(cid:\d+\)", amostra) or "\ufffd" in amostra:
            info["tem_cid_garbled"] = True
        info["classificacao"] = classificar(n, pags_com_texto, imagens)
        doc.close()
        resultados.append(info)

    saida = DESTINO / "triagem.json"
    saida.write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"{'arquivo':<72} {'pag':>4} {'ch/pag':>7} {'img':>6} {'toc':>4} {'classe':>16}")
    for r in resultados:
        nome = r["arquivo"]
        nome = (nome[:69] + "...") if len(nome) > 72 else nome
        print(f"{nome:<72} {r.get('paginas','-'):>4} {r.get('chars_med_pagina','-'):>7} "
              f"{r.get('imagens','-'):>6} {r.get('toc_entradas','-'):>4} {r.get('classificacao','-'):>16}")
    if any("erro" in r for r in resultados):
        print("\nERROS:", [r["arquivo"] for r in resultados if "erro" in r], file=sys.stderr)
    print(f"\nSalvo em: {saida}")


if __name__ == "__main__":
    main()
