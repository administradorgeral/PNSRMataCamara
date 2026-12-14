"""Contrato do índice local. Caminhos derivam da seleção curada, nunca do Markdown."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf

RAIZ = Path(__file__).resolve().parent.parent
FONTES = RAIZ / "fontes_externas"
SAIDA = RAIZ / "documentos_processados" / "externas"
CATALOGO = SAIDA / "catalogo_externo.json"

# Núcleo jurídico-territorial e metodológico priorizado para busca por IAs e D16
ALVOS = [
    ("lc-39-2006", "legislacao/lc-39-2006-plano-diretor-vigente.pdf", "LC 39/2006 — Plano Diretor de São Roque (vigente)"),
    ("lc-40-2006", "legislacao/lc-40-2006-uso-ocupacao-solo-vigente.pdf", "LC 40/2006 — Uso e Ocupação do Solo de São Roque (vigente)"),
    ("lc-41-2006", "legislacao/lc-41-2006-codigo-obras-vigente.pdf", "LC 41/2006 — Código de Obras de São Roque"),
    ("lc-65-2008", "legislacao/lc-65-2008-modifica-zoneamento-lc-40-vigente.pdf", "LC 65/2008 — Modifica zoneamento da LC 40/2006"),
    ("lc-66-2012", "legislacao/lc-66-2012-cria-zucaer-vigente.pdf", "LC 66/2012 — Altera LC 39/40 (ZUCAer)"),
    ("lc-102-2020", "legislacao/lc-102-2020-altera-art-58-lc-39-vigente.pdf", "LC 102/2020 — Altera art. 58 da LC 39/2006"),
    ("lc-103-2020", "legislacao/lc-103-2020-plano-diretor-ambiental.pdf", "LC 103/2020 — Plano Diretor Ambiental de São Roque"),
    ("lei-2499-1999", "legislacao/lei-2499-1999-parque.pdf", "Lei 2.499/1999 — Cria o PNMSR Mata da Câmara"),
    ("lei-5053-2019", "legislacao/lei-5053-2019-conselho-gestor.pdf", "Lei 5.053/2019 — Conselho Gestor do PNMSR"),
    ("lei-9866-1997", "legislacao/lei-estadual-9866-1997-apm-mananciais.pdf", "Lei Estadual 9.866/1997 — APM/Mananciais"),
    ("lei-11579-2003", "legislacao/lei-estadual-11579-2003-criacao-apa-itupararanga.pdf", "Lei Estadual 11.579/2003 — APA Itupararanga"),
    ("lei-11428-2006", "legislacao/lei-federal-11428-2006-mata-atlantica.pdf", "Lei Federal 11.428/2006 — Bioma Mata Atlântica"),
    ("lei-12651-2012", "legislacao/lei-federal-12651-2012-codigo-florestal.pdf", "Lei Federal 12.651/2012 — Código Florestal"),
    ("conama-303-2002", "legislacao/resolucao-conama-303-2002.pdf", "Resolução CONAMA 303/2002 — APPs"),
    ("conama-428-2010", "legislacao/resolucao-conama-428-redacao-508-2025.pdf", "Resolução CONAMA 428/2010 (redação 508/2025)"),
    ("cetesb-017-2026", "d25/resolucao-cetesb-017-2026-p.pdf", "Resolução CETESB 017/2026/P — Adequação à LGLA"),
    ("pda-2019", "pda-2019/pda-2019-texto-integral.pdf", "PDA 2019 — Plano Diretor Ambiental (Relatório Final)"),
    ("pm-apa-itupararanga", "referenciais/plano-de-manejo-oficial-apa-itupararanga-fundacao-florestal.pdf", "Plano de Manejo da APA Itupararanga"),
    ("roteiro-sp-2022", "referenciais/roteiro-metodologico-sp-2022-planos-de-manejo-ucs.pdf", "Roteiro Metodológico SP 2022 — Planos de Manejo"),
]


VERSAO = 2
# Somente os diplomas da seleção. Os três estudos têm metadados para consulta local.
PUBLICAVEIS = {i for i, rel, _ in ALVOS if rel.startswith(("legislacao/", "d25/"))}
MARCADOR = re.compile(r"^\[\[p\.(\d+)\]\]$", re.M)


def gravar(destino, texto):
    with TemporaryDirectory(dir=destino.parent) as pasta:
        tmp = Path(pasta) / destino.name
        tmp.write_text(texto, encoding="utf-8", newline="\n")
        tmp.replace(destino)


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def ler_catalogo():
    return json.loads(CATALOGO.read_text("utf-8"))["documentos"]


def metadados(alvo):
    slug, rel, titulo = alvo
    pdf = FONTES / rel
    with pymupdf.open(pdf) as doc:
        n = doc.page_count
    return dict(id=slug, titulo=titulo, fonte=f"fontes_externas/{rel}", arquivo=rel,
                paginas=n, sha256=sha256(pdf), versao=VERSAO,
                markdown=f"documentos_processados/externas/{slug}.md")


def cabecalho(d):
    linhas = ["---", f"id: {d['id']}", 'titulo: ' + json.dumps(d["titulo"], ensure_ascii=False)]
    linhas.extend(f"{k}: {d[k]}" for k in ("fonte", "sha256", "paginas", "metodo", "versao"))
    return "\n".join([*linhas, "---", "", ""])


def conferir(meta, registro):
    slug = meta["id"]
    if (any(registro.get(k) != v for k, v in meta.items())
            or registro.get("metodo") not in ("nativo_pymupdf", "ocr_winrt_ptbr", "misto")):
        raise ValueError(f"{slug}: edição, caminho, método ou páginas do PDF divergentes")
    md = RAIZ / meta["markdown"]
    if sha256(md) != registro.get("sha256_md"):
        raise ValueError(f"{slug}: SHA-256 do Markdown divergente")
    texto = md.read_text("utf-8")
    frente = cabecalho(registro)
    if not texto.startswith(frente):
        raise ValueError(f"{slug}: cabeçalho divergente")
    partes = MARCADOR.split(texto[len(frente):])
    if partes[0] or partes[1::2] != [str(i) for i in range(1, meta["paginas"] + 1)]:
        raise ValueError(f"{slug}: marcadores ausentes, repetidos ou fora de ordem")
    paginas = {i: t.strip() for i, t in enumerate(partes[2::2], 1)}
    vazias = [p for p, t in paginas.items() if not t]
    permitidas = {"lc-39-2006": [43], "roteiro-sp-2022": [2, 93]}
    if vazias != permitidas.get(slug, []):
        raise ValueError(f"{slug}: rever páginas sem texto {vazias}")
    return paginas


def validar_catalogo():
    catalogo = ler_catalogo()
    if set(catalogo) != {a[0] for a in ALVOS}:
        raise ValueError("Catálogo externo incompleto. Execute 10_indexar_externas.py")
    manifesto = json.loads((FONTES / "MANIFESTO.json").read_text("utf-8"))
    hashes = {d["arquivo"]: d["sha256_12"] for d in manifesto["arquivos"]}
    textos = {}
    for alvo in ALVOS:
        meta = metadados(alvo)
        if hashes.get(meta["arquivo"]) != meta["sha256"][:12]:
            raise ValueError(f"{meta['id']}: PDF divergente do manifesto")
        textos[meta["id"]] = conferir(meta, catalogo[meta["id"]])
    return catalogo, textos


def preparar_pack(instrumentos, normas):
    catalogo, textos = validar_catalogo()
    # Comparar ao objeto do índice Git também impede que alterações locais do PDF vazem.
    git = ["git", "-C", str(RAIZ)]
    saida = subprocess.check_output([*git, "ls-files", "--stage", "-z", "--", "fontes_externas"])
    rastreados = {}
    for linha in saida.decode("utf-8").split("\0"):
        if linha:
            dados, nome = linha.split("\t", 1)
            modo, oid, estagio = dados.split()
            if estagio == "0" and modo.startswith("100"):
                rastreados[nome] = oid
    docs, fontes = {}, {}
    for slug, rel, _ in ALVOS:
        d = catalogo[slug]
        docs[slug] = {k: d[k] for k in ("titulo", "arquivo", "paginas", "sha256", "metodo")}
        if slug not in PUBLICAVEIS or d["fonte"] not in rastreados or rel.startswith("apoio-za/"):
            continue
        atual = subprocess.check_output([*git, "hash-object", "--no-filters", d["fonte"]], text=True).strip()
        if atual != rastreados[d["fonte"]]:
            raise ValueError(f"{slug}: PDF difere do arquivo rastreado")
        fontes[slug] = {**docs[slug], "paginas": textos[slug]}
    itens = validar_instrumentos(instrumentos, normas, textos)
    for item in itens:
        for ref in item["evidencias"]:
            if ref["documento"] not in fontes:
                ref.pop("trecho", None)
    return docs, fontes, itens


def validar_instrumentos(instrumentos, normas, textos):
    """Conferir cada âncora na edição exata e separar referências de texto público."""
    indice = {n["id"]: n for n in normas}
    por_fonte = {f"fontes_externas/{rel}": slug for slug, rel, _ in ALVOS}
    aguas = json.loads((RAIZ / "territorio/fontes-aguas.json").read_text("utf-8"))
    apoios = {f"fontes_externas/{a['arquivo']}": a for a in aguas["arquivos"]
              if a["id"] in ("elo51", "lom279")}
    publicos = []
    for it in instrumentos:
        iid = it["id"]
        norma = indice[it["norma_id"]]
        principal = it["fonte_externa"]
        if (norma.get("uso") in {"historico", "referencial"}
                or norma["tipo"] in {"projeto-de-lei", "referencial"}):
            raise ValueError(f"{iid}: fonte histórica ou referencial")
        if norma["id"] == "lei-organica-sao-roque-1801-1990":
            if principal not in apoios:
                raise ValueError(f"{iid}: conferir edição da Lei Orgânica")
        elif principal != norma["fonte_externa"].split()[0]:
            raise ValueError(f"{iid}: fonte diverge da norma")
        refs = it["evidencias"]
        if principal.startswith("https://"):
            if refs or not re.fullmatch(r"https://[^\s]+", principal):
                raise ValueError(f"{iid}: URL sem paginação deve citar só artigos")
        elif not refs or "fonte_externa" in refs[0]:
            raise ValueError(f"{iid}: falta âncora da fonte principal")
        item = {k: v for k, v in it.items() if k not in ("evidencias", "fonte_externa")}
        item["fonte_externa"] = apoios[principal]["origem"] if principal in apoios else principal
        item["evidencias"] = []
        for ref in refs:
            arq = ref.get("fonte_externa", principal)
            pagina, trecho = ref["pagina_pdf"], ref["trecho"]
            slug = por_fonte.get(arq)
            if type(pagina) is not int or pagina < 1 or not trecho.strip():
                raise ValueError(f"{iid}: página ou trecho inválido")
            if arq in apoios:
                apoio = apoios[arq]
                if sha256(RAIZ / arq) != apoio["sha256"] or pagina > apoio["paginas"]:
                    raise ValueError(f"{iid}: rever apoio {arq}")
                with pymupdf.open(RAIZ / arq) as pdf:
                    texto = pdf[pagina - 1].get_text("text")
                # Nenhuma transcrição, caminho local ou acesso ao apoio pela IA.
                item["evidencias"].append(dict(pagina_pdf=pagina, documento=apoio["id"],
                                               origem=apoio["origem"]))
            elif slug:
                texto = textos[slug].get(pagina, "")
                evidencia = dict(pagina_pdf=pagina, documento=slug, trecho=trecho)
                if "continuacao_artigo" in ref:
                    art = ref["continuacao_artigo"]
                    anterior = textos[slug].get(pagina - 1, "")
                    inicios = re.findall(r"(?m)^\s*Art\.\s*(\d+)", anterior)
                    if not inicios or inicios[-1] != str(art):
                        raise ValueError(f"{iid}: rever continuação do art. {art} na p. {pagina}")
                    evidencia["continuacao_artigo"] = art
                item["evidencias"].append(evidencia)
            else:
                raise ValueError(f"{iid}: fonte sem procedência {arq}")
            if trecho not in " ".join(texto.split()):
                raise ValueError(f"{iid}: trecho ausente em {arq} [[p.{pagina}]] — {trecho}")
        publicos.append(item)
    return publicos
