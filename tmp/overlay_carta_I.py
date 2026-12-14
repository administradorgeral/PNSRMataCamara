import sys, re, json, fitz
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform as shtransform
sys.path.insert(0, "ferramentas")
from conferir_cnuc import carregar_parque

SRC = "fontes_externas/cartas_vigente_2006/carta I.pdf"
doc = fitz.open(SRC)
page = doc[0]
W, H = page.rect.width, page.rect.height

words = page.get_text("words")
pat_e = re.compile(r"^\d{2,3}\.000$")
pat_n = re.compile(r"^7\.3\d{2}\.000$")
e_lab = [((x0+x1)/2, (y0+y1)/2, t) for x0,y0,x1,y1,t,*_ in words if pat_e.match(t.strip())]
n_lab = [((x0+x1)/2, (y0+y1)/2, t) for x0,y0,x1,y1,t,*_ in words if pat_n.match(t.strip())]

hor, ver = {}, {}
for d in page.get_drawings():
    col = d.get("color")
    if not col or d.get("fill"): continue
    r, g, b = col
    if not (r > 0.7 and g < 0.35 and b < 0.35): continue
    for it in d["items"]:
        if it[0] == "l":
            p1, p2 = it[1], it[2]
            dx, dy = abs(p2.x - p1.x), abs(p2.y - p1.y)
            if dx > 300 and dy < 2: hor.setdefault(round((p1.y+p2.y)/2, 1), 1)
            elif dy > 300 and dx < 2: ver.setdefault(round((p1.x+p2.x)/2, 1), 1)
        elif it[0] == "re":
            rr = it[1]
            if rr.width > 300 and rr.height < 3: hor.setdefault(round(rr.y0+rr.height/2, 1), 1)
            elif rr.height > 300 and rr.width < 3: ver.setdefault(round(rr.x0+rr.width/2, 1), 1)

def parear(labs, linhas, vertical):
    pares = []
    for lx, ly, t in labs:
        val = int(t.replace(".", ""))
        c = lx if vertical else ly
        cand = [L for L in linhas if abs(L - c) < 15]
        if not cand: continue
        L = min(cand, key=lambda L: abs(L - c))
        pares.append((L, val))
    return pares

def linreg(pts):
    n = len(pts); sx = sum(p[0] for p in pts); sy = sum(p[1] for p in pts)
    sxx = sum(p[0]**2 for p in pts); sxy = sum(p[0]*p[1] for p in pts)
    c1 = (n*sxy - sx*sy) / (n*sxx - sx*sx); c0 = (sy - c1*sx) / n
    res = max(abs(c0 + c1*p[0] - p[1]) for p in pts)
    return c0, c1, res, n

pe = parear(e_lab, sorted(hor), vertical=False)
pn = parear(n_lab, sorted(ver), vertical=True)
d0, d1, re_, ne = linreg(pe)   # E(y)
c0, c1, rn, nn = linreg(pn)    # N(x)
print(f"E(y): {len(pe)} pares, k={d1:.4f} m/pt, residuo_max={re_:.1f} m")
print(f"N(x): {len(pn)} pares, k={c1:.4f} m/pt, residuo_max={rn:.1f} m")
print(f"escala estimada: 1:{1/(d1*25.4/72/1000)*1:.0f}")

# geometrias reais (31983)
t44 = Transformer.from_crs(4326, 31983, always_xy=True)
gj = json.load(open("fontes_externas/geodados/geojson/territorio-municipal.geojson", encoding="utf-8"))
muni = shape(gj["features"][0]["geometry"])
if abs(muni.bounds[0]) <= 180 and abs(muni.bounds[1]) <= 90:  # graus decimais -> projetar 31983
    muni_utm = shtransform(t44.transform, muni)
else:
    muni_utm = muni
res_p = carregar_parque()
parque = None
for item in (res_p if isinstance(res_p, tuple) else (res_p,)):
    if hasattr(item, "bounds") and hasattr(item, "geom_type"):
        parque = item; break
print(f"muni bounds UTM: {[round(v) for v in muni_utm.bounds]}")
print(f"parque bounds UTM: {[round(v) for v in parque.bounds]}")

# janela da grade da carta
ys_l = sorted(hor); xs_l = sorted(ver)
print(f"grade janela: E {d0+d1*min(ys_l):.0f} a {d0+d1*max(ys_l):.0f} | N {c0+c1*min(xs_l):.0f} a {c0+c1*max(xs_l):.0f}")

# render girado (norte-up)
page.set_rotation(270)
R = page.rotation_matrix
p1 = fitz.Point(100, 200) * R
p2 = fitz.Point(W - 200, H - 100) * R
print(f"check matriz: (100,200)->({p1.x:.1f},{p1.y:.1f}) esperado (200,{W-100:.1f})")
zoom = 0.9
pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
pix.save("tmp/pdfs/carta-I-girada.png")

def utm_para_px(E, N):
    x = (N - c0) / c1
    y = (E - d0) / d1
    p = fitz.Point(x, y) * R
    return (p.x * zoom, p.y * zoom)

from PIL import Image, ImageDraw
img = Image.open("tmp/pdfs/carta-I-girada.png").convert("RGBA")
ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
dr = ImageDraw.Draw(ov)
def desenhar(geom, fill, outline, w):
    geoms = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    for g in geoms:
        pts = [utm_para_px(c[0], c[1]) for c in g.exterior.coords]
        if fill:
            dr.polygon(pts, fill=fill)
        dr.line(pts + [pts[0]], fill=outline, width=w, joint="curve")
desenhar(muni_utm, None, (255, 0, 255, 255), 4)
desenhar(parque, (0, 128, 0, 80), (0, 90, 0, 255), 5)
img = Image.alpha_composite(img, ov).convert("RGB")
img.save("tmp/pdfs/carta-I-norteup-overlay.png")

cx, cy = utm_para_px(parque.centroid.x, parque.centroid.y)
cx, cy = int(cx), int(cy)
r = 450
box = (max(0, cx - r), max(0, cy - r), min(img.width, cx + r), min(img.height, cy + r))
img.crop(box).save("tmp/pdfs/carta-I-norteup-parque.png")
print(f"crop parque: centro px=({cx},{cy}) de {img.size}")

# rotulos de municipios vizinhos -> UTM (prova numerica)
for nome in ("IBIUNA", "MAIRINQUE", "ARACARIGUAMA", "VARGEM", "COTIA", "ITAPEVI"):
    hits = [((x0+x1)/2, (y0+y1)/2, t) for x0,y0,x1,y1,t,*_ in words if nome in t.upper()]
    for lx, ly, t in hits[:3]:
        print(f"{t}: E={d0+d1*ly:.0f} N={c0+c1*lx:.0f}")
