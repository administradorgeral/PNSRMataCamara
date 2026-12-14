import fitz
SRC = "fontes_externas/cartas_vigente_2006/Carta III (P_Macrozonas).dwg alterado-Layout1.pdf"
doc = fitz.open(SRC)
page = doc[0]
W, H = page.rect.width, page.rect.height

# linhas pretas longas (molduras)
vh, vv = [], []
for d in page.get_drawings():
    col = d.get("color")
    if d.get("fill"): continue
    if not col: continue
    r, g, b = col
    if not (r < 0.45 and g < 0.45 and b < 0.45): continue
    for it in d["items"]:
        if it[0] == "l":
            p1, p2 = it[1], it[2]
            dx, dy = abs(p2.x - p1.x), abs(p2.y - p1.y)
            if dx > 500 and dy < 1.5: vh.append((round((p1.y+p2.y)/2,1), round(min(p1.x,p2.x),1), round(max(p1.x,p2.x),1)))
            elif dy > 500 and dx < 1.5: vv.append((round((p1.x+p2.x)/2,1), round(min(p1.y,p2.y),1), round(max(p1.y,p2.y),1)))
        elif it[0] == "re":
            rr = it[1]
            if rr.width > 500 and rr.height < 2: vh.append((round(rr.y0,1), round(rr.x0,1), round(rr.x1,1)))
            elif rr.height > 500 and rr.width < 2: vv.append((round(rr.x0,1), round(rr.y0,1), round(rr.y1,1)))
print("horizontais pretas (y, x0, x1):")
for t in sorted(set(vh)): print("  ", t)
print("verticais pretas (x, y0, y1):")
for t in sorted(set(vv)): print("  ", t)

# seta N.M.: poligonos pretos preenchidos grandes na coluna da legenda
print("\npoligonos pretos preenchidos (bbox, area) com x>2100:")
for d in page.get_drawings():
    if not d.get("fill"): continue
    col = d.get("fill")
    r, g, b = col if col else (1,1,1)
    if not (r < 0.3 and g < 0.3 and b < 0.3): continue
    bb = d["rect"]
    if bb.x0 > 2100 and bb.width > 30 and bb.height > 30:
        print(f"  bbox=({bb.x0:.1f},{bb.y0:.1f},{bb.x1:.1f},{bb.y1:.1f}) area={bb.width*bb.height:.0f}")
        pts = []
        for it in d["items"]:
            if it[0] == "l":
                pts += [(it[1].x, it[1].y), (it[2].x, it[2].y)]
            elif it[0] == "c":
                pts += [(it[1].x, it[1].y), (it[4].x, it[4].y)]
        if pts:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            print(f"    n_pts={len(pts)} extensao pts x[{min(xs):.1f},{max(xs):.1f}] y[{min(ys):.1f},{max(ys):.1f}]")

# palavras na coluna da legenda (para localizar N.M., ESCALA, carimbo)
words = page.get_text("words")
print("\npalavras com x0>2100 (amostra):")
for x0,y0,x1,y1,t,*_ in sorted(words, key=lambda w:(w[1],w[0])):
    if x0 > 2100:
        print(f"  ({x0:7.1f},{y0:7.1f})-({x1:7.1f},{y1:7.1f}) {t[:40]}")
