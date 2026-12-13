# -*- coding: utf-8 -*-
"""Prepara os dados do GIS móvel (publico/).

Para cada documento cartográfico do acervo:
  1. Georreferência: lê /VP → /Measure → /GPTS por página e usa a grade UTM
     impressa para o ajuste das cartas que a contêm (D10).
  2. Metadados: escala, projeção/datum/fuso, responsável técnico, desenho -
     expressos no texto das cartas.
  3. Legenda: linhas textuais da página (exclui coordenadas numéricas) + CSVs.
  4. Imagem leve: WebP <= 2048px derivada do PNG 200 dpi já convertido.
Saída: publico/mapas/*.webp e publico/dados/camadas.json
"""
import json
import re
from datetime import date
from hashlib import sha256
from itertools import combinations
from math import isfinite
from pathlib import Path

import pymupdf
import pdfplumber
import yaml
from pdfminer.pdftypes import dict_value, list_value
from PIL import Image
from pyproj import Transformer

from cartas_pda import gerar_cartas_pda

RAIZ = Path(__file__).resolve().parent.parent
PROC = RAIZ / "documentos_processados"
PUBLICO = RAIZ / "publico"
D_MAPAS = PUBLICO / "mapas"
D_DADOS = PUBLICO / "dados"
D_FONTES = PUBLICO / "fontes"   # cópia das fontes citadas (site autossuficiente)
D_MAPAS.mkdir(parents=True, exist_ok=True)
D_DADOS.mkdir(parents=True, exist_ok=True)

PREFIXO_DOC = "fontes/"

MAX_LADO = 2048

# UTM 23S SIRGAS2000 (datum impresso nas cartas) -> geográfico
T23S = Transformer.from_crs("EPSG:31983", "EPSG:4326", always_xy=True)
TOL_GRADE_M = 30.0  # consenso do ajuste da grade impressa


def linha_consenso(pontos, tol=TOL_GRADE_M):
    """Reta v = a*x + b pelo par de maior consenso (separa rótulos do quadro
    dos rótulos de mapas-insert), depois mínimos quadrados nos inliers."""
    melhor = None
    for (x1, v1), (x2, v2) in combinations(pontos, 2):
        if abs(x2 - x1) < 1e-6:
            continue
        a = (v2 - v1) / (x2 - x1)
        b = v1 - a * x1
        inliers = [(x, v) for x, v in pontos if abs(a * x + b - v) <= tol]
        if melhor is None or len(inliers) > len(melhor[2]):
            melhor = (a, b, inliers)
    a, b, inliers = melhor
    n = len(inliers)
    sx = sum(p[0] for p in inliers); sv = sum(p[1] for p in inliers)
    sxx = sum(p[0] ** 2 for p in inliers); sxv = sum(p[0] * p[1] for p in inliers)
    den = n * sxx - sx * sx
    a = (n * sxv - sx * sv) / den
    b = (sv - a * sx) / n
    res = max(abs(a * x + b - v) for x, v in inliers)
    return a, b, inliers, res


