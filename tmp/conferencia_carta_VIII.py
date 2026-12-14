import json, sys, fitz
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer

sys.path.insert(0, "ferramentas")
from conferir_cnuc import carregar_parque

DST = "documentos_processados/mapas/carta-VIII-aeias-interesse-ambiental-norte-up.pdf"

# affine grade UTM impressa -> coords do derivado (norte-up)
# orig: x = 241.8 + (N-7384000)*FY ; y = 169.4 + (E-274000)*FX ; dest: x'=y, y'=X_CUT-x
FX = (1530.3 - 169.4) / 24000.0
FY = (1716.1 - 241.8) / 26000.0
def dest_xy(E, N):
    return (169.4 + (E - 274000.0) * FX, 1904.0 - (241.8 + (N - 7384000.0) * FY))

tr = Transformer.from_crs("EPSG:4326", "EPSG:31983", always_xy=True)
with open("fontes_externas/geodados/geojson/territorio-municipal.geojson", encoding="utf-8") as f:
    gj = json.load(f)
feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj]
mun_ll = shape(feats[0]["geometry"])
assert mun_ll.bounds[0] <= 180 and mun_ll.bounds[1] <= 90
mun = shp_transform(lambda x, y, z=None: tr.transform(x, y), mun_ll)
print("municipio bounds 31983:", [round(b, 1) for b in mun.bounds])
parque = carregar_parque()
print("parque bounds 31983:", [round(b, 1) for b in parque.bounds])

def poly_pts(geom):
    g = geom.exterior if geom.geom_type == "Polygon" else None
    assert g is not None, geom.geom_type
    return [dest_xy(x, y) for x, y in g.coords]

doc = fitz.open(DST)
page = doc[0]
mp = poly_pts(mun)
page.draw_polyline([fitz.Point(x, y) for x, y in mp + [mp[0]]], color=(1, 0, 1), width=1.5)
pp = poly_pts(parque)
page.draw_polyline([fitz.Point(x, y) for x, y in pp + [pp[0]]], color=(1, 0, 0), width=2.2)

pix = page.get_pixmap(matrix=fitz.Matrix(0.5, 0.5))
pix.save("documentos_processados/mapas/carta-VIII-aeias-interesse-ambiental-norte-up-conferencia-territorio.png")

xs = [p[0] for p in pp]; ys = [p[1] for p in pp]
clip = fitz.Rect(min(xs) - 420, min(ys) - 380, max(xs) + 480, max(ys) + 420)
pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), clip=clip)
pix.save("documentos_processados/mapas/carta-VIII-aeias-interesse-ambiental-norte-up-leitura-parque.png")
print("renders salvos")
print("gleba no derivado: x", round(min(xs), 1), "-", round(max(xs), 1), " y", round(min(ys), 1), "-", round(max(ys), 1))
