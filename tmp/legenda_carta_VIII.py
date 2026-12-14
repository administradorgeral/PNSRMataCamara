import fitz
SRC = "fontes_externas/cartas_vigente_2006/cartaVIII.pdf"
doc = fitz.open(SRC)
page = doc[0]
words = page.get_text("words")

print("== coluna da legenda (x0>1880), ordenada por y ==")
for x0,y0,x1,y1,t,*_ in sorted(words, key=lambda w:(w[1],w[0])):
    if x0 > 1880:
        print(f"  ({x0:6.1f},{y0:6.1f})-({x1:6.1f},{y1:6.1f}) {t}")

print("\n== palavras perto de Mata (906,737) / Parque (974,614)/(831,676) ==")
for cx, cy in [(906,737),(974,614),(831,676)]:
    print(f"-- centro ({cx},{cy}):")
    for x0,y0,x1,y1,t,*_ in sorted(words, key=lambda w:(w[1],w[0])):
        if abs((x0+x1)/2 - cx) < 260 and abs((y0+y1)/2 - cy) < 90:
            print(f"   ({x0:6.1f},{y0:6.1f}) {t}")