def georef_grade(pdf: Path):
    """Georreferência pelos RÓTULOS da grade UTM impressa na própria carta
    (texto da página 1 com posição). Muito mais confiável que o GPTS, que
    nestas exportações é carimbo do gabarito e não o extent real.
    Retorna {latlon, ajuste, px_para_utm} ou None."""
    doc = pymupdf.open(pdf)
    page = doc[0]
    escala = 200 / 72.0
    larg_px = page.rect.width * escala
    alt_px = page.rect.height * escala
    words = page.get_text("words")
    doc.close()
    cand_e, cand_n = [], []
    for x0, y0, x1, y1, w, *_ in words:
        xc, yc = (x0 + x1) / 2 * escala, (y0 + y1) / 2 * escala
        if re.fullmatch(r"28[3-6]\d{3}", w):
            cand_e.append((xc, int(w)))
        elif re.fullmatch(r"739[3-8]\d{3}", w):
            cand_n.append((yc, int(w)))
    if len(cand_e) < 2 or len(cand_n) < 2:
        return None
    ae, be, in_e, res_e = linha_consenso(cand_e)
    an, bn, in_n, res_n = linha_consenso(cand_n)
    cantos = [(be, bn), (ae * larg_px + be, bn), (be, an * alt_px + bn),
              (ae * larg_px + be, an * alt_px + bn)]
    lats, lons = [], []
    for e, n in cantos:
        lon, lat = T23S.transform(e, n)
        lats.append(lat); lons.append(lon)
    return {
        "latlon": {"sul": round(min(lats), 6), "norte": round(max(lats), 6),
                   "oeste": round(min(lons), 6), "leste": round(max(lons), 6)},
        "ajuste": {"rotulos_E": f"{len(in_e)}/{len(cand_e)}", "rotulos_N": f"{len(in_n)}/{len(cand_n)}",
                   "residuo_E_m": round(res_e, 2), "residuo_N_m": round(res_n, 2)},
        "px_para_utm": {"aE": ae, "bE": be, "aN": an, "bN": bn,
                        "dpi": 200, "pag_px": [round(larg_px), round(alt_px)]},
    }

# nomes curatos de exibição (curtos e específicos); fallback heurístico abaixo
NOMES_CURADOS = {
    "anexo-3-3-5-1planialtimetrico-e-rede-de-drenagem": "Planialtimétrico + drenagem",
    "anexo-3-3-5-2area-de-preservacao-permanente": "APP",
    "anexo-3-3-6-1mapa-altimetrico-do-parque-natural-municipal-de-sao-roque": "Altimétrico",
    "anexo-3-3-6-2mapa-declividade-do-parque-natural-municipal-de-sao-roque": "Declividade",
    "anexo-3-3-7-1mapa-pedologico-do-parque-natural-municipal-de-sao-roque": "Pedológico",
    "anexo-4-1-3-2-1-mapa-de-distribuicao-sistematica-das-parcelas-fitossociologicas": "Parcelas fitossociológicas",
    "anexo-5-4-1-1-classificacao-de-uso-e-ocupacao-do-solo-no-interior-do-pnmsr": "Uso do solo · interior",
    "anexo-5-4-1-2-classificacao-de-uso-e-ocupacao-do-solo-vinculada-as-areas-de-preservacao-permanente-do-pnmsr": "Uso do solo · APP",
    "anexo-5-4-3-1-classificacao-de-uso-e-ocupacao-do-solo-no-entorno-ate-500-metros-do-pnmsr-referente-ao-ano-de-2021": "Uso do solo · entorno 500 m",
    "anexo-6-5-1-propriedades-vizinhas-ao-pnmsr": "Propriedades vizinhas",
    "anexo-iii": "Pranchas · zona de amortecimento",
    "zoneamento-do-pnmsr": "Zoneamento do parque",
    "zoneamento-do-pnmsr-b": "Zoneamento do parque (B)",
}


def nome_curto(slug: str, titulo: str) -> str:
    if slug in NOMES_CURADOS:
        return NOMES_CURADOS[slug]
    t = re.sub(r"^(mapas?|anexo[\s\d.ivx.\-]*)\s*", "", titulo, flags=re.I).strip()
    t = re.sub(r"\s+", " ", t)
    return (t[:34].rsplit(" ", 1)[0] + "…") if len(t) > 34 else t


def extrair_gpts(pagina) -> dict | str | None:
    """Seleciona a menor extensão local nos viewports da própria página."""
    candidatos = []
    tem_gpts = False
    for viewport in list_value(pagina.page_obj.attrs.get("VP", [])):
        medida = dict_value(dict_value(viewport).get("Measure", {}))
        if "GPTS" not in medida:
            continue
        tem_gpts = True
        try:
            vals = [float(v) for v in list_value(medida["GPTS"])]
        except (TypeError, ValueError):
            continue
        if len(vals) < 8 or len(vals) % 2 or not all(map(isfinite, vals)):
            continue
        lats = vals[0::2]
        lons = vals[1::2]
        candidatos.append({"sul": min(lats), "norte": max(lats),
                           "oeste": min(lons), "leste": max(lons)})
    validos = [c for c in candidatos
               if -90 <= c["sul"] < c["norte"] <= 90 and -180 <= c["oeste"] < c["leste"] <= 180
               and c["norte"] - c["sul"] < 2 and c["leste"] - c["oeste"] < 2]
    if not validos:
        return "inconsistente" if tem_gpts else None
    melhor = min(validos, key=lambda c: (c["norte"] - c["sul"]) * (c["leste"] - c["oeste"]))
    return melhor


