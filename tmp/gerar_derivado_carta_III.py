import fitz

SRC = "fontes_externas/cartas_vigente_2006/Carta III (P_Macrozonas).dwg alterado-Layout1.pdf"
DST = "documentos_processados/mapas/carta-III-macrozonas-uso-ocupacao-norte-up.pdf"
X_CUT = 2200.0   # faixa do mapa: 0..2200 (inclui linha compartilhada 2196.6); legenda: 2200..2976

src = fitz.open(SRC)
sp = src[0]
W, H = sp.rect.width, sp.rect.height          # 2976.0 x 1786.0
clip_map = fitz.Rect(0, 0, X_CUT, H)
clip_car = fitz.Rect(X_CUT, 0, W, H)
pag_w = H + (W - X_CUT)                        # 1786 + 776 = 2562
pag_h = max(X_CUT, H)                          # 2200
DX = H - X_CUT                                 # deslocamento da faixa do carimbo: -414
print(f"origem {W:.1f}x{H:.1f} -> derivado {pag_w:.1f}x{pag_h:.1f}")

# seta N.M. desenhada apontando p/ a direita na folha (= norte da grade impressa);
# eixo: apex (2612.8,1296.4), pontas decorativas y 1268.6/1324.4, rotulo N.M. (2614-2620)
clip_seta = fitz.Rect(2557, 1264, 2625, 1330)
branco   = fitz.Rect(2141, 1260, 2213, 1334)   # em coords do derivado

def construir(rot_map):
    doc = fitz.open()
    page = doc.new_page(width=pag_w, height=pag_h)
    page.show_pdf_page(fitz.Rect(0, 0, H, X_CUT), src, 0, clip=clip_map, rotate=rot_map)
    page.show_pdf_page(fitz.Rect(H, 0, pag_w, H), src, 0, clip=clip_car, rotate=0)
    if rot_map == 90:
        # fecha a moldura da caixa de legenda (borda esquerda compartilhada ficou na faixa do mapa)
        page.draw_line(fitz.Point(H, 75.4), fitz.Point(H, 1711.5), color=(0, 0, 0), width=0.72)
        # oculta a seta (ficaria apontando p/ leste) e recoloca girada 90 anti-horario (p/ cima)
        page.draw_rect(branco, color=None, fill=(1, 1, 1))
        cx0, cy0, cx1, cy1 = clip_seta
        ccx, ccy = (cx0 + cx1) / 2 + DX, (cy0 + cy1) / 2
        larg, alt = cy1 - cy0, cx1 - cx0          # largura/altura trocam na rotacao
        dest = fitz.Rect(ccx - larg / 2, ccy - alt / 2, ccx + larg / 2, ccy + alt / 2)
        page.show_pdf_page(dest, src, 0, clip=clip_seta, rotate=90)
    return doc

def validar(doc):
    page = doc[0]
    words = page.get_text("words")
    e274 = [w for w in words if w[4].strip() == "274.000"]
    n384 = [w for w in words if w[4].strip() == "7.384.000"]
    leg  = [w for w in words if w[4] == "LEGENDA"]
    var  = [w for w in words if "VARGEM" in w[4].upper()]
    ok_e   = any(100 < w[0] < 400 and 40 < w[1] < 200 for w in e274)
    ok_n   = any(w[0] > 1550 and w[1] > 1550 for w in n384)
    ok_leg = any(w[0] > 1786 and (w[2] - w[0]) > (w[3] - w[1]) for w in leg)
    ok_var = any(1100 < w[0] < 1400 and 1200 < w[1] < 1500 for w in var)
    return ok_e and ok_n and ok_leg and ok_var, (ok_e, ok_n, ok_leg, ok_var, len(words)), (e274, n384, leg, var)

escolha = None
for rot in (90, 270):
    doc = construir(rot)
    ok, det, amostra = validar(doc)
    print(f"rotate={rot}: {det}")
    if ok:
        escolha = rot
        doc.set_metadata({
            "title": "CARTA III - Macrozonas de Uso e Ocupacao (Perimetros Urbanos e Rural) - PDE da Estancia Turistica de Sao Roque 2005/2006 - DERIVADO DE LEITURA orientado ao norte",
            "author": "Prefeitura da Estancia Turistica de Sao Roque - Departamento de Planejamento e Meio Ambiente (prancha original); orientacao ao norte por derivacao digital (Mistral Vibe)",
            "subject": "Derivado de leitura do arquivo fontes_externas/cartas_vigente_2006/Carta III (P_Macrozonas).dwg alterado-Layout1.pdf: bloco do mapa girado 90 graus anti-horario (norte para cima, leste a direita), carimbo e legenda mantidos horizontais, seta N.M. recolocada apontando para o norte da grade. Georreferencia confirmada pela grade UTM impressa (E 274.000-298.000 / N 7.384.000-7.410.000, SAD69/SIRGAS UTM 23S, 1:50.000) contra o territorio municipal oficial. Nao substitui o original.",
            "keywords": "Sao Roque, PDM 2006, macrozonas de uso e ocupacao, Carta III, perimetros urbanos, UTM 23S, derivado de leitura",
            "creator": "pymupdf show_pdf_page (rotacao 90 anti-horaria do bloco de mapa)",
        })
        doc.save(DST, garbage=3, deflate=True)
        print(f"SALVO com rotate={rot}: {DST}")
        break

if escolha is None:
    raise SystemExit("nenhum rotate passou na validacao")

chk = fitz.open(DST)
p = chk[0]
print(f"conferencia: paginas={chk.page_count} rect={p.rect}")
words = p.get_text("words")
print("274.000 em:", [(round(w[0]), round(w[1])) for w in words if w[4].strip() == "274.000"])
print("7.384.000 em:", [(round(w[0]), round(w[1])) for w in words if w[4].strip() == "7.384.000"])
print("LEGENDA em:", [(round(w[0]), round(w[1]), w[4]) for w in words if w[4] == "LEGENDA"])
print("VARGEM em:", [(round(w[0]), round(w[1])) for w in words if "VARGEM" in w[4].upper()])
print("total words:", len(words))
