import fitz

SRC = "fontes_externas/cartas_vigente_2006/Carta IV (P_Macrozonas Sede) mod-Layout1.pdf"
DST = "documentos_processados/mapas/carta-IV-zonas-urbanas-perimetro-sede-norte-up.pdf"
X_CUT = 2115.0   # faixa do mapa: 0..2115 (inclui linha compartilhada 2111.8); legenda: 2115..2594

src = fitz.open(SRC)
sp = src[0]
W, H = sp.rect.width, sp.rect.height          # 2594.0 x 1984.0
assert abs(W - 2594.0) < 1 and abs(H - 1984.0) < 1, (W, H)
clip_map = fitz.Rect(0, 0, X_CUT, H)
clip_car = fitz.Rect(X_CUT, 0, W, H)
pag_w = H + (W - X_CUT)                        # 1984 + 479 = 2463
pag_h = max(X_CUT, H)                          # 2115
DX = H - X_CUT                                 # -131
print(f"origem {W:.1f}x{H:.1f} -> derivado {pag_w:.1f}x{pag_h:.1f}")

# seta N.M. apontando p/ a direita na folha (= norte da grade impressa);
# estrela (2476.9,1517.2)-(2528.2,1573.0) + rotulo N.M. geometrico ate ~x 2560
clip_seta = fitz.Rect(2472, 1512, 2566, 1577)
branco   = fitz.Rect(2342, 1513, 2433, 1577)   # em coords do derivado

def construir(rot_map):
    doc = fitz.open()
    page = doc.new_page(width=pag_w, height=pag_h)
    page.show_pdf_page(fitz.Rect(0, 0, H, X_CUT), src, 0, clip=clip_map, rotate=rot_map)
    page.show_pdf_page(fitz.Rect(H, 0, pag_w, H), src, 0, clip=clip_car, rotate=0)
    if rot_map == 90:
        page.draw_line(fitz.Point(H, 1.2), fitz.Point(H, 1958.7), color=(0, 0, 0), width=0.72)
        page.draw_rect(branco, color=None, fill=(1, 1, 1))
        cx0, cy0, cx1, cy1 = clip_seta
        ccx, ccy = (cx0 + cx1) / 2 + DX, (cy0 + cy1) / 2
        larg, alt = cy1 - cy0, cx1 - cx0
        dest = fitz.Rect(ccx - larg / 2, ccy - alt / 2, ccx + larg / 2, ccy + alt / 2)
        page.show_pdf_page(dest, src, 0, clip=clip_seta, rotate=90)
    return doc

def validar(doc):
    page = doc[0]
    words = page.get_text("words")
    e279 = [w for w in words if w[4].strip() == "E=279.000"]
    n392 = [w for w in words if w[4].strip() == "N=7.392.000"]
    leg  = [w for w in words if w[4] == "LEGENDA"]
    per  = [w for w in words if w[4].startswith("3(5")]
    ok_e   = any(200 < w[0] < 260 and 1990 < w[1] < 2060 for w in e279)
    ok_n   = any(w[0] > 1850 and w[1] > 1950 for w in n392)
    ok_leg = any(w[0] > 1984 and (w[2] - w[0]) > (w[3] - w[1]) for w in leg)
    ok_per = any(w[0] > 1984 and 1700 < w[1] < 1900 for w in per)
    return ok_e and ok_n and ok_leg and ok_per, \
           (ok_e, ok_n, ok_leg, ok_per, len(words)), (e279, n392, leg, per)

escolha = None
for rot in (90, 270):
    doc = construir(rot)
    ok, det, amostra = validar(doc)
    print(f"rotate={rot}: {det}")
    if ok:
        escolha = rot
        doc.set_metadata({
            "title": "CARTA IV - Perimetro Sao Roque: Zonas Urbanas / Macrozonas de Consolidacao Urbana - PDE da Estancia Turistica de Sao Roque 2005/2006 - DERIVADO DE LEITURA orientado ao norte",
            "author": "Prefeitura da Estancia Turistica de Sao Roque - Departamento de Planejamento e Meio Ambiente (prancha original); orientacao ao norte por derivacao digital (Mistral Vibe)",
            "subject": "Derivado de leitura do arquivo fontes_externas/cartas_vigente_2006/Carta IV (P_Macrozonas Sede) mod-Layout1.pdf: bloco do mapa girado 90 graus anti-horario (norte para cima, leste a direita), carimbo e legenda mantidos horizontais, seta N.M. recolocada apontando para o norte da grade. Zonas urbanas do Perimetro Sao Roque (ZUR-bd, ZUR-md, ZUR-ad, ZUC, ZUI, ZUPA, ZUCA, ZUCAe, ZUCV). Georreferencia confirmada pela grade UTM impressa (E=279.000-284.000 / N=7.392.000-7.399.000, 1:10.000) contra o territorio municipal oficial. Texto CAD da prancha e parcialmente ilegivel na camada de texto (ler pela renderizacao). Nao substitui o original.",
            "keywords": "Sao Roque, PDM 2006, zonas urbanas, Perimetro Sao Roque, Carta IV, ZUPA, ZUR, ZUC, UTM 23S, derivado de leitura",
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
print("E=279.000 em:", [(round(w[0]), round(w[1])) for w in words if w[4].strip() == "E=279.000"])
print("N=7.392.000 em:", [(round(w[0]), round(w[1])) for w in words if w[4].strip() == "N=7.392.000"])
print("N=7.399.000 em:", [(round(w[0]), round(w[1])) for w in words if w[4].strip() == "N=7.399.000"])
print("LEGENDA em:", [(round(w[0]), round(w[1]), w[4]) for w in words if w[4] == "LEGENDA"])
print("total words:", len(words))
