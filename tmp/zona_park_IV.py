import fitz, sys, json
from PIL import Image
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from pyproj import Transformer
from collections import Counter

sys.path.insert(0, "ferramentas")
from conferir_cnuc import carregar_parque

SRC = "fontes_externas/cartas_vigente_2006/Carta IV (P_Macrozonas Sede) mod-Layout1.pdf"
doc = fitz.open(SRC)
p = doc[0]
pix = p.get_pixmap(matrix=fitz.Matrix(1, 1))
img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

# N grid: verticais vermelhas (filtro largo)
redv = []
for d in p.get_drawings():
    c = d.get("color")
    if c and abs(c[0]-1) < 0.15 and c[1] < 0.25 and c[2] < 0.25:
        bb = d["rect"]
        if bb.x1 < 2120 and bb.height > 400: redv.append(round(bb.x0, 1))
redv = sorted(set(redv))
print("red verticais (x):", redv)

# afinidade E (rotulos <-> linhas): y = 942.07 + 0.28384*(E-279000)  (ja calculado)
def orig_xy(E, N):
    return (None, None)
# N: calibrar depois de ver redv; E: regressao sobre 6 rotulos
Ey = [232.6, 516.2, 799.7, 1083.3, 1370.3, 1650.3]
Eval = [279000, 280000, 281000, 282000, 283000, 284000]
n = len(Ey); mx = sum(Eval)/n; my = sum(Ey)/n
bE = sum((e-mx)*(y-my) for e, y in zip(Eval, Ey)) / sum((e-mx)**2 for e in Eval)
aE = my - bE*mx
print(f"orig_y(E) = {aE:.2f} + {bE:.5f}*(E)  ->  {1/bE:.3f} m/pt; residuos:",
      [round(aE + bE*e - y, 2) for e, y in zip(Eval, Ey)])

# swatches da legenda: 9 linhas, x 2132-2200, y ~125-365
rows = [("ZUR-bd", 131), ("ZUR-md", 160), ("ZUR-ad", 189), ("ZUC", 217), ("ZUI", 246),
        ("ZUPA", 274), ("ZUCA(texto)", 303), ("ZUCAe(texto)", 331), ("ZUCV(texto)", 360)]
refs = []
for nome, yc in rows:
    cs = Counter(img.getpixel((x, yc)) for x in range(2136, 2196, 3)).most_common(2)
    print(f"  swatch {nome:14s} {cs}")
    if "texto" not in nome:
        refs.append((cs[0][0], nome))

# parque em 31983 -> amostrar cor na prancha
parque = carregar_parque()
x0, y0, x1, y1 = parque.bounds
# limitar a parte on-sheet: E <= (1650.3 - 232.6)/0.28384 + 279000 = ?
Emax_sheet = 279000 + (1984 - aE)/bE
print(f"E max da folha: {Emax_sheet:.0f} (parque vai ate {x1:.0f})")
cx, cy = (x0+x1)/2, (y0+y1)/2
dx, dy = (min(x1, Emax_sheet-200) - x0)/4, (y1-y0)/4
tr = None
votos = Counter()
pts = []
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        E = cx + i*dx; N = cy + j*dy
        px = 117.8 + (N - 7392000.0) * (2102.5-117.8)/7000.0
        py = aE + bE*E
        cor = img.getpixel((int(px), int(py)))
        melhor = min(refs, key=lambda r: sum((a-b)**2 for a, b in zip(cor, r[0])))
        votos[melhor[1]] += 1
        pts.append(((round(px), round(py)), cor, melhor[1]))
print("amostras na gleba (px, cor, classe mais proxima):")
for t in pts: print("  ", t)
print("votos:", votos.most_common())

# referencia: centro da cidade (ZUC) e massa verde NW (Saboo?)
def px_py(E, N):
    return (int(117.8 + (N - 7392000.0)*(2102.5-117.8)/7000.0), int(aE + bE*E))
for nome, (E, N) in {"centro (ZUC?)": (282200, 7394200), "massa verde NW": (280500, 7397800),
                     "Saboó alto": (280000, 7398800), "leste da gleba": (285000, 7396300),
                     "sul da gleba": (284300, 7394500)}.items():
    px, py = px_py(E, N)
    cor = img.getpixel((px, py))
    melhor = min(refs, key=lambda r: sum((a-b)**2 for a, b in zip(cor, r[0])))
    print(f"  ref {nome:18s} ({px},{py}) {cor} -> {melhor[1]}")
