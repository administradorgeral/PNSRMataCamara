import sys, json, fitz
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform as shtransform
from PIL import Image, ImageDraw
sys.path.insert(0, "ferramentas")
from conferir_cnuc import carregar_parque

X_CUT = 1830.0
Z = 1.7
CLIP = (559, 703, 989, 1113)   # regiao do parque no derivado
page = fitz.open("documentos_processados/mapas/carta-I-macrozoneamento-ambiental-norte-up.pdf")[0]
pix = page.get_pixmap(matrix=fitz.Matrix(Z, Z), clip=fitz.Rect(*CLIP))
pix.save("tmp/pdfs/cartao-base.png")

# geometria
res = carregar_parque()
parque = [i for i in (res if isinstance(res, tuple) else (res,)) if hasattr(i, "geom_type")][0]

def para_px_pt(E, N):
    x = 223.7 + (N - 7384000.0) / 17.638   # regressao N(x)
    y = 160.5 + (E - 274000.0) / 17.638    # regressao E(y)
    return (y, X_CUT - x)                  # frame do derivado

def px(E, N):
    xd, yd = para_px_pt(E, N)
    return ((xd - CLIP[0]) * Z, (yd - CLIP[1]) * Z)

img = Image.open("tmp/pdfs/cartao-base.png").convert("RGB")
dr = ImageDraw.Draw(img, "RGBA")
geoms = [parque] if parque.geom_type == "Polygon" else list(parque.geoms)
for g in geoms:
    pts = [px(c[0], c[1]) for c in g.exterior.coords]
    dr.polygon(pts, fill=(0, 200, 0, 70))
    dr.line(pts + [pts[0]], fill=(0, 100, 0, 255), width=3)
leg = Image.open("tmp/pdfs/z-legenda.png")
out = Image.new("RGB", (img.width + leg.width + 16, max(img.height, leg.height)), "white")
out.paste(img, (0, 0)); out.paste(leg, (img.width + 16, 0))
out.save("tmp/pdfs/carta-I-leitura-parque-legenda.png")
print("ok", out.size, "parque px centro:", px(284591, 7396285))
