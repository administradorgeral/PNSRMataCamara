import fitz
from PIL import Image
from collections import Counter
doc = fitz.open("fontes_externas/cartas_vigente_2006/Carta IV (P_Macrozonas Sede) mod-Layout1.pdf")
p = doc[0]
W, H = p.rect.width, p.rect.height
print(f"folha {W}x{H}")
# linhas vermelhas longas dentro da area do mapa (x<2100)
redh, redv = [], []
for d in p.get_drawings():
    c = d.get("color")
    if c and abs(c[0]-1) < 0.15 and c[1] < 0.25 and c[2] < 0.25:
        bb = d["rect"]
        if bb.x1 < 2120 and bb.width > 800: redh.append((round(bb.y0,1), round(bb.width,1)))
        if bb.y1 < 1900 and bb.height > 800: redv.append((round(bb.x0,1), round(bb.height,1)))
print("red horizontais (y, compr):", sorted(set(redh)))
print("red verticais (x, compr):", sorted(set(redv)))
# frame preto: linhas longas
blv, blh = [], []
for d in p.get_drawings():
    c = d.get("color"); f = d.get("fill")
    black = (c and max(c) < 0.2) or (f and max(f) < 0.2)
    if not black: continue
    bb = d["rect"]
    if bb.height > 1000 and bb.width < 5: blv.append((round(bb.x0,1), round(bb.y0,1), round(bb.y1,1)))
    if bb.width > 1000 and bb.height < 5: blh.append((round(bb.y0,1), round(bb.x0,1), round(bb.x1,1)))
print("frame verticais (x, y0, y1):", sorted(set(blv)))
print("frame horizontais (y, x0, x1):", sorted(set(blh)))
# rosa N.M.: poligonos pretos pequenos fechados (estrela) fora do mapa? procurar fills pretos pequenos
estrela = []
for d in p.get_drawings():
    f = d.get("fill")
    if not f or max(f) > 0.2: continue
    bb = d["rect"]
    if bb.width < 120 and bb.height < 120 and len(d["items"]) <= 8 and bb.x0 > 1800:
        estrela.append((round(bb.x0,1), round(bb.y0,1), round(bb.x1,1), round(bb.y1,1), len(d["items"])))
print("candidatos rosa/seta (x0,y0,x1,y1,items):", estrela[:15])
# legenda: swatches coloridos x 2100-2400
pix = p.get_pixmap(matrix=fitz.Matrix(1, 1))
img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
def sat(c): r,g,b = c; return max(r,g,b)-min(r,g,b)
runs = {}
for y in range(60, 1500):
    xs = [x for x in range(2100, 2400) if sat(img.getpixel((x, y))) > 40]
    if xs: runs[y] = (min(xs), max(xs), img.getpixel(((min(xs)+max(xs))//2, y)))
ys = sorted(runs); grupos = []; cur = [ys[0]]
for y in ys[1:]:
    if y - cur[-1] <= 3: cur.append(y)
    else: grupos.append(cur); cur = [y]
grupos.append(cur)
print("swatches da legenda:")
for g in grupos:
    y0, y1 = g[0], g[-1]
    x0 = min(runs[y][0] for y in g); x1 = max(runs[y][1] for y in g)
    cor = Counter(runs[y][2] for y in g if runs[y][2] != (255,255,255)).most_common(1)
    print(f"  y {y0}-{y1} x {x0}-{x1} cor={cor}")
# renders de apoio
pix = p.get_pixmap(matrix=fitz.Matrix(1.4, 1.4), clip=fitz.Rect(2100, 60, 2594, 700))
pix.save("tmp/cartaIV-legenda-zoom.png")
pix = p.get_pixmap(matrix=fitz.Matrix(1.0, 1.0), clip=fitz.Rect(2100, 700, 2594, 1500))
pix.save("tmp/cartaIV-conv-zoom.png")
# seta N.M. regiao (abaixo das convencoes, proximo ao carimbo? procurar na faixa 2100-2594 y 1400-1900)
pix = p.get_pixmap(matrix=fitz.Matrix(1.2, 1.2), clip=fitz.Rect(2100, 1400, 2594, 1984))
pix.save("tmp/cartaIV-carimbo-zoom.png")
print("renders: cartaIV-legenda-zoom.png, cartaIV-conv-zoom.png, cartaIV-carimbo-zoom.png")
