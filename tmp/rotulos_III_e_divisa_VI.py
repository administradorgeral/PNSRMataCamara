"""Localiza rotulos dos perimetros na Carta III (derivado georref) e confere divisa na VI."""
import fitz

III = "documentos_processados/mapas/carta-III-macrozonas-uso-ocupacao-norte-up.pdf"
VI = "fontes_externas/cartas_vigente_2006/Carta VI (P_Macrozonas SJo\u00c6oNovo) Emenda 30-Layout1.pdf"

doc = fitz.open(III)
page = doc[0]
W, H = page.rect.width, page.rect.height
print("III derivado:", round(W, 1), "x", round(H, 1))
alvos = ["MAILASQUI", "SÃO JOÃO NOVO", "SAO JOAO NOVO", "CANGUERA", "PERÍMETRO", "PERIMETRO"]
for w in page.get_text("words"):
    x0, y0, x1, y1, txt = w[0], w[1], w[2], w[3], w[4]
    up = txt.upper()
    if any(a in up for a in alvos):
        print(f"  '{txt}' em ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})")
doc.close()

# comparacao de divisa: clip da borda NE da zona de Sao Joao Novo, com e sem overlay
CLIP = (600, 150, 1250, 520)
for tag, src in (("com_overlay", "tmp/conf_VI.pdf"), ("original", VI)):
    d = fitz.open(src)
    pix = d[0].get_pixmap(matrix=fitz.Matrix(1.4, 1.4), clip=fitz.Rect(*CLIP))
    out = f"tmp/vi-borda-ne-{tag}.png"
    pix.save(out)
    print("salvo", out)
    d.close()
