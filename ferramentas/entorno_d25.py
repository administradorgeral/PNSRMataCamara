"""Cálculos reproduzíveis D25: anéis até 5 km, Morro do Saboó e sondagem Panoramax (EPSG:31983)."""
import json
import sys
from pathlib import Path

import shapely as sh
from shapely.geometry import LineString, Point, shape
from shapely.ops import nearest_points

import comparar_matas as m

CAT_D25 = json.loads((m.RAIZ / "territorio/fontes-d25.json").read_text("utf8"))
CAT_AGUAS = json.loads((m.RAIZ / "territorio/fontes-aguas.json").read_text("utf8"))
MANIFESTO = json.loads((m.FONTES / "MANIFESTO.json").read_text("utf8"))

SHAS_D25 = {a["arquivo"]: a["sha256"] for a in CAT_D25["arquivos"]}
SHAS_AGUAS = {a["arquivo"]: a["sha256"] for a in CAT_AGUAS["arquivos"]}
SHAS_MAN = {a["arquivo"]: a["sha256"] for a in MANIFESTO["arquivos"]}

ANEIS_M = (500, 1000, 1500, 2000, 3000, 5000)
SABOO_LL = (-47.162500, -23.474722)  # 23°28'29"S, 47°09'45"O


def abrir_verificado(rel: str) -> Path:
    p = m.FONTES / rel
    esperado = SHAS_D25.get(rel) or SHAS_AGUAS.get(rel) or SHAS_MAN.get(rel)
    if not esperado:
        raise ValueError(f"Sem SHA-256 registrado para {rel}")
    m.verificar(p, esperado)
    return p


def carregar_geojson(rel: str) -> dict:
    return json.loads(abrir_verificado(rel).read_text("utf8"))


