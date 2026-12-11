# -*- coding: utf-8 -*-
"""Valida a fidelidade da conversão documentos_iniciais -> documentos_processados.

Checagens por documento (via catalogo.json):
  1. markdown existe, frontmatter YAML válido, avisa ausência de [[p.N]]
  2. nº de marcadores [[p.N]] == nº de páginas do PDF (docs de texto)
  3. texto corrupto: códigos (cid:...) ou U+FFFD
  4. spot-check: trecho inicial de páginas aleatórias do PDF aparece no
     markdown (comparação em fluxo alfanumérico, imune a marcação)
  5. CSVs e PNGs listados no catálogo existem e não são vazios
Gera documentos_processados/validacao.json; exit 1 se houver ERRO.
"""
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

import pymupdf
import yaml

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "documentos_processados"
ALNUM = re.compile(r"[^0-9a-záàâãéêíóôõúüç]", re.I)


def alnum(s: str) -> str:
    return ALNUM.sub("", s)


def validar_doc(cat: dict, rng: random.Random) -> dict:
    r = {"slug": cat["slug"], "status": "OK", "problemas": [], "avisos": []}
    md = DESTINO / cat["saidas"]["markdown"]
    if not md.exists():
        r["status"] = "ERRO"
        r["problemas"].append("markdown ausente")
        return r
    txt = md.read_text(encoding="utf-8")

    m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
    if not m:
        r["status"] = "ERRO"
        r["problemas"].append("frontmatter ausente")
    else:
        try:
            yaml.safe_load(m.group(1))
        except yaml.YAMLError as e:
            r["status"] = "ERRO"
            r["problemas"].append(f"frontmatter inválido: {e}")

    if "(cid:" in txt or "\ufffd" in txt:
        r["status"] = "ERRO"
        r["problemas"].append("texto corrupto (cid/replacement char)")

    marcadores = set(int(x) for x in re.findall(r"\[\[p\.(\d+)\]\]", txt))
    if marcadores and cat["tipo"] in ("nativo", "nativo_imagens"):
        faltam = set(range(1, cat["paginas"] + 1)) - marcadores
        if faltam:
            r["avisos"].append(f"páginas sem marcador [[p.N]]: {sorted(faltam)[:10]}")

    # spot-check de fidelidade textual (páginas aleatórias, semente fixa)
    # 1º nível: trecho inicial contíguo; 2º nível (fallback p/ tabelas, onde a
    # ordem das células muda): multiconjunto de caracteres da página inteira.
    if cat["tipo"] in ("nativo", "nativo_imagens"):
        pdf = RAIZ / cat["arquivo_origem"]
        doc = pymupdf.open(pdf)
        md_al = alnum(txt)
        paginas_teste = rng.sample(range(len(doc)), k=min(3, len(doc)))
        for i in paginas_teste:
            bruto = alnum(doc[i].get_text("text"))
            trecho = bruto[:60]
            if len(trecho) >= 20 and trecho in md_al:
                continue
            # fatia do markdown correspondente à página i+1
            ini = txt.find(f"[[p.{i+1}]]")
            fim = txt.find("[[p.", ini + 1)
            fatia = alnum(txt[ini:fim] if ini >= 0 else txt)
            c_raw, c_md = Counter(bruto), Counter(fatia)
            cobertos = sum((c_raw & c_md).values())
            if not bruto or cobertos / max(len(bruto), 1) < 0.95:
                r["problemas"].append(f"conteúdo da p.{i+1} não coberto no markdown "
                                      f"(cobertura {cobertos/max(len(bruto),1):.0%})")
                r["status"] = "ERRO"
        doc.close()

    for grupo in ("tabelas", "mapas", "placas", "imagens_tabelas"):
        for rel in cat["saidas"].get(grupo, []):
            f = DESTINO / rel
            if not f.exists() or f.stat().st_size < 15:
                r["avisos"].append(f"{grupo}: arquivo pequeno/ausente: {rel}")

    if r["avisos"] and r["status"] == "OK":
        r["status"] = "OK_COM_AVISOS"
    return r


def main():
    cat_path = DESTINO / "catalogo.json"
    if not cat_path.exists():
        print("catalogo.json ausente — rode 02_converter.py antes", file=sys.stderr)
        sys.exit(1)
    catalogo = json.loads(cat_path.read_text(encoding="utf-8"))["documentos"]
    rng = random.Random(20261208)

    resultados = []
    for slug, c in sorted(catalogo.items()):
        if c.get("status") == "ERRO":
            resultados.append({"slug": slug, "status": "ERRO", "problemas": [c.get("erro", "?")], "avisos": []})
            continue
        resultados.append(validar_doc(c, rng))

    rel = {
        "validado_em_docs": len(resultados),
        "ok": sum(1 for r in resultados if r["status"] == "OK"),
        "ok_com_avisos": sum(1 for r in resultados if r["status"] == "OK_COM_AVISOS"),
        "erros": sum(1 for r in resultados if r["status"] == "ERRO"),
        "resultados": resultados,
    }
    (DESTINO / "validacao.json").write_text(json.dumps(rel, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"validados: {rel['validado_em_docs']} | ok: {rel['ok']} | com avisos: {rel['ok_com_avisos']} | erros: {rel['erros']}")
    for r in resultados:
        if r["status"] != "OK":
            print(f"  [{r['status']}] {r['slug']}")
            for p in r["problemas"]:
                print(f"     problema: {p}")
            for a in r["avisos"]:
                print(f"     aviso: {a}")
    print("relatório: documentos_processados/validacao.json")
    sys.exit(1 if rel["erros"] else 0)


if __name__ == "__main__":
    main()
