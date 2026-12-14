import fitz

SRC = "fontes_externas/cartas_vigente_2006/cartaVIII.pdf"
DST = "documentos_processados/mapas/carta-VIII-aeias-interesse-ambiental-norte-up.pdf"
X_CUT = 1904.0   # faixa do mapa: 0..1904 (inclui linha compartilhada 1900.2); legenda: 1904..2383.9

src = fitz.open(SRC)
sp = src[0]
W, H = sp.rect.width, sp.rect.height          # 2383.9 x 1683.8
assert abs(W - 2383.9) < 1 and abs(H - 1683.8) < 1, (W, H)
clip_map = fitz.Rect(0, 0, X_CUT, H)
clip_car = fitz.Rect(X_CUT, 0, W, H)
pag_w = H + (W - X_CUT)                        # 1683.8 + 479.9 = 2163.7
pag_h = max(X_CUT, H)                          # 1904
DX = H - X_CUT                                 # -220.2
print(f"origem {W:.1f}x{H:.1f} -> derivado {pag_w:.1f}x{pag_h:.1f}")

# seta N.M. apontando p/ a direita na folha (= norte da grade impressa);
# estrela (2265.3,1216.6)-(2316.4,1272.4) + rotulo N.M. (2318.3-2323.8, 1235.4-1253.2)
clip_seta = fitz.Rect(2261, 1213, 2328, 1276)
branco   = fitz.Rect(2041, 1209, 2108, 1281)   # em coords do derivado

def construir(rot_map):
    doc = fitz.open()
    page = doc.new_page(width=pag_w, height=pag_h)
    page.show_pdf_page(fitz.Rect(0, 0, H, X_CUT), src, 0, clip=clip_map, rotate=rot_map)
    page.show_pdf_page(fitz.Rect(H, 0, pag_w, H), src, 0, clip=clip_car, rotate=0)
    if rot_map == 90:
        page.draw_line(fitz.Point(H, 23.4), fitz.Point(H, 1659.4), color=(0, 0, 0), width=0.72)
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
    e274 = [w for w in words if w[4].strip() == "274.000"]
    n384 = [w for w in words if w[4].strip() == "7.384.000"]
    leg  = [w for w in words if w[4] == "LEGENDA"]
    aeia4 = [w for w in words if w[4] == "AEIA" and 715 < w[0] < 745 and 930 < w[1] < 1000]
    mata  = [w for w in words if w[4] == "Mata" and 725 < w[0] < 755 and 925 < w[1] < 1000]
    ita   = [w for w in words if "ITAPEVI" in w[4].upper() and 1500 < w[0] < 1700]
    ok_e   = any(100 < w[0] < 400 and 40 < w[1] < 200 for w in e274)
    ok_n   = any(w[0] > 1550 and w[1] > 1550 for w in n384)
    ok_leg = any(w[0] > 1683.8 and (w[2] - w[0]) > (w[3] - w[1]) for w in leg)
    ok_ae  = bool(aeia4) and bool(mata)
    return ok_e and ok_n and ok_leg and ok_ae and bool(ita), \
           (ok_e, ok_n, ok_leg, ok_ae, bool(ita), len(words)), (e274, n384, leg, aeia4, mata, ita)

escolha = None
for rot in (90, 270):
    doc = construir(rot)
    ok, det, amostra = validar(doc)
    print(f"rotate={rot}: {det}")
    if ok:
        escolha = rot
        doc.set_metadata({
            "title": "CARTA VIII - Areas de Interesse Ambiental, de Urbanizacao e Social (AEIA, AEIU, AEIS) - PDE da Estancia Turistica de Sao Roque 2005/2006 - DERIVADO DE LEITURA orientado ao norte",
            "author": "Prefeitura da Estancia Turistica de Sao Roque - Departamento de Planejamento e Meio Ambiente (prancha original); orientacao ao norte por derivacao digital (Mistral Vibe)",
            "subject": "Derivado de leitura do arquivo fontes_externas/cartas_vigente_2006/cartaVIII.pdf: bloco do mapa girado 90 graus anti-horario (norte para cima, leste a direita), carimbo e legenda mantidos horizontais, seta N.M. recolocada apontando para o norte da grade. Mapa das AEIAs (11), AEIUs (5) e AEISs (3) da LC 39/2006; a gleba do PNMSR Mata da Camara aparece pintada na classe AEIA e rotulada 'AEIA 4 - Mata da Camara'. Georreferencia confirmada pela grade UTM impressa (E 274.000-298.000 / N 7.384.000-7.412.000, UTM 23S, 1:50.000) contra o territorio municipal oficial. Nao substitui o original.",
            "keywords": "Sao Roque, PDM 2006, LC 39/2006, AEIA, AEIU, AEIS, Mata da Camara, Carta VIII, UTM 23S, derivado de leitura",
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
print("AEIA4/Mata na gleba:", [(round(w[0]), round(w[1]), w[4]) for w in words if 715 < w[0] < 755 and 925 < w[1] < 1000])
