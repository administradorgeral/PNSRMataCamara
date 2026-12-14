import fitz
SRC = "fontes_externas/cartas_vigente_2006/cartaVIII.pdf"
doc = fitz.open(SRC)
page = doc[0]
words = page.get_text("words")
for y0, y1, tag in [(225,260,"swatch 1 (verde-menta)"),(492,522,"swatch 2 (laranja)"),(644,674,"swatch 3 (laranja-verm)")]:
    print(f"== {tag}: y {y0}-{y1} ==")
    linha = [w for w in words if y0 <= (w[1]+w[3])/2 <= y1 and w[0] > 1900]
    txt = " ".join(w[4] for w in sorted(linha, key=lambda w:(round(w[1]),w[0])))
    print(" ", txt[:200])
# estrutura geral: palavras-chave de titulo da legenda
print("\n== titulos da legenda (fonte maior ou maiusculas, x>1900) ==")
for x0,y0,x1,y1,t,*_ in sorted(words, key=lambda w:(w[1],w[0])):
    if x0 > 1900 and t.isupper() and len(t) > 3 and y0 < 1300:
        print(f"  y={y0:6.1f}  {t}")
