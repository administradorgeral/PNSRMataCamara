import fitz
from PIL import Image
from collections import Counter
SRC = "fontes_externas/cartas_vigente_2006/cartaVIII.pdf"
doc = fitz.open(SRC)
page = doc[0]
pix = page.get_pixmap(matrix=fitz.Matrix(1, 1))
img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

print("== blocos nao-brancos na coluna da legenda (x 1900-2018, y 30-980) ==")
# varrer linha a linha: para cada y, quais x tem cor saturada (nao cinza/branco/preto)
def sat(c):
    r,g,b = c
    return max(r,g,b) - min(r,g,b)
runs = {}
for y in range(30, 980):
    xs = [x for x in range(1900, 2018) if sat(img.getpixel((x, y))) > 40]
    if xs:
        runs[y] = (min(xs), max(xs), img.getpixel(((min(xs)+max(xs))//2, y)))
# agrupar em faixas contiguas
ys = sorted(runs)
grupos = []
cur = [ys[0]]
for y in ys[1:]:
    if y - cur[-1] <= 2:
        cur.append(y)
    else:
        grupos.append(cur); cur = [y]
grupos.append(cur)
for g in grupos:
    y0, y1 = g[0], g[-1]
    x0 = min(runs[y][0] for y in g); x1 = max(runs[y][1] for y in g)
    cor = Counter(runs[y][2] for y in g if runs[y][2] != (255,255,255)).most_common(2)
    print(f"  y {y0}-{y1}  x {x0}-{x1}  cores={cor}")