def calcular():
    cidade_raw = m.carregar("geodados/geojson/territorio-municipal.geojson")
    cidade = sh.make_valid(m.projetar(shape(cidade_raw["features"][0]["geometry"])))
    parque = m.carregar_parque()

    lc40_gj = carregar_geojson("geodados/geojson/zoneamento-pmd2006-vigente.geojson")
    zonas_lc40 = [
        (
            f["properties"].get("sigla") or f["properties"].get("zona") or "?",
            f["properties"].get("denominacao") or f["properties"].get("zona") or "?",
            sh.make_valid(m.projetar(shape(f["geometry"]))),
        )
        for f in lc40_gj["features"]
    ]

    aneis = {}
    anel_3km = None
    anel_500m = None
    for raio in ANEIS_M:
        buf = parque.buffer(raio, quad_segs=512) - parque
        if raio == 500:
            anel_500m = buf
        elif raio == 3000:
            anel_3km = buf
        dentro = buf & cidade
        fora = buf - cidade
        por_zona = {}
        for sigla, denom, g in zonas_lc40:
            ha = m.area(buf & g)
            if ha > 0.01:
                por_zona[sigla] = round(por_zona.get(sigla, 0.0) + ha, 2)
        por_zona_ord = dict(sorted(por_zona.items(), key=lambda kv: (-kv[1], kv[0])))
        aneis[str(raio)] = {
            "total_ha": m.area(buf),
            "em_sao_roque_ha": m.area(dentro),
            "fora_sao_roque_ha": m.area(fora),
            "zonas_lc40_ha": por_zona_ord,
        }

    # Morro do Saboó
    saboo_pt = m.projetar(Point(*SABOO_LL))
    apa_gj = carregar_geojson("aguas/apa-itupararanga-semil.geojson")
    apa_feat, = apa_gj["features"]
    if apa_feat["properties"].get("OBJECTID") != 1910132:
        raise ValueError("Conferir OBJECTID da APA Itupararanga")
    apa = sh.make_valid(m.projetar(shape(apa_feat["geometry"])))

    ugrhi_gj = carregar_geojson("aguas/ugrhi.geojson")
    sb_gj = carregar_geojson("aguas/sub-bacias-2013.geojson")
    ugrhi_saboo = [f["properties"]["Codigo"] for f in ugrhi_gj["features"] if m.projetar(shape(f["geometry"])).contains(saboo_pt)]
    sb_saboo = [(f["properties"]["NUGRHI"], f["properties"]["DSUBBC"]) for f in sb_gj["features"] if m.projetar(shape(f["geometry"])).contains(saboo_pt)]

    zona_saboo = [f["properties"]["sigla"] for f in lc40_gj["features"] if sh.make_valid(m.projetar(shape(f["geometry"]))).contains(saboo_pt)]
    pda_gj = carregar_geojson("geodados/geojson/zoneamento-ambiental-pda2019.geojson")
    pda_saboo = [f["properties"]["codigo_classe"] for f in pda_gj["features"] if sh.make_valid(m.projetar(shape(f["geometry"]))).contains(saboo_pt)]

    veg_mun_gj = m.carregar("geodados/geojson/vegetacao-arborea-municipal.geojson")
    inv_gj = m.carregar("inventario-sp/inventario-florestal-2020-entorno.geojson")
    veg_mun = sh.union_all([
        sh.make_valid(m.projetar(p))
        for f in veg_mun_gj["features"]
        for p in sh.get_parts(shape(f["geometry"]))
        if p.geom_type == "Polygon"
    ])
    inv_sp = sh.union_all([
        sh.make_valid(m.projetar(p))
        for f in inv_gj["features"]
        if f["properties"].get("IBGE") == "D"
        for p in sh.get_parts(shape(f["geometry"]))
        if p.geom_type == "Polygon"
    ])
    comum = veg_mun & inv_sp

    janelas = {}
    for rad in (250, 500, 1000):
        circ = saboo_pt.buffer(rad, quad_segs=256)
        janelas[str(rad)] = {
            "area_ha": m.area(circ),
            "municipal_ha": m.area(circ & veg_mun),
            "estadual_ha": m.area(circ & inv_sp),
            "comum_ha": m.area(circ & comum),
        }

    saboo_1km = saboo_pt.buffer(1000, quad_segs=256)
    conectividade = {}
    redes = {}
    for chave, geom in (("municipal", veg_mun), ("estadual", inv_sp), ("comum", comum)):
        lig = m.tocam_parque(geom, parque)
        redes[chave] = lig
        conectividade[chave] = {
            "rede_ligada_parque_ha": m.area(lig),
            "distancia_ate_cume_m": round(lig.distance(saboo_pt), 1) if not lig.is_empty else None,
            "intersecao_1km_ha": m.area(lig & saboo_1km),
        }

    pan_raw = json.loads(abrir_verificado("d25/panoramax-sao-roque-2026-12-13.json").read_text("utf8"))
    pan_n = len(pan_raw.get("features", []))

    dados = {
        "epsg": 31983,
        "parque": {
            "area_ha": m.area(parque),
            "perimetro_m": round(parque.length, 2),
            "distancia_divisa_municipal_m": round(parque.distance(cidade.boundary), 2),
        },
        "aneis_m": aneis,
        "saboo": {
            "coordenada_ref": [SABOO_LL[1], SABOO_LL[0]],
            "dentro_municipio": bool(cidade.contains(saboo_pt)),
            "distancia_parque_m": round(parque.distance(saboo_pt), 2),
            "distancia_apa_m": round(apa.distance(saboo_pt), 2),
            "distancia_divisa_municipal_m": round(cidade.boundary.distance(saboo_pt), 2),
            "ugrhi": ugrhi_saboo[0] if ugrhi_saboo else None,
            "subbacia": sb_saboo[0][1] if sb_saboo else None,
            "zona_lc40": zona_saboo[0] if zona_saboo else None,
            "classe_pda_reconstrucao": pda_saboo[0] if pda_saboo else None,
            "janelas_m": janelas,
            "conectividade_parque": conectividade,
        },
        "panoramax": {
            "data_consulta": "2026-12-13",
            "bbox": [-47.22, -23.62, -47.04, -23.43],
            "imagens": pan_n,
        },
    }

    geoms = (cidade, parque, apa, anel_500m, anel_3km, saboo_pt, saboo_1km, comum, redes["comum"])
    return dados, geoms


def mapa(cidade, parque, apa, anel_500m, anel_3km, saboo_pt, saboo_1km, comum, rede_comum_parque):
    # Nota: publico/dados/entorno/saboo.svg, d25.json e rede-serras.geojson integram também
    # os trampolins florestais e as 4 subzonas da ZPPB (Morro do Saboó, Alto da Serra, São João Novo e Mata da Câmara).
    xmin, ymin, xmax, ymax = cidade.bounds
    escala = 540 / (ymax - ymin)

    def xy(x, y):
        return (round(300 + (x - (xmin + xmax) / 2) * escala, 1), round(62 + (ymax - y) * escala, 1))

    def linha(g):
        return "M" + " ".join(f"{x},{y}" for x, y in (xy(*v) for v in g.coords))

    def d(g):
        if g.is_empty:
            return ""
        if g.geom_type == "Polygon":
            return d(g.exterior) + "Z" + "".join(d(r) + "Z" for r in g.interiors)
        if hasattr(g, "geoms"):
            return "".join(d(p) for p in g.geoms)
        return linha(g)

    def forma(g, cor, borda="none", esp=1, tracejado=""):
        dash = f' stroke-dasharray="{tracejado}"' if tracejado else ""
        return f'<path fill-rule="evenodd" d="{d(g.simplify(12))}" fill="{cor}" stroke="{borda}" stroke-width="{esp}"{dash}/>'

    a, b = nearest_points(parque, saboo_pt)
    x1, y1 = xy(a.x, a.y)
    x2, y2 = xy(b.x, b.y)
    dist_km = f"{parque.distance(saboo_pt)/1000:.2f}".replace(".", ",")
    px, py = xy(parque.centroid.x, parque.centroid.y)
    sx, sy = xy(saboo_pt.x, saboo_pt.y)
    barra = round(5000 * escala, 1)
    saboo_veg = comum & saboo_1km
    parque_3km_veg = rede_comum_parque & parque.buffer(3000, quad_segs=128)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 760" font-family="Arial,sans-serif" fill="#103c33">
