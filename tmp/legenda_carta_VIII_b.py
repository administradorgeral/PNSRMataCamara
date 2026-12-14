import fitz
SRC = "fontes_externas/cartas_vigente_2006/cartaVIII.pdf"
doc = fitz.open(SRC)
page = doc[0]
words = page.get_text("words")

print("== legenda/carimbo: palavras x0>1880 e y0>440 ==")
for x0,y0,x1,y1,t,*_ in sorted(words, key=lambda w:(w[1],w[0])):
    if x0 > 1880 and y0 > 440:
        print(f"  ({x0:6.1f},{y0:6.1f})-({x1:6.1f},{y1:6.1f}) {t}")

print("\n== rótulos sobre o mapa: janelas ao redor de Mata/Parque ==")
for cx, cy in [(906,737),(974,614),(831,676)]:
    print(f"-- centro ({cx},{cy}):")
    sel = [w for w in words if abs((w[0]+w[2])/2 - cx) < 280 and abs((w[1]+w[3])/2 - cy) < 100]
    for x0,y0,x1,y1,t,*_ in sorted(sel, key=lambda w:(w[1],w[0])):
        print(f"   ({x0:6.1f},{y0:6.1f})-({x1:6.1f},{y1:6.1f}) {t}")
