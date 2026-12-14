import fitz
DST = "documentos_processados/mapas/carta-III-macrozonas-uso-ocupacao-norte-up.pdf"
doc = fitz.open(DST)
page = doc[0]
tiles = {
    "NO": (200, 150, 950, 550),
    "NE": (950, 150, 1750, 800),
    "SO": (150, 800, 900, 1600),
    "SE": (950, 800, 1750, 1600),
}
for nome, r in tiles.items():
    pix = page.get_pixmap(matrix=fitz.Matrix(1.1, 1.1), clip=fitz.Rect(*r))
    pix.save(f"tmp/cartaIII-tile-{nome}.png")
    print(nome, r)