def metadados_do_texto(texto: str) -> dict:
    md = {}
    m = re.search(r"Escala:\s*([^\n|]+)", texto)
    if m:
        md["escala"] = m.group(1).strip()
    m = re.search(r"Proje[çc][ãa]o:\s*([^\n|]+)", texto)
    if m:
        md["projecao"] = m.group(1).strip()
    m = re.search(r"Datum:\s*([^\n|]+)", texto)
    if m:
        md["datum"] = m.group(1).strip()
    m = re.search(r"Fuso:\s*([^\n|]+)", texto)
    if m:
        md["fuso"] = m.group(1).strip()
    m = re.search(r"Respons[áa]vel T[ée]cnico:\s*([^\n|]+)", texto)
    if m:
        md["responsavel_tecnico"] = m.group(1).strip()
    m = re.search(r"Desenho T[ée]cnico:\s*([^\n|]+)", texto)
    if m:
        md["desenho_tecnico"] = m.group(1).strip()
    return md


def legenda_do_texto(texto: str) -> list[str]:
    """Linhas com conteúdo textual (descarta coordenadas e números soltos)."""
    linhas = []
    for ln in texto.splitlines():
        t = ln.strip()
        if len(t) >= 4 and sum(c.isalpha() for c in t) >= 4 and not re.fullmatch(r"[\d.,\s\-]+", t):
            linhas.append(t)
    return linhas


def webp_de(origem: Path, destino: Path) -> int:
    img = Image.open(origem)
    if max(img.size) > MAX_LADO:
        fator = MAX_LADO / max(img.size)
        img = img.resize((round(img.width * fator), round(img.height * fator)), Image.LANCZOS)
    img.save(destino, "WEBP", quality=80, method=6)
    return destino.stat().st_size


