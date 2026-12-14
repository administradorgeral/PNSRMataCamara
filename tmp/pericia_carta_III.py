import re, fitz

SRC = "fontes_externas/cartas_vigente_2006/Carta III (P_Macrozonas).dwg alterado-Layout1.pdf"
doc = fitz.open(SRC)
print(f"paginas={doc.page_count}")
for pno in range(doc.page_count):
    page = doc[pno]
    W, H = page.rect.width, page.rect.height
    print(f"--- p{pno+1}: mediabox={W:.1f}x{H:.1f} rotation={page.rotation}")

page = doc[0]
W, H = page.rect.width, page.rect.height
words = page.get_text("words")
print(f"total_words={len(words)}")

pat_e = re.compile(r"^\d{2,3}\.000$")
pat_n = re.compile(r"^7\.3\d{2}\.000$")
e_lab = [((x0+x1)/2, (y0+y1)/2, t) for x0,y0,x1,y1,t,*_ in words if pat_e.match(t.strip())]
n_lab = [((x0+x1)/2, (y0+y1)/2, t) for x0,y0,x1,y1,t,*_ in words if pat_n.match(t.strip())]
print(f"\nE labels ({len(e_lab)}):")
for r in sorted(set(e_lab), key=lambda r: (r[1], r[0]))[:20]: print(f"  x={r[0]:7.1f} y={r[1]:7.1f} {r[2]}")
print(f"N labels ({len(n_lab)}):")
for r in sorted(set(n_lab), key=lambda r: (r[0], r[1]))[:20]: print(f"  x={r[0]:7.1f} y={r[1]:7.1f} {r[2]}")

# linhas vermelhas
hor, ver = {}, {}
for d in page.get_drawings():
    col = d.get("color")
    if not col or d.get("fill"): continue
    r, g, b = col
    if not (r > 0.7 and g < 0.35 and b < 0.35): continue
    for it in d["items"]:
        if it[0] == "l":
            p1, p2 = it[1], it[2]
            dx, dy = abs(p2.x - p1.x), abs(p2.y - p1.y)
            if dx > 300 and dy < 2: hor.setdefault(round((p1.y+p2.y)/2, 1), 1)
            elif dy > 300 and dx < 2: ver.setdefault(round((p1.x+p2.x)/2, 1), 1)
        elif it[0] == "re":
            rr = it[1]
            if rr.width > 300 and rr.height < 3: hor.setdefault(round(rr.y0+rr.height/2, 1), 1)
            elif rr.height > 300 and rr.width < 3: ver.setdefault(round(rr.x0+rr.width/2, 1), 1)
print(f"\nlinhas horizontais vermelhas ys: {sorted(hor)[:15]}")
print(f"linhas verticais vermelhas xs: {sorted(ver)[:15]}")

# rotulos de vizinhos e carimbo
for alvo in ("IBIUNA", "MAIRINQUE", "ARACA", "VARGEM", "ITU", "COTIA", "ITAPEVI", "LEGENDA", "PREF", "MACROZONA", "ESTANCIA"):
    hits = [(round(x0), round(y0), t[:30]) for x0,y0,x1,y1,t,*_ in words if alvo in t.upper()]
    if hits: print(f"'{alvo}':", hits[:4])
