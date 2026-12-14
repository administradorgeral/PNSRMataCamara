import re, fitz, json

SRC = r"fontes_externas/cartas_vigente_2006/carta I.pdf"
doc = fitz.open(SRC)
page = doc[0]
W, H = page.rect.width, page.rect.height
print(f"paginas={doc.page_count} mediabox={W:.1f}x{H:.1f} rotation={page.rotation}")

words = page.get_text("words")
print(f"total_words={len(words)}")

# rotulos numericos da grade
pat_e = re.compile(r"^\d{2,3}\.000$")
pat_n = re.compile(r"^7\.3\d{2}\.000$")
e_lab, n_lab, outros = [], [], []
for x0, y0, x1, y1, t, *_ in words:
    t2 = t.strip()
    if pat_e.match(t2):
        e_lab.append((round(x0,1), round(y0,1), round(x1,1), round(y1,1), t2))
    elif pat_n.match(t2):
        n_lab.append((round(x0,1), round(y0,1), round(x1,1), round(y1,1), t2))
    elif re.match(r"^\d[\d\.]{3,}$", t2):
        outros.append((round(x0,1), round(y0,1), t2))

print("\n-- E labels (%d):" % len(e_lab))
for r in sorted(set(e_lab), key=lambda r: (r[1], r[0])): print(r)
print("\n-- N labels (%d):" % len(n_lab))
for r in sorted(set(n_lab), key=lambda r: (r[0], r[1])): print(r)
print("\n-- outros numericos (%d):" % len(outros))
for r in outros[:25]: print(r)

# linhas vermelhas (grade)
hor, ver = [], []
for d in page.get_drawings():
    col = d.get("color")
    if not col: continue
    r, g, b = col
    if not (r > 0.7 and g < 0.35 and b < 0.35): continue
    if d.get("fill"): continue
    for it in d["items"]:
        if it[0] == "l":
            p1, p2 = it[1], it[2]
            dx, dy = abs(p2.x - p1.x), abs(p2.y - p1.y)
            if dx > 300 and dy < 2: hor.append((round((p1.y+p2.y)/2,1), round(min(p1.x,p2.x),1), round(max(p1.x,p2.x),1)))
            elif dy > 300 and dx < 2: ver.append((round((p1.x+p2.x)/2,1), round(min(p1.y,p2.y),1), round(max(p1.y,p2.y),1)))
        elif it[0] == "re":
            rr = it[1]
            if rr.width > 300 and rr.height < 3: hor.append((round(rr.y0+rr.height/2,1), round(rr.x0,1), round(rr.x1,1)))
            elif rr.height > 300 and rr.width < 3: ver.append((round(rr.x0+rr.width/2,1), round(rr.y0,1), round(rr.y1,1)))

ys = sorted(set(h[0] for h in hor)); xs = sorted(set(v[0] for v in ver))
print("\n-- grade horizontal (y c/ linha E): %d ys: %s" % (len(ys), ys))
print("-- grade vertical (x c/ linha N): %d xs: %s" % (len(xs), xs))

# textos de municipio (procura, pode vir ilegivel)
for alvo in ("IBUNA", "IBIUNA", "VARGEM", "GRANDE", "PAULISTA", "ROQUE", "MAIRINQUE", "ARACA", "ARA"):
    hits = [(round(x0,1), round(y0,1), t) for x0, y0, x1, y1, t, *_ in words if alvo in t.upper()]
    if hits: print(f"-- texto '{alvo}':", hits[:6])