def anexo_ilustrado(c):
    slug = c["slug"]
    pdf = RAIZ / c["arquivo_origem"]
    leitura = yaml.safe_load((RAIZ / "territorio" / f"{slug}.yaml").read_text(encoding="utf-8"))
    if sha256(pdf.read_bytes()).hexdigest() != leitura["sha256"]:
        raise ValueError(f"{slug}: conferir legendas e recortes contra a nova edição do PDF")
    md = c["saidas"]["markdown"]
    (D_FONTES / md).parent.mkdir(parents=True, exist_ok=True)
    (D_FONTES / md).write_bytes((PROC / md).read_bytes())
    pranchas = []
    with pdfplumber.open(pdf) as doc:
        for rel in c["saidas"]["placas"]:
            stem = Path(rel).stem
            marca = re.fullmatch(re.escape(slug) + r"__p([1-9]\d*)", stem)
            if not marca:
                raise ValueError(f"Prancha sem página identificável: {rel}")
            numero = int(marca[1])
            info = leitura["paginas"][numero]
            webp = f"mapas/{stem}.webp"
            webp_de(PROC / rel, PUBLICO / webp)
            gpts = extrair_gpts(doc.pages[numero - 1])
            prancha = {"pagina": numero, "imagem": webp, "titulo": info["titulo"],
                       "gpts": "presente" if isinstance(gpts, dict) else (gpts or "ausente")}
            for campo in ("descricao", "nota", "situacao"):
                if campo in info:
                    prancha[campo] = info[campo]
            prancha["legendas"] = []
            with Image.open(PROC / rel) as img:
                for i, legenda in enumerate(info.get("legendas", []), 1):
                    parte = {"titulo": legenda["titulo"], "linhas": legenda["linhas"]}
                    if "caixa" in legenda:
                        x0, y0, x1, y1 = legenda["caixa"]
                        caixa = tuple(round(v) for v in (x0*img.width, y0*img.height,
                                                         x1*img.width, y1*img.height))
                        recorte = f"mapas/{stem}__legenda{i}.webp"
                        img.crop(caixa).save(PUBLICO / recorte, "WEBP", lossless=True)
                        parte["recorte"] = recorte
                        largura_ref = legenda["largura_ref"]
                        altura_ref = (caixa[3] - caixa[1]) * largura_ref / (caixa[2] - caixa[0])
                        centros = legenda["centros"]
                        if len(centros) != len(parte["linhas"]) or any(
                            not (26 <= x <= largura_ref - 26 and 16 <= y <= altura_ref - 16)
                            for x, y in (ponto for ponto in centros if ponto is not None)
                        ):
                            raise ValueError(f"{slug} p.{numero}: conferir símbolos da legenda {i}")
                        parte.update(largura_ref=largura_ref, centros=centros)
                    prancha["legendas"].append(parte)
            pranchas.append(prancha)
        pranchas.sort(key=lambda p: p["pagina"])
        if [p["pagina"] for p in pranchas] != list(range(1, len(doc.pages) + 1)):
            raise ValueError(f"{slug}: as pranchas devem corresponder às páginas do PDF")
    return {"id": slug, "titulo": nome_curto(slug, meta_titulo(c)), "origem_md": PREFIXO_DOC + md,
            "pdf_oficial": leitura["pdf_oficial"], "pagina_prefeitura": leitura["pagina_prefeitura"],
            "motivo": "Pranchas para consulta visual. A posição dos limites no território precisa de validação.",
            "imagens": [p["imagem"] for p in pranchas], "pranchas": pranchas}


