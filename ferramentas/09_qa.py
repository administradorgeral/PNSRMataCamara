# -*- coding: utf-8 -*-
"""Gera publico/dados/qa/pack.json — o pack de conhecimento do "Pergunte ao
mapa" (D15) — e atualiza as cópias dos markdowns em publico/fontes/markdown/.

Fontes: documentos_processados/markdown/*.md + catalogo.json + eixos/*.yaml +
eixos/analises/**/*.md + documentos_processados/externas/catalogo_externo.json
Saída: pack.json = {gerado_em, documentos, chunks, analises, normas, instrumentos,
contexto, entidades, lacunas}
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
from tempfile import TemporaryDirectory

import yaml
from portal_estudos import publicar
from externas import preparar_pack

RAIZ = Path(__file__).resolve().parent.parent
MD = RAIZ / "documentos_processados" / "markdown"
CATALOGO = RAIZ / "documentos_processados" / "catalogo.json"
EIXOS = RAIZ / "eixos"
SAIDA = RAIZ / "publico" / "dados" / "qa" / "pack.json"
COPIA_MD = RAIZ / "publico" / "fontes" / "markdown"
MIN_CHUNKS = 500
TAM_MAX_BYTES = 3_000_000
TAM_CHUNK = 700

RE_PAGINA = re.compile(r"^\[\[p\.(\d+)\]\][ \t]*$", re.M)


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


# ---------- D16: estruturação dos julgamentos curados para o motor de resposta ----------

def bullets(secao_txt):
    """Linhas '- ' de uma seção markdown, juntando continuação indentada."""
    saida = []
    for linha in secao_txt.split("\n"):
        if re.match(r"^\s*-\s+", linha):
            saida.append(re.sub(r"^\s*-\s+", "", linha).strip())
        elif saida and linha.strip():
            saida[-1] += " " + linha.strip()
    return [b for b in saida if b]


def parse_evidencias(ev, slugs_validos):
    """Extrai [{slug, paginas}] de um trecho 'slug [[p.N]], [[p.M]] ...'."""
    evidencias, atual = [], None
    for m in re.finditer(r"([a-z0-9][a-z0-9\-]+)|\[\[p\.(\d+)\]\]", ev):
        if m.group(1):
            if atual:
                evidencias.append(atual)
            slug = m.group(1)
            atual = {"slug": slug if slug in slugs_validos else None, "paginas": []}
        elif atual is not None:
            atual["paginas"].append(int(m.group(2)))
    if atual:
        evidencias.append(atual)
    return [e for e in evidencias if e["slug"] and e["paginas"]]


def parse_achado(linha, slugs_validos):
    """'fato — evidência: slug [[p.N]] (tipo)' → {texto, evidencias, qualidade}."""
    partes = re.split(r"\s+—\s+evidência:\s+", linha, maxsplit=1)
    texto = partes[0].strip()
    qualidade, ev = "", partes[1] if len(partes) == 2 else ""
    if ev:
        mtipo = re.search(r"\(([^()]*)\)\s*$", ev)
        if mtipo:
            qualidade = mtipo.group(1).strip()
            ev = ev[: mtipo.start()]
    achado = {"texto": texto, "evidencias": parse_evidencias(ev, slugs_validos), "qualidade": qualidade}
    if qualidade == "simulação do projeto com fontes externas":
        achado["simulacao"] = True
        destino = re.search(r"\]\(#([a-z0-9-]+)\)", ev)
        if destino:
            achado["secao"] = destino[1]
    return achado


RE_RELACAO = re.compile(
    r"^(?P<fato>.+?)\s+—\s+(?P<a>[a-z\-]+)\s+↔\s+(?P<b>[a-z\-]+):\s*"
    r"(?P<termo>harmonia|complementaridade|tensão|conflito)\s+—\s+(?P<detalhe>.+)$",
    re.S,
)


def parse_analise(md_path, slugs_validos):
    """Análise curada → estrutura consultável (D16). Tolerante: seção ausente
    vira lista vazia; linha fora do padrão preserva o texto sem evidência."""
    texto = md_path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", texto, re.S)
    if not m:
        raise SystemExit(f"análise sem frontmatter: {md_path}")
    fm = yaml.safe_load(m.group(1)) or {}
    corpo = texto[m.end():]

    def secao(nome):
        mm = re.search(rf"^## {nome}\s*\n(.*?)(?=^## |\Z)", corpo, re.M | re.S)
        return mm.group(1).strip() if mm else ""

    achados = [parse_achado(b, slugs_validos) for b in bullets(secao("Achados"))]
    relacoes = []
    for b in bullets(secao("Relações entre eixos")):
        r = RE_RELACAO.match(b)
        if r:
            relacoes.append({
                "fato": r.group("fato").strip(),
                "a": r.group("a"), "b": r.group("b"), "termo": r.group("termo"),
                "detalhe": r.group("detalhe").strip(),
            })
        else:
            relacoes.append({"fato": b, "a": "", "b": "", "termo": "", "detalhe": ""})
    return {
        "id": md_path.relative_to(EIXOS / "analises").with_suffix("").as_posix(),
        "eixo": fm.get("eixo", ""),
        "eixos_complementares": fm.get("eixos_complementares") or [],
        "escopo": (fm.get("escopo") or "").strip(),
        "documentos": fm.get("documentos") or [],
        "normas": fm.get("normas") or [],
        "achados": achados,
        "relacoes": relacoes,
        "lacunas": [parse_achado(b, slugs_validos) for b in bullets(secao("Lacunas do acervo"))],
        "conclusao": bullets(secao("Conclusão")),
        "qualidade": bullets(secao("Qualidade da evidência")),
    }


def analises_estruturadas(slugs_validos):
    raiz = EIXOS / "analises"
    saida = []
    for md in sorted(raiz.rglob("*.md")):
        partes = md.relative_to(raiz).parts
        if any(p.startswith("_") for p in partes):
            continue
        saida.append(parse_analise(md, slugs_validos))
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
    instrumentos = secao("instrumentos", EIXOS / "instrumentos.yaml", "instrumentos")
    contexto = secao("contexto", EIXOS / "contexto-territorial.yaml", "relacoes")
    entidades = secao("entidades", EIXOS / "entidades.yaml", "entidades")
    lacunas = secao("lacunas", EIXOS / "lacunas.yaml", "lacunas")
    eixos_def = secao("eixos", EIXOS / "eixos.yaml", "eixos")
    vinculos_raw = (yaml.safe_load((EIXOS / "vinculos.yaml").read_text(encoding="utf-8")) or {}).get("documentos", {}) or {}

    ids_eixos = {e.get("id") for e in eixos_def}
    vinculos = {}
    for slug, v in vinculos_raw.items():
        if slug not in catalogo:
            erros.append(f"vinculos.yaml: slug fora do catálogo: {slug}")
            continue
        conj = set(v.get("eixos") or [])
        for s in v.get("secoes") or []:
            if s.get("eixo"):
                conj.add(s["eixo"])
        fora = conj - ids_eixos
        if fora:
            erros.append(f"vinculos.yaml {slug}: eixos inexistentes: {sorted(fora)}")
        vinculos[slug] = sorted(conj)

    analises = analises_estruturadas(set(catalogo.keys()))
    for a in analises:
        if set(a["eixos_complementares"]) - ids_eixos:
            erros.append(f"análise {a['id']}: eixo complementar desconhecido")
        if a["eixo"] not in ids_eixos:
            erros.append(f"análise {a['id']}: eixo inexistente: {a['eixo']}")
        if not a["achados"]:
            erros.append(f"análise {a['id']}: sem achados parseados — modelo mudou?")

    ids_entidades = {e.get("id") for e in entidades}
    for r in contexto:
        if r.get("sujeito") not in ids_entidades:
            erros.append(f"contexto {r.get('id')}: sujeito fora de entidades.yaml: {r.get('sujeito')}")

    documentos = {
        slug: {"titulo": dados.get("titulo") or dados.get("nome") or slug, "paginas": dados.get("paginas", 0)}
        for slug, dados in sorted(catalogo.items())
    }
    documentos_externos, fontes_externas, instrumentos_publicos = preparar_pack(instrumentos, normas)
    ids_normas = {n.get("id") for n in normas}
    ids_inst = [it.get("id") for it in instrumentos]
    if len(ids_inst) != len(set(ids_inst)):
        erros.append("instrumentos.yaml: ids duplicados")
    for it in instrumentos:
        if it.get("norma_id") not in ids_normas:
            erros.append(f"instrumento {it.get('id')}: norma inexistente {it.get('norma_id')}")

    pack = {
        "gerado_em": date.today().isoformat(),
        "nota": "derivado por ferramentas/09_qa.py — nunca edite à mão (D15/D16)",
        "documentos": documentos,
        "documentos_externos": documentos_externos,
        "chunks": chunks,
        "analises": chunks_das_analises(),
        "analises_estruturadas": analises,
        "eixos": [
            {k: e.get(k) for k in ("id", "nome", "escopo", "perguntas_de_julgamento", "sinais")}
            for e in eixos_def
        ],
        "vinculos": vinculos,
        "normas": [
            {k: n.get(k) for k in ("id", "tipo", "uso", "esfera", "numero", "data", "assunto", "base", "eixos", "citacoes", "fonte_externa")}
            for n in normas
        ],
        "instrumentos": instrumentos_publicos,
        "mapa_fontes_externas": fontes_externas,
        "contexto": [
            {k: r.get(k) for k in ("id", "sujeito", "predicado", "objeto", "confianca", "base", "evidencia")}
            for r in contexto
        ],
        "entidades": [{k: e.get(k) for k in ("id", "tipo", "nome")} for e in entidades],
        "lacunas": [
            {k: l.get(k) for k in ("id", "eixo", "status", "descricao", "desfecho", "sintese")}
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
    for doc in catalogo.values():
        for imagem in doc["saidas"].get("imagens_tabelas", []):
            for rel in (Path(imagem), Path(imagem).with_suffix(".csv")):
                destino = COPIA_MD.parent / rel
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(MD.parent / rel, destino)

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    conteudo = json.dumps(pack, ensure_ascii=False, separators=(",", ":"))
    tamanho = len(conteudo.encode("utf-8"))
    if tamanho > TAM_MAX_BYTES:
        print(f"ERRO: pack com {tamanho/1e6:.2f} MB (orçamento {TAM_MAX_BYTES/1e6:.0f} MB)")
        sys.exit(1)

    # Só substituir o pacote anterior depois da gravação completa e da validação.
    with TemporaryDirectory(dir=SAIDA.parent) as pasta:
        temporario = Path(pasta) / SAIDA.name
        temporario.write_text(conteudo, encoding="utf-8")
        temporario.replace(SAIDA)

    abertas = sum(1 for l in pack["lacunas"] if l.get("status") == "aberta")
    n_achados = sum(len(a["achados"]) for a in analises)
    n_relacoes = sum(len(a["relacoes"]) for a in analises)
    print(f"pack: {SAIDA.relative_to(RAIZ)} ({tamanho/1e6:.2f} MB)")
    print(f"chunks do acervo: {len(chunks)} | análises: {len(analises)} ({n_achados} achados, {n_relacoes} relações) | normas: {len(normas)} | instrumentos: {len(instrumentos)} | contexto: {len(contexto)} | entidades: {len(entidades)} | lacunas: {abertas} abertas/{len(lacunas) - abertas} fechadas")
    print(f"markdowns copiados para publico/fontes/markdown/: {copiados}")
    publicar(d["arquivo"] for d in fontes_externas.values())


if __name__ == "__main__":
    main()
