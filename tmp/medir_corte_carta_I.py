import fitz
SRC = "fontes_externas/cartas_vigente_2006/carta I.pdf"
page = fitz.open(SRC)[0]
W, H = page.rect.width, page.rect.height

print("== words com x0 > 1650 (coluna direita), agrupados por faixa x:")
for x0, y0, x1, y1, t, *_ in sorted(page.get_text("words"), key=lambda w: (w[0], w[1])):
    if x0 > 1650 and y0 < 1500:
        print(f"x {x0:7.1f}-{x1:7.1f}  y {y0:7.1f}  {t[:38]}")

print("\n== retangulos (re) com x0 > 1600, ordenados por x0:")
rects = []
for d in page.get_drawings():
    if d.get("fill"): continue
    for it in d["items"]:
        if it[0] == "re":
            rr = it[1]
            if rr.x0 > 1600 and rr.width > 10 and rr.height > 10:
                rects.append((round(rr.x0,1), round(rr.y0,1), round(rr.x1,1), round(rr.y1,1), round(rr.width,1), round(rr.height,1)))
for r in sorted(set(rects))[:20]: print(r)

print("\n== words no rodape do lado do mapa (y0 > 1500, x1 < 1800):")
for x0, y0, x1, y1, t, *_ in sorted(page.get_text("words"), key=lambda w: (w[1], w[0])):
    if y0 > 1500 and x1 < 1800:
        print(f"x {x0:7.1f}-{x1:7.1f}  y {y0:7.1f}-{y1:7.1f}  {t[:38]}")

print("\n== words topo do mapa (y1 < 160):")
for x0, y0, x1, y1, t, *_ in sorted(page.get_text("words"), key=lambda w: (w[0],)):
    if y1 < 160 and x1 < 1800:
        print(f"x {x0:7.1f}-{x1:7.1f}  y {y0:7.1f}-{y1:7.1f}  {t[:38]}")
