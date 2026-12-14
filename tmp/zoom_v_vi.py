import fitz
from PIL import Image

V = "fontes_externas/cartas_vigente_2006/Carta V (P_Macrozonas Mailasqui)-Layout1 (1).pdf"
VI = "fontes_externas/cartas_vigente_2006/Carta VI (P_Macrozonas SJo\u00c6oNovo) Emenda 30-Layout1.pdf"

def zoom(src, clip, out, z=2.5):
    doc = fitz.open(src)
    pix = doc[0].get_pixmap(matrix=fitz.Matrix(z, z), clip=fitz.Rect(*clip))
    pix.save(out)
    print(out, pix.width, "x", pix.height)
    doc.close()

# V: carimbo (canto inferior direito)
zoom(V, (2078, 1380, 2976, 1842), "tmp/v-carimbo.png")
# V: legenda
zoom(V, (2078, 60, 2976, 760), "tmp/v-legenda.png")
# VI: carimbo
zoom(VI, (2380, 1130, 3005, 1644), "tmp/vi-carimbo.png")
# VI: legenda
zoom(VI, (2380, 60, 3005, 760), "tmp/vi-legenda.png")
