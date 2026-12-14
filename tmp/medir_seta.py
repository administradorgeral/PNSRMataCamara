import fitz
page = fitz.open("fontes_externas/cartas_vigente_2006/carta I.pdf")[0]
# desenhos pretos na regiao da seta
xs, ys = [], []
for d in page.get_drawings():
    f = d.get("fill")
    if not f or (f[0] > 0.3): continue
    r = d["rect"]
    if r.x0 > 2150 and r.y0 > 1150 and r.x1 < 2383 and r.y1 < 1450 and r.width < 200 and r.height < 200:
        xs += [r.x0, r.x1]; ys += [r.y0, r.y1]
print("bbox seta (fill preto):", round(min(xs),1), round(min(ys),1), round(max(xs),1), round(max(ys),1))
for x0, y0, x1, y1, t, *_ in page.get_text("words"):
    if x0 > 2150 and y0 > 1150 and x1 < 2383 and y1 < 1450:
        print(f"word: ({x0:.1f},{y0:.1f})-({x1:.1f},{y1:.1f}) '{t}'")
