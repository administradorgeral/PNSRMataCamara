# -*- coding: utf-8 -*-
"""Prepara os dados do GIS móvel (publico/).

Para cada documento cartográfico do acervo:
  1. Georreferência: extrai o array /GPTS (cantos geográficos) da extensão
     geoespacial do PDF (Adobe GeoPDF) - canto com menor abrangência é o quadro
     do mapa (o maior é o bbox da projeção UTM, descartado).
  2. Metadados: escala, projeção/datum/fuso, responsável técnico, desenho -
     expressos no texto das cartas.
  3. Legenda: linhas textuais da página (exclui coordenadas numéricas) + CSVs.
  4. Imagem leve: WebP <= 2048px derivada do PNG 200 dpi já convertido.
Saída: publico/mapas/*.webp e publico/dados/camadas.json
"""
import json
import re
from datetime import date
from itertools import combinations
from pathlib import Path

import pymupdf
from PIL import Image
from pyproj import Transformer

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
GPTS_RE = re.compile(rb"/GPTS\s*\[([^\]]+)\]")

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


def extrair_gpts(raw: bytes) -> dict | None:
    """Extrai o quadro do mapa do array /GPTS (qualquer nº par de pontos).
    Rejeita abrangências > 2 graus (bbox de projeção ou georef inconsistente).
    Retorna None se não houver GPTS válido; 'inconsistente' quando há GPTS
    mas com abrangência fora da realidade do parque."""
    candidatos = []
    for m in GPTS_RE.finditer(raw):
        try:
            vals = [float(x) for x in m.group(1).split()]
        except ValueError:
            continue
        if len(vals) < 8 or len(vals) % 2:
            continue
        lats = vals[0::2]
        lons = vals[1::2]
        candidatos.append({"sul": min(lats), "norte": max(lats),
                           "oeste": min(lons), "leste": max(lons)})
    if not candidatos:
        return None
    validos = [c for c in candidatos
               if c["norte"] - c["sul"] < 2 and c["leste"] - c["oeste"] < 2]
    if not validos:
        return "inconsistente"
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
        raw = pdf.read_bytes()
        gpts = extrair_gpts(raw)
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

    # pranchas cartográficas reconhecidas por curadoria (sem GPTS no PDF)
    for slug, motivo in (("anexo-iii", "mapas escaneados da zona de amortecimento; PDF sem extensão geoespacial"),):
        if slug in catalogo and slug not in {s["id"] for s in sem_georef}:
            c = catalogo[slug]
            origem_md = c["saidas"].get("markdown", "")
            if origem_md:
                destino = D_FONTES / origem_md
                destino.parent.mkdir(parents=True, exist_ok=True)
                destino.write_bytes((PROC / origem_md).read_bytes())
            imagens = []
            for rel in c["saidas"].get("placas", []):
                webp_rel = f"mapas/{Path(rel).stem}.webp"
                imagens.append(webp_rel)
                webp_de(PROC / rel, PUBLICO / webp_rel)
            sem_georef.append({
                "id": slug, "titulo": nome_curto(slug, meta_titulo(c)),
                "origem_md": PREFIXO_DOC + origem_md,
                "motivo": motivo, "imagens": imagens,
            })

    dados = {
        "gerado_em": date.today().isoformat(),
        "nota_crs": "coordenadas geográficas conforme GCS do PDF (SAD69/SIRGAS2000); "
                    "sobreposição entre camadas é consistente; base OSM pode apresentar "
                    "deslocamento de dezenas de metros (datum)",
        "camadas": camadas,
        "vetores": gerar_vetores(),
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
        "titulo": "Lei Estadual 11.579/2003 — mananciais, sul do município (o PNMSR fica FORA da APA)",
        "fonte": "fontes_externas/geodados/geojson/apa-itupararanga-sao-roque.geojson",
        "campo_classe": "nome",
        "campo_cor": "cor_hex",
        "procedencia": "Integração do hub pd2 sobre a Lei Estadual 11.579/2003 (texto arquivado em fontes_externas/legislacao/); teste espacial 09/12/2026: 0/6.542 pontos do parque dentro da APA — ver eixos/contexto-territorial.yaml",
    },
    {
        "id": "zoneamento-ambiental-pda-2019",
        "nome": "Zoneamento ambiental (PDA 2019)",
        "titulo": "PDA 2019 — Anexo 8.3.1-1 (reconstrução)",
        "fonte": "fontes_externas/geodados/geojson/zoneamento-ambiental-pda2019.geojson",
        "campo_classe": "nome_classe",
        "campo_cor": "cor_hex",
        "procedencia": "Reconstrução digital do Anexo 8.3.1-1 do PDA 2019 (hub pd2) — validar contra o anexo oficial, que NÃO está no acervo",
    },
    {
        "id": "rbcv-cinturao-verde",
        "nome": "RBCV — Cinturão Verde (UNESCO)",
        "titulo": "Reserva da Biosfera do Cinturão Verde da Cidade de São Paulo",
        "fonte": "fontes_externas/geodados/geojson/rbcv-cinturao-verde.geojson",
        "campo_classe": "classe",
        "campo_cor": "cor_hex",
        "procedencia": "UNESCO/MaB — delimitação via hub pd2; RBCV citada no relatório [[p.11]] e [[p.173]]",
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
    main()
