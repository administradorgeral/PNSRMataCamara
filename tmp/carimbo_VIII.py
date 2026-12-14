import fitz
doc = fitz.open("fontes_externas/cartas_vigente_2006/cartaVIII.pdf")
words = doc[0].get_text("words")
linhas = {}
for x0,y0,x1,y1,t,*_ in words:
    if x0 > 1900 and y0 > 1290:
        k = round(y0/6)
        linhas.setdefault(k, []).append((x0,t))
for k in sorted(linhas):
    txt = " ".join(t for _,t in sorted(linhas[k]))
    if txt.strip():
        print(f"  y~{k*6}: {txt[:110]}")
