import fitz
from PIL import Image
SRC = "fontes_externas/cartas_vigente_2006/cartaVIII.pdf"
doc = fitz.open(SRC)
page = doc[0]
words = page.get_text("words")

FX = (1530.3 - 169.4) / 24000.0   # pt por metro (E)
FY = (1716.1 - 241.8) / 26000.0   # pt por metro (N)
def grade(x, y):
    E = 274000 + (y - 169.4) / FX
    N = 7384000 + (x - 241.8) / FY
    return E, N

print("== rotulos AEIA/AIEA/AEIU/AIES no mapa (x<1880) com coords de grade ==")
rows = []
for x0,y0,x1,y1,t,*_ in words:
    if x0 < 1880 and t.upper().strip() in ("AEIA","AIEA","AEIU","AIES","AEIA10","AEIA11","AEIU1","AEIU2","AEIU3","AEIU4","AEIU5","AIES1","AIES2","AIES3"):
        cx, cy = (x0+x1)/2, (y0+y1)/2
        E, N = grade(cx, cy)
        rows.append((N, E, t.strip(), round(cx,1), round(cy,1)))
# agrupar rotulos proximos (numero + nome)
for N, E, t, cx, cy in sorted(rows):
    viz = [w for w in words if abs((w[0]+w[2])/2 - cx) < 120 and abs((w[1]+w[3])/2 - cy) < 30 and w[4].strip() not in ("AEIA","AIEA","AEIU","AIES","AEIA10","AEIA11")]
    nome = " ".join(w[4] for w in sorted(viz, key=lambda w:(w[1],w[0])))[:40]
    print(f"  E={E/1000:7.2f}k N={N/1000:8.3f}k  ({cx:6.1f},{cy:6.1f})  {t} | {nome}")

# amostras da legenda AEIA (swatches a esquerda do texto x 1930-2016, y 140-335)
pix = page.get_pixmap(matrix=fitz.Matrix(1, 1))
img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
print("\n== cores na faixa de swatches da legenda (x 1935-2015) por linha de entrada ==")
entradas = [(150.5,"AIEA 1 Alto da Serra"),(167.6,"AEIA 2 Morro do Saboo"),(184.7,"AEIA 3 Fazenda Sao Joaquim"),
            (201.9,"AEIA 4 Mata da Camara"),(219.0,"AEIA 5 Morro do Cruzeiro"),(236.3,"AEIA 6 Morro do Monjolinho"),
            (253.3,"AEIA 7 Bairro do Carmo"),(270.5,"AEIA 8 Represa de Montserrat"),(287.7,"AEIA 9 Varzeas *"),
            (304.8,"AEIA 10 Brasital"),(321.9,"AEIA 11 Recinto Julio Prestes")]
for yc, nome in entradas:
    linha = [img.getpixel((x, int(yc+4))) for x in range(1935, 2016, 4)]
    from collections import Counter
    comum = Counter(linha).most_common(3)
    print(f"  {nome:28s} {comum}")

# cor dentro da gleba no mapa (janela da gleba: grade E 283.3-285.8k, N 7395.7-7396.9k)
print("\n== cor dentro da gleba (9 pontos) ==")
def page_xy(E, N):
    return (241.8 + (N - 7384000.0) * FY, 169.4 + (E - 274000.0) * FX)
x0, y0, x1, y1 = 283342.5, 7395664.7, 285840.8, 7396906.2
cx, cy = (x0+x1)/2, (y0+y1)/2
for i in (-1,0,1):
    linha = []
    for j in (-1,0,1):
        px, py = page_xy(cx + i*(x1-x0)/4, cy + j*(y1-y0)/4)
        linha.append(img.getpixel((int(px), int(py))))
    print("  ", linha)
