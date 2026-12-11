# -*- coding: utf-8 -*-
"""Converte os PDFs de documentos_iniciais para o formato fiel para IA.

Saídas em documentos_processados/: markdown/, tabelas/, mapas/, placas/,
catalogo.json. Conteúdo verbatim: o conversor nunca resume nem corrige texto.
Uso:  python ferramentas/02_converter.py [--force] [--apenas SUBSTR]
"""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

import pymupdf
import pymupdf4llm
import pdfplumber
import yaml

RAIZ = Path(__file__).resolve().parent.parent
ORIGEM = RAIZ / "documentos_iniciais"
DESTINO = RAIZ / "documentos_processados"
D_MD, D_TAB, D_MAP, D_PLA = (DESTINO / n for n in ("markdown", "tabelas", "mapas", "placas"))
for d in (D_MD, D_TAB, D_MAP, D_PLA):
    d.mkdir(parents=True, exist_ok=True)

PREFIXO_COMUM = "diagnostico-ambiental-e-plano-de-manejo-do-pnmsrmc"
LIM_CHARS_PAG = 60


def slugify(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return t


def slug_do_pdf(pdf: Path) -> str:
    s = slugify(pdf.stem)
    if s.startswith(PREFIXO_COMUM):
        s = s[len(PREFIXO_COMUM):].lstrip("-")
    return s or "documento"


def codigo_anexo(nome: str) -> str:
    base = nome.rsplit(".", 1)[0]
    m = re.search(r"anexo\s+([0-9IVXivx][0-9IVXivx.\-]*|[A-Za-z]\b)", base)
    if m:
        return m.group(1).strip(".-")
    m = re.search(r"zoneamento[^\-.]*(?:\s*-\s*b)?", base, re.I)
    return (m.group(0).strip() if m else "") or "relatorio-tecnico"


def classificar(doc: pymupdf.Document) -> str:
    n = len(doc)
    com_texto = 0
    imagens = 0
    area = 0.0
    for pg in doc:
        if len(pg.get_text("text").strip()) >= LIM_CHARS_PAG:
            com_texto += 1
        imagens += len(pg.get_images(full=False))
        area = max(area, pg.rect.width * pg.rect.height)
    frac = com_texto / max(n, 1)
    if n == 1:
        # página única grande e/ou blocos de imagem = prancha cartográfica
        if imagens >= 3 or area > 1200 * 900:
            return "mapa"
        return "digitalizado" if frac < 0.05 else "nativo_imagens"
    if frac < 0.1 and imagens >= n:
        return "digitalizado"
    if frac < 0.5:
        return "misto"
    if imagens > n * 3:
        return "nativo_imagens"
    return "nativo"


LIDERANCA = re.compile(r"[.\u2026]{6,}")


def limpar_sumario_pontilhado(md: str) -> str:
    """Reconstrói linhas de sumário impresso (pontilhados) que viraram
    pseudo-tabelas no markdown. Converte |titulo.......|12| -> '- titulo — p. 12'."""
    linhas = md.splitlines()
    saida = []
    i = 0
    while i < len(linhas):
        ln = linhas[i]
        m = re.match(r"^\s*\|(.+?)\|[\s< br]*(\d{1,3})\s*\|?\s*$", ln)
        if m and LIDERANCA.search(m.group(1)):
            titulo = LIDERANCA.sub(" ", m.group(1)).replace("<br>", " ").strip(" .…")
            saida.append(f"- {titulo} — p. {m.group(2)}")
            i += 1
            # remove separador |---| logo abaixo
            if i < len(linhas) and re.match(r"^\s*\|[-\s|:]+\|\s*$", linhas[i]):
                i += 1
            continue
        saida.append(ln)
        i += 1
    return "\n".join(saida)


def tabelas_da_pagina(pdfp: pdfplumber.PDF, n0: int) -> list[dict]:
    """Extrai tabelas verbatim da página (0-based) de um PDF já aberto.
    Descarta 'tabelas' vazias (grades de linhas sem conteúdo de texto)."""
    res = []
    try:
        for k, tab in enumerate(pdfp.pages[n0].extract_tables() or [], 1):
            nao_vazias = [linha for linha in tab if sum(1 for c in linha if c and str(c).strip()) >= 2]
            if len(tab) >= 2 and len(tab[0]) >= 2 and len(nao_vazias) >= 2:
                res.append({"idx": k, "linhas": tab})
    except Exception as e:  # noqa: BLE001
        print(f"    AVISO pdfplumber p.{n0+1}: {e}", file=sys.stderr)
    return res


def csv_de_tabela(slug: str, pagina: int, idx: int | str, tab: list) -> Path:
    import csv
    cam = D_TAB / f"{slug}__p{pagina}__t{idx}.csv"
    with cam.open("w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows([("" if c is None else str(c).replace("\n", " ")) for c in linha] for linha in tab)
    return cam


def render_pagina(pg: pymupdf.Page, cam: Path, dpi: int) -> Path:
    pix = pg.get_pixmap(dpi=dpi)
    if pix.width * pix.height > 80_000_000:  # guarda-chuva p/ memória
        pix = pg.get_pixmap(dpi=max(72, dpi // 2))
    pix.save(cam)
    return cam


def incluir_tabelas_raster(doc, slug, assinatura, chunks, saidas):
    fonte = RAIZ / "territorio" / "tabelas-raster" / f"{slug}.yaml"
    if not fonte.exists():
        return
    config = yaml.safe_load(fonte.read_text(encoding="utf-8"))
    if config["sha256"] != assinatura:
        raise ValueError(f"{slug}: conferir tabelas raster na nova edição")
    for pagina, tab in config["paginas"].items():
        trecho = chunks[pagina - 1]
        marca = f"**{tab['legenda']}**"
        meta = trecho["metadata"]
        if meta.get("page_number", meta.get("page")) != pagina or trecho["text"].count(marca) != 1:
            raise ValueError(f"{slug} p.{pagina}: legenda da tabela não localizada")
        imagens = (doc.extract_image(x[0]) for x in doc[pagina - 1].get_images())
        original = next((i for i in imagens if hashlib.sha256(i["image"]).hexdigest() == tab["imagem_sha256"]), None)
        if original is None:
            raise ValueError(f"{slug} p.{pagina}: imagem da tabela não confere")
        linhas = [linha.split("|") for linha in tab["celulas"].splitlines()]
        colunas = len(linhas[0])
        if any(len(linha) != colunas for linha in linhas):
            raise ValueError(f"{slug} p.{pagina}: linhas com larguras diferentes")
        # Sufixo distinto das tabelas extraídas por pdfplumber na mesma página.
        csv = csv_de_tabela(slug, pagina, "r1", linhas)
        img = csv.with_suffix("." + original["ext"])
        img.write_bytes(original["image"])
        saidas["tabelas"].append(f"tabelas/{csv.name}")
        saidas.setdefault("imagens_tabelas", []).append(f"tabelas/{img.name}")
        tabela = ["| " + " | ".join(linha) + " |" for linha in linhas]
        tabela.insert(1, "| " + " | ".join(["---"] * colunas) + " |")
        bloco = f"<!-- tabela-raster: {img.name} -->\n" + "\n".join(tabela)
        trecho["text"] = trecho["text"].replace(marca, bloco + "\n\n" + marca)


def indice_do_toc(toc: list) -> str:
    if not toc:
        return ""
    linhas = ["## Índice (bookmarks do PDF)", ""]
    for lvl, titulo, pag in toc:
        linhas.append(f"{'  ' * (lvl - 1)}- {titulo} — [[p.{pag}]]")
    return "\n".join(linhas) + "\n\n"


def converter(pdf: Path, force: bool) -> dict | None:
    slug = slug_do_pdf(pdf)
    md_path = D_MD / f"{slug}.md"
    if md_path.exists() and not force:
        print(f"  [existe] {slug}")
        return None

    doc = pymupdf.open(pdf)
    n_pag = len(doc)
    tipo = classificar(doc)
    toc = doc.get_toc(simple=True)
    assinatura = hashlib.sha256(pdf.read_bytes()).hexdigest()
    sha12 = assinatura[:12]
    codigo = codigo_anexo(pdf.name)
    saidas = {"markdown": f"markdown/{slug}.md", "tabelas": [], "mapas": [], "placas": []}
    avisos = []

    # ---- conteúdo ----
    partes = [indice_do_toc(toc)]
    anots = []
    if tipo in ("mapa", "digitalizado", "misto"):
        # pranchas/raster: renderização integral + texto bruto só quando íntegro
        pasta_img = D_MAP if tipo in ("mapa", "digitalizado") else D_PLA
        dpi = 200 if tipo in ("mapa", "digitalizado") else 120
        grupo_img = "mapas" if tipo in ("mapa", "digitalizado") else "placas"
        corrupto = False
        with pdfplumber.open(pdf) as pdfp:
            for i, pg in enumerate(doc):
                cam = pasta_img / f"{slug}__p{i+1}.png"
                render_pagina(pg, cam, dpi)
                saidas[grupo_img].append(f"{pasta_img.name}/{cam.name}")
                if tipo in ("mapa", "digitalizado"):
                    for t in tabelas_da_pagina(pdfp, i):
                        camt = csv_de_tabela(slug, i + 1, t["idx"], t["linhas"])
                        saidas["tabelas"].append(f"tabelas/{camt.name}")
                        anots.append(f"<!-- csv p.{i+1} (legenda/tabela do mapa): tabelas/{camt.name} "
                                     f"({len(t['linhas'])}x{len(t['linhas'][0])}) -->")
        trocas = []
        for i in range(n_pag):
            t = doc[i].get_text("text").strip()
            if not t:
                continue
            if "(cid:" in t or "\ufffd" in t:
                corrupto = True
                continue
            trocas.append(f"[[p.{i+1}]]\n\n{t}")
        if trocas:
            partes.append("## Texto\n\n" + "\n\n".join(trocas) + "\n")
        if tipo == "digitalizado":
            avisos.append("sem_camada_texto: conteúdo é imagem; legenda/valores legíveis apenas na PNG ou via OCR pt-BR")
        elif tipo == "mapa":
            avisos.append("ordem_do_texto segue a ordem interna do PDF: grades/coordenadas podem preceder a legenda")
        if corrupto:
            avisos.append("camada_de_texto_corrompida (códigos CID): páginas afetadas ficam apenas como imagem")
    else:
        chunks = pymupdf4llm.to_markdown(pdf, page_chunks=True, show_progress=False)
        incluir_tabelas_raster(doc, slug, assinatura, chunks, saidas)
        md = "\n\n".join(
            f"[[p.{c.get('metadata', {}).get('page', i + 1)}]]\n\n{c['text']}"
            for i, c in enumerate(chunks)
        )
        md = limpar_sumario_pontilhado(md)
        partes.append(f"## Conteúdo\n\n{md}\n")

        # tabelas verbatim -> CSV + anotação; pranchas PNG p/ páginas pobres em texto
        with pdfplumber.open(pdf) as pdfp:
            for i, pg in enumerate(doc):
                pagina = i + 1
                for t in tabelas_da_pagina(pdfp, i):
                    cam = csv_de_tabela(slug, pagina, t["idx"], t["linhas"])
                    saidas["tabelas"].append(f"tabelas/{cam.name}")
                    anots.append(f"<!-- csv p.{pagina}: tabelas/{cam.name} ({len(t['linhas'])}x{len(t['linhas'][0])}) -->")
                if (len(pg.get_text("text").strip()) < 300 or n_pag == 1) and pg.get_images(full=False):
                    cam = D_PLA / f"{slug}__p{pagina}.png"
                    render_pagina(pg, cam, 120)
                    saidas["placas"].append(f"placas/{cam.name}")

    doc.close()

    # ---- frontmatter ----
    meta = {
        "titulo": pdf.stem.split(" - ", 1)[-1].strip(),
        "codigo_anexo": codigo,
        "arquivo_origem": f"documentos_iniciais/{pdf.name}",
        "sha256_12": sha12,
        "paginas": n_pag,
        "tipo": tipo,
        "metodo": "texto-nativo" if tipo in ("nativo", "nativo_imagens") else "imagem-raster",
        "extraido_em": date.today().isoformat(),
        "ferramentas": f"pymupdf {pymupdf.__version__}; pymupdf4llm {pymupdf4llm.__version__}; pdfplumber 0.11",
    }
    if avisos:
        meta["avisos"] = avisos
    fm = yaml.safe_dump(meta, allow_unicode=True, sort_keys=False).strip()
    md_final = f"---\n{fm}\n---\n\n" + "\n\n".join(p for p in partes if p.strip())
    if anots:
        md_final += "\n\n" + "\n".join(anots) + "\n"
    md_path.write_text(md_final, encoding="utf-8")

    return {
        "slug": slug, "codigo_anexo": codigo, "tipo": tipo, "paginas": n_pag,
        "sha256_12": sha12, "arquivo_origem": f"documentos_iniciais/{pdf.name}",
        "saidas": saidas, "avisos": avisos,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--apenas", default="")
    args = ap.parse_args()

    cat_path = DESTINO / "catalogo.json"
    catalogo = json.loads(cat_path.read_text(encoding="utf-8"))["documentos"] if cat_path.exists() else {}

    pdfs = sorted(p for p in ORIGEM.glob("*.pdf") if args.apenas.lower() in p.name.lower())
    if not pdfs:
        print("nenhum PDF encontrado", file=sys.stderr)
        sys.exit(1)

    houve_erro = False
    for pdf in pdfs:
        slug = slug_do_pdf(pdf)
        print(f"-> {slug} ({pdf.stat().st_size // 1024} KB)")
        try:
            r = converter(pdf, args.force)
        except Exception as e:  # noqa: BLE001
            houve_erro = True
            print(f"  ERRO {slug}: {e}", file=sys.stderr)
            if catalogo.get(slug, {}).get("status") != "convertido":
                catalogo[slug] = {"slug": slug, "status": "ERRO", "erro": str(e),
                                  "arquivo_origem": f"documentos_iniciais/{pdf.name}"}
            continue
        if r:
            r["status"] = "convertido"
            catalogo[slug] = r
            print(f"  ok: tipo={r['tipo']} pag={r['paginas']} "
                  f"csv={len(r['saidas']['tabelas'])} mapas={len(r['saidas']['mapas'])} placas={len(r['saidas']['placas'])}")

    cat_path.write_text(json.dumps({
        "gerado_em": date.today().isoformat(),
        "fonte": "documentos_iniciais/*.pdf",
        "formato": "ver docs/formato-de-conversao.md",
        "documentos": dict(sorted(catalogo.items())),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"catalogo: {cat_path}")
    if houve_erro:
        sys.exit(1)


if __name__ == "__main__":
    main()
