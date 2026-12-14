import fitz

SRC = "fontes_externas/cartas_vigente_2006/carta I.pdf"
DST = "documentos_processados/mapas/carta-I-macrozoneamento-ambiental-norte-up.pdf"
X_CUT = 1830.0

src = fitz.open(SRC)
sp = src[0]
W, H = sp.rect.width, sp.rect.height          # 2383.9 x 1683.8
clip_map = fitz.Rect(0, 0, X_CUT, H)
clip_car = fitz.Rect(X_CUT, 0, W, H)
pag_w = H + (W - X_CUT)                        # 1683.8 + 553.9
pag_h = max(X_CUT, H)                          # 1830
print(f"origem {W:.1f}x{H:.1f} -> derivado {pag_w:.1f}x{pag_h:.1f}")

def construir(rot_map):
    doc = fitz.open()
    page = doc.new_page(width=pag_w, height=pag_h)
    # mapa girado (norte-up), canto superior esquerdo
    page.show_pdf_page(fitz.Rect(0, 0, H, X_CUT), src, 0, clip=clip_map, rotate=rot_map)
    # carimbo/legenda sem rotacao, alinhado ao topo
    page.show_pdf_page(fitz.Rect(H, 0, pag_w, H), src, 0, clip=clip_car, rotate=0)
    if rot_map == 90:
        # a seta do norte (N.M.) foi desenhada com o bloco do mapa (apontava p/ a direita
        # na folha); o corte a deixou na faixa do carimbo: ocultar ali e recolocar girada,
        # apontando para cima, no mesmo lugar
        clip_seta = fitz.Rect(2238, 1212, 2314, 1282)
        page.draw_rect(fitz.Rect(2085, 1205, 2175, 1290), color=None, fill=(1, 1, 1))
        cx0, cy0, cx1, cy1 = clip_seta
        larg, alt = cy1 - cy0, cx1 - cx0
        ccx, ccy = (cx0 + cx1) / 2 - 146.2, (cy0 + cy1) / 2
        dest = fitz.Rect(ccx - larg / 2, ccy - alt / 2, ccx + larg / 2, ccy + alt / 2)
        page.show_pdf_page(dest, src, 0, clip=clip_seta, rotate=90)
    return doc

def validar(doc):
    page = doc[0]
    words = page.get_text("words")
    ib = [w for w in words if "IBIUNA" in w[4].upper()]
    pf = [w for w in words if w[4].upper() in ("LEGENDA", "CONVENÇÕES", "GRÁFICA")]
    ok_ib = any(w[0] < 1600 and w[1] > 1400 for w in ib)
    ok_pf = any(w[0] > 1600 and (w[2] - w[0]) > (w[3] - w[1]) for w in pf)
    ne = [w for w in words if w[4].strip() == "298.000"]
    ok_ne = any(w[0] > w[1] + 500 for w in ne)  # topo do mapa girado: x grande, y pequeno
    return ok_ib and ok_pf and ok_ne, (ok_ib, ok_pf, ok_ne), (ib[:2], pf[:2])

escolha = None
for rot in (270, 90):
    doc = construir(rot)
    ok, det, amostra = validar(doc)
    print(f"rotate={rot}: {det} {amostra}")
    if ok:
        escolha = rot
        doc.set_metadata({
            "title": "CARTA I - Macrozoneamento Ambiental do Municipio - PDE da Estancia Turistica de Sao Roque 2005/2006 - DERIVADO DE LEITURA orientado ao norte",
            "author": "Prefeitura da Estancia Turistica de Sao Roque - Departamento de Planejamento e Meio Ambiente (prancha original); orientacao ao norte por derivacao digital (Mistral Vibe)",
            "subject": "Derivado de leitura do arquivo fontes_externas/cartas_vigente_2006/carta I.pdf: bloco do mapa girado 90 graus anti-horario (norte para cima, leste a direita), carimbo e legenda mantidos horizontais. Georreferencia confirmada pela grade UTM impressa (E 274.000-298.000 / N 7.384.000-7.410.000, SAD69/SIRGAS UTM 23S, 1:50.000) contra o territorio municipal oficial. Nao substitui o original.",
            "keywords": "Sao Roque, PDM 2006, macrozoneamento ambiental, Carta I, UTM 23S, derivado de leitura",
            "creator": "pymupdf show_pdf_page (rotacao 90 anti-horaria do bloco de mapa)",
        })
        doc.save(DST, garbage=3, deflate=True)
        print(f"SALVO com rotate={rot}: {DST}")
        break

if escolha is None:
    raise SystemExit("nenhum rotate passou na validacao")

# conferencia final: reabrir, render e extrair
chk = fitz.open(DST)
p = chk[0]
print(f"conferencia: paginas={chk.page_count} rect={p.rect}")
pix = p.get_pixmap(matrix=fitz.Matrix(0.55, 0.55))
pix.save("tmp/pdfs/carta-I-derivado-conferencia.png")
words = p.get_text("words")
print("IBIUNA em:", [ (round(w[0]), round(w[1])) for w in words if "IBIUNA" in w[4].upper() ][:3])
print("LEGENDA/CONVENCOES em:", [ (round(w[0]), round(w[1]), w[4]) for w in words if w[4].upper() in ("LEGENDA","CONVENÇÕES","GRÁFICA") ][:4])
print("total words:", len(words))