<title>São Roque · Mata da Câmara, anéis até 3 km, APA Itupararanga e Morro do Saboó</title>
<rect width="600" height="760" fill="#f8f7ee"/>
<text x="22" y="34" font-size="22" font-weight="bold">São Roque · Mata da Câmara, anel de 3 km e Saboó</text>
{forma(cidade, "#e5ece3", "#446357", 2)}
{forma(cidade & apa, "#b8dce0", "#296a71", 1.5)}
{forma(anel_3km, "#f4ead4", "#8a5a18", 1.8, "6 4")}
{forma(anel_500m, "none", "#6e3b17", 1.6)}
{forma(parque_3km_veg, "#2b7a53")}
{forma(saboo_veg, "#5f8f2d")}
{forma(saboo_1km, "none", "#3b5f19", 1.8, "4 3")}
{forma(parque, "#00513a", "#003929", 2)}
<path d="M{x1},{y1} L{x2},{y2}" stroke="#9b3720" stroke-width="2.5" stroke-dasharray="5 3"/>
<circle cx="{sx}" cy="{sy}" r="5" fill="#9b0041" stroke="#fff" stroke-width="1.8"/>
<g font-size="16" font-weight="bold" fill="#103c33" paint-order="stroke" stroke="#f4f3eb" stroke-width="3.5" stroke-linejoin="round">
<text x="{sx+16}" y="{sy+5}">Morro do Saboó</text>
<text x="{(x1+x2)/2+12}" y="{(y1+y2)/2-2}" fill="#8b301f">{dist_km} km</text>
<text x="{px+28}" y="{py+5}">Mata da Câmara</text>
<text x="148" y="495">APA Itupararanga</text>
</g>
<path stroke="#163a32" stroke-width="3" d="M24,578v9h{barra}v-9 M39,110v-36l-7,14m7-14l7,14"/>
<g font-size="15">
<text x="33" y="68" font-weight="bold">N</text>
<text x="23" y="569" font-weight="bold">5 km</text>
<rect x="22" y="616" width="16" height="16" fill="#00513a"/><text x="45" y="629">PNMSR (120,05 ha)</text>
<rect x="215" y="616" width="16" height="16" fill="#f4ead4" stroke="#8a5a18" stroke-dasharray="3 2"/><text x="238" y="629">Anel 3 km (100% em SR)</text>
<rect x="430" y="616" width="16" height="16" fill="#b8dce0" stroke="#296a71"/><text x="453" y="629">APA Itupararanga</text>
<rect x="22" y="644" width="16" height="16" fill="#2b7a53"/><text x="45" y="657">Mata ligada ao parque</text>
<rect x="215" y="644" width="16" height="16" fill="#5f8f2d"/><text x="238" y="657">Mata em 1 km do Saboó (sem contato de 0 m; trampolim 16,8 m)</text>
<text x="22" y="695">CNUC 5060.35.3845 · SEMIL/SIAP 1910132 · Inventário 2020 · base municipal</text>
<text x="22" y="720">EPSG:31983 (SIRGAS 2000 / UTM 23S) · leitura exploratória, sem limite cadastral</text>
</g></svg>"""


def gerar():
    dados, geoms = calcular()
    return {
        "d25.json": json.dumps(dados, ensure_ascii=False, indent=2) + "\n",
        "saboo.svg": mapa(*geoms) + "\n",
    }


if __name__ == "__main__":
    for nome, conteudo in gerar().items():
        destino = m.DADOS / nome
        if "--testar" in sys.argv:
            if destino.read_text("utf8") != conteudo:
                raise ValueError("Rever " + nome)
        else:
            destino.write_text(conteudo, "utf8", newline="\n")
        print(nome, "OK")