def main():
    catalogo = json.loads((PROC / "catalogo.json").read_text(encoding="utf-8"))["documentos"]
    camadas = []
    sem_georef = []
    for slug, c in sorted(catalogo.items()):
        saidas = c.get("saidas", {})
        pngs = saidas.get("mapas") or []
        if not pngs:
            continue
        pdf = RAIZ / c["arquivo_origem"]
        with pdfplumber.open(pdf) as fonte:
            gpts = extrair_gpts(fonte.pages[0])
        doc = pymupdf.open(pdf)
        texto = doc[0].get_text("text")
        doc.close()
        meta = metadados_do_texto(texto)

        csvs = sorted(saidas.get("tabelas", []))
        entrada = {
            "id": slug,
            "nome": nome_curto(slug, meta_titulo(c)),
            "titulo": meta_titulo(c),
            "imagem": f"mapas/{slug}.webp",
            "origem_md": f"{saidas.get('markdown','')}",
            "legenda": legenda_do_texto(texto),
            "csv": csvs,
            "metadados": meta,
            "georef": None,
        }
        # site autossuficiente: copia fontes citadas para publico/fontes/
        for rel in [entrada["origem_md"], *csvs]:
            if rel:
                origem = PROC / rel
                destino = D_FONTES / rel
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes(origem.read_bytes())
        entrada["origem_md"] = PREFIXO_DOC + entrada["origem_md"]
        entrada["csv"] = [PREFIXO_DOC + s for s in csvs]
        if isinstance(gpts, dict):
            grade = georef_grade(pdf)
            if grade:
                entrada["georef"] = {"metodo": "grade-utm-impressa", **grade,
                                     "gpts_bruto": {k: round(gpts[k], 6) for k in ("sul", "norte", "oeste", "leste")},
                                     "confianca": "alta"}
            else:
                entrada["georef"] = {
                    "metodo": "geopdf-gpts",
                    "latlon": {k: round(gpts[k], 6) for k in ("sul", "norte", "oeste", "leste")},
                    "confianca": "baixa",
                    "nota": "sem grade impressa legível; GPTS destas exportações é carimbo do gabarito",
                }
            png = PROC / pngs[0]
            entrada["bytes_webp"] = webp_de(png, D_MAPAS / f"{slug}.webp")
            camadas.append(entrada)
        else:
            motivo = ("GPTS embutido inconsistente (abrangência de centenas de km; "
                      "provável erro de exportação no software de origem)"
                      if gpts == "inconsistente"
                      else "sem extensão GeoPDF nem grade textual georreferenciável")
            sem_georef.append({
                "id": slug, "titulo": nome_curto(slug, meta_titulo(c)),
                "origem_md": PREFIXO_DOC + saidas.get("markdown", ""),
                "motivo": motivo,
            })

    if "anexo-iii" in catalogo:
        sem_georef.append(anexo_ilustrado(catalogo["anexo-iii"]))

    dados = {
        "gerado_em": date.today().isoformat(),
        "nota_crs": "Consulte o método de cada carta. A grade UTM impressa usa SIRGAS 2000, fuso 23S. "
                    "A carta de parcelas usa GPTS com baixa confiança. O ajuste à grade e a base OSM "
                    "servem como referências para consulta visual.",
        "camadas": camadas,
        "vetores": gerar_vetores(),
        "cartas_pda": gerar_cartas_pda(),
        "sem_georef": sem_georef,
    }
    (D_DADOS / "camadas.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(c["bytes_webp"] for c in camadas)
    print(f"camadas georreferenciadas: {len(camadas)} | vetores: {len(dados['vetores'])} | sem georef: {len(sem_georef)} | webp total: {total//1024} KB")
    for c in camadas:
        ll = c["georef"]["latlon"]
        print(f"  {c['id'][:52]:<54} N{ll['norte']:.5f} S{ll['sul']:.5f} L{ll['leste']:.5f} O{ll['oeste']:.5f}")


def meta_titulo(c: dict) -> str:
    return c.get("titulo") or c.get("codigo_anexo") or c["slug"]


# ---------- camadas vetoriais de contexto (fontes externas, D12) ----------
VETORES = [
    {
        "id": "zoneamento-vigente-lc40-2006",
        "nome": "Zoneamento vigente (LC 40/2006)",
        "titulo": "PMD 2006 homologado — Prefeitura de São Roque",
        "fonte": "fontes_externas/geodados/geojson/zoneamento-pmd2006-vigente.geojson",
        "campo_classe": "zona",
        "campo_cor": "cor",
        "procedencia": "Prefeitura de São Roque (KMZ oficial, 31 zonas; integração do hub pd2 — Registro de Fontes v1.2.0)",
    },
    {
        "id": "apa-itupararanga",
        "nome": "APA Itupararanga (estadual)",
        "titulo": "APA Itupararanga e entorno regional. O parque fica fora da APA. Lei Estadual 11.579/2003",
        "fonte": "fontes_externas/aguas/apa-itupararanga-semil.geojson",
        "campo_classe": "nome",
        "campo_cor": "cor_hex",
        "procedencia": "SEMIL, SIGAM/SIAP, feição 1910132. Distância mínima do parque de aproximadamente 4,78 km. A APA tem regime distinto de APM e APRM.",
    },
    {
        "id": "zoneamento-ambiental-pda-2019",
        "nome": "Zoneamento ambiental (PDA 2019)",
        "titulo": "PDA 2019 — Anexo 8.3.1-1 (reconstrução)",
        "fonte": "fontes_externas/geodados/geojson/zoneamento-ambiental-pda2019.geojson",
        "campo_classe": "nome_classe",
        "campo_cor": "cor_hex",
        "procedencia": "Reconstrução digital do Anexo 8.3.1-1 do PDA 2019 (hub pd2). As nove classes coincidem em 97,09% a 99,33% pela interseção sobre união com a carta do projeto de 2019. Uso exploratório. Sem certificação para lotes.",
    },
    {
        "id": "rbcv-cinturao-verde",
        "nome": "RBCV — reconstrução regional",
        "titulo": "Reserva da Biosfera do Cinturão Verde da Cidade de São Paulo",
        "fonte": "fontes_externas/geodados/geojson/rbcv-cinturao-verde.geojson",
        "campo_classe": "classe",
        "campo_cor": "cor_hex",
        "procedencia": "Reconstrução do hub pd2. Os núcleos têm 74,24% de interseção sobre união com a carta de 2019. Não medir limites por ponto. Ver relatório [[p.11]] e [[p.173]].",
    },
]


def bbox_geojson(dados: dict) -> dict | None:
    xs, ys = [], []

    def anda(c):
        if isinstance(c[0], (int, float)):
            xs.append(c[0]); ys.append(c[1])
        else:
            for cc in c:
                anda(cc)

    for f in dados.get("features", []):
        coords = (f.get("geometry") or {}).get("coordinates")
        if coords:
            anda(coords)
    if not xs:
        return None
    return {"oeste": round(min(xs), 6), "sul": round(min(ys), 6),
            "leste": round(max(xs), 6), "norte": round(max(ys), 6)}


def cores_da_legenda(dados: dict, campo_classe: str, campo_cor: str) -> list:
    pares = {}
    for f in dados.get("features", []):
        p = f.get("properties", {})
        classe = p.get(campo_classe) or p.get("classe") or p.get("nome") or "?"
        cor = p.get(campo_cor) or p.get("cor_hex") or p.get("cor")
        if isinstance(classe, str) and classe not in pares:
            pares[classe] = cor if (isinstance(cor, str) and cor.startswith("#")) else "#8b8b8b"
    return [{"cor": cor, "texto": classe} for classe, cor in sorted(pares.items())]


def gerar_vetores() -> list:
    d_vetores = PUBLICO / "dados" / "vetores"
    d_vetores.mkdir(parents=True, exist_ok=True)
    saida = []
    for v in VETORES:
        origem = RAIZ / v["fonte"]
        if not origem.exists():
            print(f"AVISO: vetor ausente: {v['fonte']}")
            continue
        dados_g = json.loads(origem.read_text(encoding="utf-8"))
        if v["id"] == "apa-itupararanga":
            feicao, = dados_g["features"]
            props = feicao["properties"]
            if props["OBJECTID"] != 1910132:
                raise ValueError("Conferir limite estadual da APA Itupararanga")
            props.update(nome=props["nomUnidade"], cor_hex="#237c86",
                         descricao="APA Itupararanga, SEMIL/SIAP. Leitura regional, sem precisão cadastral.")
        (d_vetores / f"{v['id']}.geojson").write_text(
            json.dumps(dados_g, ensure_ascii=False), encoding="utf-8")
        saida.append({
            "id": v["id"], "nome": v["nome"], "titulo": v["titulo"],
            "tipo": "vetor", "arquivo": f"dados/vetores/{v['id']}.geojson",
            "feicoes": len(dados_g.get("features", [])),
            "legenda_cores": cores_da_legenda(dados_g, v.get("campo_classe", "classe"), v.get("campo_cor", "cor_hex")),
            "metadados": {"procedência": v["procedencia"]},
        })
        saida[-1]["bbox"] = bbox_geojson(dados_g) or {"oeste": -180, "sul": -90, "leste": 180, "norte": 90}
    return saida


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cartas-pda", action="store_true", help="Atualizar só as cartas do PDA no catálogo existente")
    parser.add_argument("--vetores", action="store_true", help="Atualizar só os vetores do catálogo existente")
    args = parser.parse_args()
    if args.cartas_pda or args.vetores:
        caminho = D_DADOS / "camadas.json"
        dados = json.loads(caminho.read_text("utf-8"))
        if args.cartas_pda:
            dados["cartas_pda"] = gerar_cartas_pda()
        if args.vetores:
            dados["vetores"] = gerar_vetores()
            print(len(dados["vetores"]), "vetores")
        caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
        print(len(dados["cartas_pda"]), "cartas do PDA")
    else:
        main()
