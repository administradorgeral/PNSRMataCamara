import re, fitz
SRC = "fontes_externas/cartas_vigente_2006/Carta III (P_Macrozonas).dwg alterado-Layout1.pdf"
doc = fitz.open(SRC)
page = doc[0]
words = page.get_text("words")
pat = re.compile(r"^[67]\.\d{3}\.000$")
print("todos os rotulos de grade (numeros .000):")
for x0,y0,x1,y1,t,*_ in sorted(words, key=lambda w:(w[0],w[1])):
    if pat.match(t.strip()):
        orient = "H" if (x1-x0) > (y1-y0) else "V"
        print(f"  ({x0:7.1f},{y0:7.1f})-({x1:7.1f},{y1:7.1f}) {orient} {t.strip()}")
# orientacao dos rotulos E tambem
print("\nE labels (274-298):")
pat_e = re.compile(r"^\d{2,3}\.000$")
for x0,y0,x1,y1,t,*_ in sorted(words, key=lambda w:(w[1],w[0])):
    if pat_e.match(t.strip()) and t.strip() in ("274.000","298.000"):
        orient = "H" if (x1-x0) > (y1-y0) else "V"
        print(f"  ({x0:7.1f},{y0:7.1f})-({x1:7.1f},{y1:7.1f}) {orient} {t.strip()}")
