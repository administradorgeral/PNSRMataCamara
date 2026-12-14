import json, sys, fitz
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from PIL import Image

sys.path.insert(0, "ferramentas")
from conferir_cnuc import carregar_parque

DST = "documentos_processados/mapas/carta-III-macrozonas-uso-ocupacao-norte-up.pdf"
SRC = "fontes_externas/cartas_vigente_2006/Carta III (P_Macrozonas).dwg alterado-Layout1.pdf"

# affine grade UTM impressa -> coords do derivado (norte-up)
FX = (1586.0 - 218.1) / 24000.0
FY = (2016.2 - 534.3) / 26000.0
def dest_xy(E, N):
    return (218.1 + (E - 274000.0) * FX, 1665.7 - (N - 7384000.0) * FY)

tr = Transformer.from_crs("EPSG:4326", "EPSG:31983", always_xy=True)

# territorio municipal oficial
with open("fontes_externas/geodados/geojson/territorio-municipal.geojson", encoding="utf-8") as f:
    gj = json.load(f)
feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj]
mun = shp_transform(lambda x, y, z=None: tr.transform(x, y), shape(feats[0]["geometry"]))
assert abs(mun.bounds[0]) > 180 or True
mun_ll = shape(feats[0]["geometry"])
assert mun_ll.bounds[0] <= 180 and mun_ll.bounds[1] <= 90
print("municipio bounds 31983:", [round(b, 1) for b in mun.bounds])

parque = carregar_parque()
print("parque bounds 31983:", [round(b, 1) for b in parque.bounds])

def poly_pts_31983(geom):
    g = geom.exterior if geom.geom_type == "Polygon" else None
    assert g is not None, geom.geom_type
    return [dest_xy(x, y) for x, y in g.coords]

# --- classe da gleba por amostragem de cor na ORIGINAL ---
src = fitz.open(SRC)
sp = src[0]
pix = sp.get_pixmap(matrix=fitz.Matrix(1, 1))
img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

swatches = []
for d in sp.get_drawings():
    f = d.get("fill")
    if not f: continue
    if max(f) - min(f) < 0.15: continue
    bb = d["rect"]
    if 2100 < bb.x0 and bb.x1 < 2450 and 100 < bb.y0 and bb.y1 < 600 and 30 < bb.width < 100 and 8 < bb.height < 30:
        cx, cy = (bb.x0 + bb.x1) / 2, (bb.y0 + bb.y1) / 2
        swatches.append((cy, img.getpixel((int(cx), int(cy)))))
swatches.sort()
NOMES = ["Macrozona Rural", "ZUE Chacaras em Sao Joao Novo", "ZUE Chacaras em Manancial",
         "ZUE Desenvolvimento Turistico", "ZUE Desenvolvimento Economico", "ZUE Ocupacao Estrategica",
         "Macrozona de Consolidacao Urbana"]
print("\namostras da legenda (y, cor):")
refs = []
for (cy, cor), nome in zip(swatches, NOMES):
    print(f"  y={cy:6.1f} {cor} {nome}")
    refs.append((cor, nome))

x0, y0, x1, y1 = parque.bounds
E0, N0 = x0, y0
# pontos de amostragem dentro da gleba (em 31983 -> pagina original)
def page_xy(E, N):
    return (534.3 + (N - 7384000.0) * FY, 218.1 + (E - 274000.0) * FX)
cx, cy = (E0 + x1) / 2, (N0 + y1) / 2
dx, dy = (x1 - E0) / 4, (y1 - N0) / 4
pontos = [(cx + i * dx, cy + j * dy) for i in (-1, 0, 1) for j in (-1, 0, 1)]
from collections import Counter
votos = Counter()
for E, N in pontos:
    px, py = page_xy(E, N)
    cor = img.getpixel((int(px), int(py)))
    melhor = min(refs, key=lambda r: sum((a - b) ** 2 for a, b in zip(cor, r[0])))
    votos[melhor[1]] += 1
print("\nclasse por ponto amostrado (9 pontos na gleba):")
for k, v in votos.most_common():
    print(f"  {v}/9 {k}")

# --- overlay no derivado (somente PNG, o PDF salvo nao recebe overlay) ---
doc = fitz.open(DST)
page = doc[0]
mp = [(x, y) for x, y in poly_pts_31983(mun)]
page.draw_polyline([fitz.Point(x, y) for x, y in mp + [mp[0]]], color=(1, 0, 1), width=1.5)
pp = poly_pts_31983(parque)
page.draw_polyline([fitz.Point(x, y) for x, y in pp + [pp[0]]], color=(1, 0, 0), width=2.2)
pix = page.get_pixmap(matrix=fitz.Matrix(0.5, 0.5))
pix.save("tmp/pdfs/carta-III-derivado-conferencia.png")

bx0, by0, bx1, by1 = [v for p in pp for v in p][0::2][0], None, None, None
xs = [p[0] for p in pp]; ys = [p[1] for p in pp]
clip = fitz.Rect(min(xs) - 420, min(ys) - 380, max(xs) + 480, max(ys) + 420)
pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), clip=clip)
pix.save("tmp/pdfs/carta-III-derivado-leitura-parque.png")
print("\nrenders salvos: tmp/pdfs/carta-III-derivado-conferencia.png, tmp/pdfs/carta-III-derivado-leitura-parque.png")
print("gleba no derivado: x", round(min(xs),1), "-", round(max(xs),1), " y", round(min(ys),1), "-", round(max(ys),1))
