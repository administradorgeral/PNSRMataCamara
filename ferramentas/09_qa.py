# -*- coding: utf-8 -*-
"""Gera publico/dados/qa/pack.json — o pack de conhecimento do "Pergunte ao
mapa" (D15) — e atualiza as cópias dos markdowns em publico/fontes/markdown/.

Fontes: documentos_processados/markdown/*.md + catalogo.json + eixos/*.yaml +
eixos/analises/**/*.md
Saída: pack.json = {gerado_em, documentos, chunks, analises, normas, contexto,
entidades, lacunas}
Checagens:
  - todo chunk cita slug existente no catálogo com página dentro do nº de páginas
  - mínimo de chunks (acervo integral presente)
  - seções curadas não vazias (normas, contexto, entidades)
  - orçamento de tamanho (erro > 3 MB)
Saída adicional: cópias dos 28 markdowns em publico/fontes/markdown/ (para as
citações do portal linkarem o texto integral).
Exit 1 em erro.
"""
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
MD = RAIZ / "documentos_processados" / "markdown"
CATALOGO = RAIZ / "documentos_processados" / "catalogo.json"
EIXOS = RAIZ / "eixos"
SAIDA = RAIZ / "publico" / "dados" / "qa" / "pack.json"
COPIA_MD = RAIZ / "publico" / "fontes" / "markdown"
MIN_CHUNKS = 500
TAM_MAX_BYTES = 3_000_000
TAM_CHUNK = 700

RE_PAGINA = re.compile(r"\[\[p\.(\d+)\]\]")


def fatiar(texto, limite=TAM_CHUNK):
    """Fatiar um bloco em pedaços de ~`limite` chars na fronteira de frase."""
    pedacos = []
    atual = texto.strip()
    while len(atual) > limite:
        corte = atual.rfind(". ", 0, limite)
        if corte < limite // 2:
            corte = limite - 1
        pedacos.append(atual[: corte + 1].strip())
        atual = atual[corte + 1 :].strip()
    if atual:
        pedacos.append(atual)
    return pedacos


def chunks_do_acervo(catalogo):
    chunks = []
    for arquivo in sorted(MD.glob("*.md")):
        slug = arquivo.stem
        if slug not in catalogo:
            raise SystemExit(f"markdown fora do catálogo: {slug}")
        total = catalogo[slug].get("paginas", 0)
        texto = arquivo.read_text(encoding="utf-8")
        partes = RE_PAGINA.split(texto)
        atual = {"p": 1, "buf": ""}
        for i in range(1, len(partes), 2):
            p = int(partes[i])
            bloco = partes[i + 1] if i + 1 < len(partes) else ""
            if atual["buf"] and p != atual["p"]:
                chunks.append((slug, atual["p"], atual["buf"]))
                atual = {"p": p, "buf": ""}
            atual["p"] = p
            atual["buf"] += " " + re.sub(r"\s+", " ", bloco).strip()
        if atual["buf"].strip():
            chunks.append((slug, atual["p"], atual["buf"]))
    # refatia os blocos longos e filtra ruído
    saida = []
    for slug, p, buf in chunks:
        buf = buf.strip()
        if len(buf) < 80:
            continue
        for pedaco in fatiar(buf):
            saida.append({"s": slug, "p": p, "t": pedaco})
    for c in saida:
        paginas = catalogo[c["s"]].get("paginas", 0)
        if not (1 <= c["p"] <= paginas):
            raise SystemExit(f"chunk com página fora do documento: {c['s']} p.{c['p']} (paginas={paginas})")
    return saida


def chunks_das_analises():
    saida = []
    raiz = EIXOS / "analises"
    for md in sorted(raiz.rglob("*.md")):
        partes = md.relative_to(raiz).parts
        if any(p.startswith("_") for p in partes):
            continue
        texto = re.sub(r"\s+", " ", md.read_text(encoding="utf-8")).strip()
        saida.append({"s": "analise:" + "/".join(partes).removesuffix(".md"), "t": texto})
    return saida


