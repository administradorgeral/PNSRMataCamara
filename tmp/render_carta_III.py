import fitz
SRC = "fontes_externas/cartas_vigente_2006/Carta III (P_Macrozonas).dwg alterado-Layout1.pdf"
doc = fitz.open(SRC)
page = doc[0]
# pagina inteira
pix = page.get_pixmap(matrix=fitz.Matrix(0.5, 0.5))
pix.save("tmp/cartaIII-original.png")
# coluna legenda/carimbo
pix = page.get_pixmap(matrix=fitz.Matrix(0.9, 0.9), clip=fitz.Rect(2020, 0, 2976, 1786))
pix.save("tmp/cartaIII-legenda.png")
# canto inferior-esquerdo (onde ficaria vizinho sul apos giro) e margens
pix = page.get_pixmap(matrix=fitz.Matrix(0.9, 0.9), clip=fitz.Rect(0, 0, 560, 900))
pix.save("tmp/cartaIII-margem-esq.png")
print("ok")
