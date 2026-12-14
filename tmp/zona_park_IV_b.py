import fitz, sys
from PIL import Image
from collections import Counter
sys.path.insert(0, "ferramentas")
from conferir_cnuc import carregar_parque

SRC = "fontes_externas/cartas_vigente_2006/Carta IV (P_Macrozonas Sede) mod-Layout1.pdf"
doc = fitz.open(SRC)
p = doc[0]
pix = p.get_pixmap(matrix=fitz.Matrix(1, 1))
img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

aE, bE = -78958.89, 0.28384          # orig_y(E)
Emax_sheet = (1984 - aE) / bE
print(f"E max da folha: {Emax_sheet:.0f} (parque ate 285841)")
def px_py(E, N):
    return (116.2 + (N - 7392000.0) * 0.28352, aE + bE * E)

refs = [((255,255,127),"ZUR-bd"), ((255,159,127),"ZUR-md"), ((255,127,0),"ZUR-ad"),
        ((255,63,0),"ZUC"), ((255,127,223),"ZUI"), ((127,255,127),"ZUPA")]
parque = carregar_parque()
x0, y0, x1, y1 = parque.bounds
cx, cy = (x0+x1)/2, (y0+y1)/2
dx, dy = (min(x1, Emax_sheet-300) - x0)/4, (y1-y0)/4
votos = Counter(); pts = []
for i in (-1, 0, 1):
    for j in (-1, 0, 1):
        E = cx + i*dx; N = cy + j*dy
        px, py = px_py(E, N)
        cor = img.getpixel((int(px), int(py)))
        melhor = min(refs, key=lambda r: sum((a-b)**2 for a, b in zip(cor, r[0])))
        votos[melhor[1]] += 1
        pts.append((f"E={E/1000:.2f}k N={N/1000:.3f}k", (int(px), int(py)), cor, melhor[1]))
print("amostras na gleba (parte on-sheet):")
for t in pts: print("  ", t)
print("votos:", votos.most_common())
for nome, (E, N) in {"centro (ZUC?)": (282200, 7394200), "massa verde NW": (280500, 7397800),
                     "Saboo alto": (280000, 7398800), "borda leste on-sheet": (285050, 7396300),
                     "sul da gleba": (284300, 7394500), "SP-270/ferrovia?": (283800, 7395000)}.items():
    px, py = px_py(E, N)
    cor = img.getpixel((int(px), int(py)))
    melhor = min(refs, key=lambda r: sum((a-b)**2 for a, b in zip(cor, r[0])))
    print(f"  ref {nome:22s} ({int(px)},{int(py)}) {cor} -> {melhor[1]}")
