import fitz
doc = fitz.open("fontes_externas/cartas_vigente_2006/Carta VII (P_Macrozonas Canguera) REV-Layout1.pdf")
p = doc[0]
pix = p.get_pixmap(matrix=fitz.Matrix(1.0, 1.0))
pix.save("tmp/cartaVII-grande.png")
print("VII render", pix.width, "x", pix.height)
