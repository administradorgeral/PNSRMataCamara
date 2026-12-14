"""Conferencia territorial das Cartas IV (derivado), V e VI contra município e parque."""
import sys, json, math
import fitz
sys.path.append("ferramentas")
from conferir_cnuc import carregar_parque  # noqa: E402

MUNI = "fontes_externas/geodados/geojson/territorio-municipal.geojson"
DERIV = "documentos_processados/mapas/carta-IV-zonas-urbanas-perimetro-sede-norte-up.pdf"
V = "fontes_externas/cartas_vigente_2006/Carta V (P_Macrozonas Mailasqui)-Layout1 (1).pdf"
VI = "fontes_externas/cartas_vigente_2006/Carta VI (P_Macrozonas SJo\u00c6oNovo) Emenda 30-Layout1.pdf"

parque = carregar_parque()
with open(MUNI, encoding="utf-8") as f:
    gj = json.load(f)
muni_geom = gj["features"][0]["geometry"]

from pyproj import Transformer  # 4326 (lon/lat) -> 31983
_tr = Transformer.from_crs("EPSG:4326", "EPSG:31983", always_xy=True)

def _t(xy):
    x, y = _tr.transform(xy[0], xy[1])
    return (x, y)

if muni_geom["type"] == "Polygon":
    muni_geom = {
        "type": muni_geom["type"],
        "coordinates": [[_t(p) for p in muni_geom["coordinates"][0]]],
    }
else:
    muni_geom = {
        "type": muni_geom["type"],
        "coordinates": [[[_t(p) for p in poly[0]]] for poly in muni_geom["coordinates"]],
    }

def rings_of(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    return [poly[0] for poly in geom["coordinates"]]

def bbox(geom):
    xs, ys = [], []
    for r in rings_of(geom):
        for x, y in r:
            xs.append(x); ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)

PB = parque.bounds if hasattr(parque, "bounds") else parque.total_bounds
MB = bbox(muni_geom)
print("parque bounds (31983):", [round(v, 1) for v in PB])
print("municipio bounds:", [round(v, 1) for v in MB])

def draw_overlay(src, out_pdf, out_png, mapper, zoom, zoom_clip=None):
    """mapper(E, N) -> (x, y) na pagina."""
    doc = fitz.open(src)
    page = doc[0]
    # parque em vermelho
    pth = []
    for ring in getattr(parque, "geoms", [parque]):
        pts = [mapper(x, y) for x, y in zip(ring.exterior.coords.xy[0], ring.exterior.coords.xy[1])]
        pth.append(pts)
    shape = page.new_shape()
    for pts in pth:
        for a, b in zip(pts, pts[1:] + pts[:1]):
            shape.draw_line(fitz.Point(*a), fitz.Point(*b))
    shape.finish(color=(0.8, 0, 0), width=2.2, closePath=False)
    # municipio em azul
    for ring in rings_of(muni_geom):
        pts = [mapper(x, y) for x, y in ring]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            shape.draw_line(fitz.Point(*a), fitz.Point(*b))
    shape.finish(color=(0, 0, 0.85), width=1.1, closePath=False)
    shape.commit()
    doc.save(out_pdf)
    clip = fitz.Rect(*zoom_clip) if zoom_clip else None
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip)
    pix.save(out_png)
    print("salvo", out_png, f"{pix.width}x{pix.height}")
    doc.close()

# ---------- Carta IV derivado ----------
# grade original (folha 2594x1984): orig_y(E) = -78958.89 + 0.28384*E
# orig_x(N) = 116.2 + (N-7392000)*0.28352 ; X_CUT = 2115 ; rotate=90 -> dest_x = orig_y, dest_y = X_CUT - orig_x
def mIV(E, N):
    return (-78958.89 + 0.28384 * E, 2115.0 - (116.2 + (N - 7392000.0) * 0.28352))

draw_overlay(DERIV, "tmp/conf_IV.pdf", "documentos_processados/mapas/carta-IV-conferencia-territorio.png", mIV, 0.36)
# zoom na regiao do parque no derivado
cx, cy = mIV((PB[0] + PB[2]) / 2, (PB[1] + PB[3]) / 2)
draw_overlay(DERIV, "tmp/conf_IV_zoom.pdf", "documentos_processados/mapas/carta-IV-leitura-parque.png", mIV, 1.6,
             zoom_clip=(max(0, cx - 420), max(0, cy - 330), min(2463, cx + 420), min(2115, cy + 330)))
print("IV: centro do parque no derivado em", round(cx, 1), round(cy, 1))

# ---------- Carta V (original ja norte-up) ----------
# grade: E=286k/287k/288k em x=684/1251/1813 (base y~1683); N=7.392k em y=1416, 7.394k em y=286 (coluna x~2078)
kV = ((1813.0 - 684.0) / 2000.0 + (1416.0 - 286.0) / 2000.0) / 2.0
def mV(E, N):
    return (684.0 + (E - 286000.0) * kV, 1416.0 - (N - 7392000.0) * kV)

draw_overlay(V, "tmp/conf_V.pdf", "documentos_processados/mapas/carta-V-conferencia-territorio.png", mV, 0.42)
print("V: escala pt/km =", round(kV, 2))

# ---------- Carta VI (original ja norte-up): localizar rotulos E na base ----------
doc = fitz.open(VI)
words = doc[0].get_text("words")
elabs = [w for w in words if w[4].replace("_E", "").replace(".", "").isdigit() and w[4].endswith("_E")]
elabs.sort(key=lambda w: w[0])
print("VI rotulos E:", [(w[4], round(w[0], 1), round(w[1], 1)) for w in elabs])
nlabs = [w for w in words if w[4].endswith("_N")]
print("VI rotulos N:", [(w[4], round(w[0], 1), round(w[1], 1)) for w in nlabs])
doc.close()

if len(elabs) >= 2:
    # E vem no rotulo, ex 290.000_E
    def elab_val(w):
        return float(w[4].split("_")[0].replace(".", ""))
    (x1, yE), (x2, _) = (elabs[0][0], elabs[0][1]), (elabs[-1][0], elabs[-1][1])
    E1, E2 = elab_val(elabs[0]), elab_val(elabs[-1])
    kVI = (x2 - x1) / (E2 - E1)
    # N: usar rotulos da coluna (y decresce com N crescente)
    nlabs.sort(key=lambda w: w[1])
    yN1, yN2 = nlabs[-1][1], nlabs[0][1]   # menor N embaixo (maior y)
    N1 = float(nlabs[-1][4].split("_")[0].replace(".", ""))
    N2 = float(nlabs[0][4].split("_")[0].replace(".", ""))
    kVN = (yN1 - yN2) / (N2 - N1)
    xrefE, xrefN = x1, nlabs[0][0]
    def mVI(E, N):
        return (xrefE + (E - E1) * kVI, yN2 - (N - N2) * kVN)
    draw_overlay(VI, "tmp/conf_VI.pdf", "documentos_processados/mapas/carta-VI-conferencia-territorio.png", mVI, 0.42)
    print("VI: escala pt/km E =", round(kVI, 2), " N =", round(kVN, 2))
else:
    print("VI: rotulos E insuficientes")
