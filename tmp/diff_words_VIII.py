import fitz
orig = fitz.open("fontes_externas/cartas_vigente_2006/cartaVIII.pdf")[0]
deriv = fitz.open("documentos_processados/mapas/carta-VIII-aeias-interesse-ambiental-norte-up.pdf")[0]
wo = [w[4] for w in orig.get_text("words")]
wd = [w[4] for w in deriv.get_text("words")]
from collections import Counter
co, cd = Counter(wo), Counter(wd)
print("extras no derivado:", list((cd - co).items()))
print("faltando no derivado:", list((co - cd).items()))
print("totais:", len(wo), len(wd))
