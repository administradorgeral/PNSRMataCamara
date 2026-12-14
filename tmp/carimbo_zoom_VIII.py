import fitz
doc = fitz.open("fontes_externas/cartas_vigente_2006/cartaVIII.pdf")
p = doc[0]
pix = p.get_pixmap(matrix=fitz.Matrix(2.2, 2.2), clip=fitz.Rect(1900, 1610, 2383.9, 1665))
pix.save("tmp/cartaVIII-carimbo-fonte.png")
print("ok", pix.width, pix.height)
