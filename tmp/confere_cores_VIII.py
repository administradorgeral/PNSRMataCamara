import fitz
from PIL import Image
SRC = "fontes_externas/cartas_vigente_2006/cartaVIII.pdf"
doc = fitz.open(SRC)
page = doc[0]
pix = page.get_pixmap(matrix=fitz.Matrix(1, 1))
img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
def page_xy(E, N):
    FY = (1716.1 - 241.8) / 26000.0; FX = (1530.3 - 169.4) / 24000.0
    return (int(241.8 + (N - 7384000.0) * FY), int(169.4 + (E - 274000.0) * FX))
pontos = {
  "AEIA 2 Saboo": (281500, 7404000), "AEIA 6 Monjolinho": (281200, 7400000),
  "AEIA 1 Alto da Serra": (284000, 7389000), "AEIA 7 B. do Carmo": (285500, 7386000),
  "AEIA 3 S. Joaquim": (292000, 7398000), "AEIA 8 Montserrat": (294500, 7391000),
  "AEIU Horta Mun.": (281000, 7393500), "AEIU Centro": (283000, 7394500),
  "GLEBA (centro)": (284591, 7396285), "GLEBA (oeste)": (283500, 7396300),
}
for nome, (E, N) in pontos.items():
    x, y = page_xy(E, N)
    print(f"  {nome:22s} -> {img.getpixel((x, y))}")