def secao(nome, caminho, chave):
    dados = yaml.safe_load(caminho.read_text(encoding="utf-8")) or {}
    valores = dados.get(chave, []) or []
    if not valores:
        raise SystemExit(f"{caminho.name}: seção '{chave}' vazia ({nome})")
    return valores


def main():
    catalogo = json.loads(CATALOGO.read_text(encoding="utf-8"))["documentos"]
    erros = []

    try:
        chunks = chunks_do_acervo(catalogo)
    except SystemExit as e:
        erros.append(str(e))
        chunks = []
    if len(chunks) < MIN_CHUNKS:
        erros.append(f"poucos chunks: {len(chunks)} (mínimo {MIN_CHUNKS}) — conversão mudou?")

    normas = secao("normas", EIXOS / "normas.yaml", "normas")
    contexto = secao("contexto", EIXOS / "contexto-territorial.yaml", "relacoes")
    entidades = secao("entidades", EIXOS / "entidades.yaml", "entidades")
    lacunas = secao("lacunas", EIXOS / "lacunas.yaml", "lacunas")

    ids_entidades = {e.get("id") for e in entidades}
    for r in contexto:
        if r.get("sujeito") not in ids_entidades:
            erros.append(f"contexto {r.get('id')}: sujeito fora de entidades.yaml: {r.get('sujeito')}")

    documentos = {
        slug: {"titulo": dados.get("titulo") or dados.get("nome") or slug, "paginas": dados.get("paginas", 0)}
        for slug, dados in sorted(catalogo.items())
    }

    pack = {
        "gerado_em": date.today().isoformat(),
        "nota": "derivado por ferramentas/09_qa.py — nunca edite à mão (D15)",
        "documentos": documentos,
        "chunks": chunks,
        "analises": chunks_das_analises(),
        "normas": [
            {k: n.get(k) for k in ("id", "tipo", "esfera", "numero", "data", "assunto", "base", "eixos", "fonte_externa")}
            for n in normas
        ],
        "contexto": [
            {k: r.get(k) for k in ("id", "sujeito", "predicado", "objeto", "confianca", "base", "evidencia")}
            for r in contexto
        ],
        "entidades": [{k: e.get(k) for k in ("id", "tipo", "nome")} for e in entidades],
        "lacunas": [
            {k: l.get(k) for k in ("id", "eixo", "status", "descricao")}
            for l in lacunas
        ],
    }

    if erros:
        print("ERROS:")
        for e in erros:
            print(f"  - {e}")
        sys.exit(1)

    # cópias dos markdowns para as citações linkarem o texto integral
    COPIA_MD.mkdir(parents=True, exist_ok=True)
    copiados = 0
    for arquivo in sorted(MD.glob("*.md")):
        shutil.copy2(arquivo, COPIA_MD / arquivo.name)
        copiados += 1

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    conteudo = json.dumps(pack, ensure_ascii=False, separators=(",", ":"))
    SAIDA.write_text(conteudo, encoding="utf-8")
    tamanho = len(conteudo.encode("utf-8"))
    if tamanho > TAM_MAX_BYTES:
        print(f"ERRO: pack com {tamanho/1e6:.2f} MB (orçamento {TAM_MAX_BYTES/1e6:.0f} MB)")
        sys.exit(1)

    abertas = sum(1 for l in pack["lacunas"] if l.get("status") == "aberta")
    print(f"pack: {SAIDA.relative_to(RAIZ)} ({tamanho/1e6:.2f} MB)")
    print(f"chunks do acervo: {len(chunks)} | análises: {len(pack['analises'])} | normas: {len(normas)} | contexto: {len(contexto)} | entidades: {len(entidades)} | lacunas: {abertas} abertas/{len(lacunas) - abertas} fechadas")
    print(f"markdowns copiados para publico/fontes/markdown/: {copiados}")


if __name__ == "__main__":
    main()
