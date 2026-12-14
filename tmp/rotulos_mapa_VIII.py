import fitz
SRC = "fontes_externas/cartas_vigente_2006/cartaVIII.pdf"
doc = fitz.open(SRC)
page = doc[0]
words = page.get_text("words")

print("== janela da gleba: palavras em x 700-1200, y 550-850 ==")
sel = [w for w in words if 700 < w[0] < 1250 and 550 < w[1] < 850]
for x0,y0,x1,y1,t,*_ in sorted(sel, key=lambda w:(w[1],w[0])):
    print(f"   ({x0:6.1f},{y0:6.1f})-({x1:6.1f},{y1:6.1f}) {t}")

print("\n== moldura: linhas pretas longas ==")
vh, vv = [], []
for d in page.get_drawings():
    col = d.get("color")
    if d.get("fill") or not col: continue
    r, g, b = col
    if not (r < 0.45 and g < 0.45 and b < 0.45): continue
    for it in d["items"]:
        if it[0] == "l":
            p1, p2 = it[1], it[2]
            dx, dy = abs(p2.x - p1.x), abs(p2.y - p1.y)
            if dx > 400 and dy < 1.5: vh.append((round((p1.y+p2.y)/2,1), round(min(p1.x,p2.x),1), round(max(p1.x,p2.x),1)))
            elif dy > 400 and dx < 1.5: vv.append((round((p1.x+p2.x)/2,1), round(min(p1.y,p2.y),1), round(max(p1.y,p2.y),1)))
        elif it[0] == "re":
            rr = it[1]
            if rr.width > 400 and rr.height < 2: vh.append((round(rr.y0,1), round(rr.x0,1), round(rr.x1,1)))
            elif rr.height > 400 and rr.width < 2: vv.append((round(rr.x0,1), round(rr.y0,1), round(rr.y1,1)))
print("horizontais (y, x0, x1):")
for t in sorted(set(vh))[:12]: print("  ", t)
print("verticais (x, y0, y1):")
for t in sorted(set(vv))[:12]: print("  ", t)

print("\n== seta N.M.: poligonos pretos preenchidos perto de (2318,1244) ==")
for d in page.get_drawings():
    bb = d["rect"]
    if not (2200 < bb.x0 and bb.y0 > 1150 and bb.y1 < 1330): continue
    print(f"  type={d['type']} fill={d.get('fill')} color={d.get('color')} bbox=({bb.x0:.1f},{bb.y0:.1f},{bb.x1:.1f},{bb.y1:.1f}) itens={len(d['items'])}")
