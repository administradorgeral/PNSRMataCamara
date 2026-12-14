import fitz, re
ARQS = [
 "fontes_externas/cartas_vigente_2006/Carta IV (P_Macrozonas Sede) mod-Layout1.pdf",
 "fontes_externas/cartas_vigente_2006/Carta V (P_Macrozonas Mailasqui)-Layout1 (1).pdf",
 "fontes_externas/cartas_vigente_2006/Carta VI (P_Macrozonas SJo\u00c6oNovo) Emenda 30-Layout1.pdf",
 "fontes_externas/cartas_vigente_2006/Carta VII (P_Macrozonas Canguera) REV-Layout1.pdf",
]
reE = re.compile(r"^\d{3}\.\d{3}$")
reN = re.compile(r"^7\.\d{3}\.\d{3}$")
for ARQ in ARQS:
    print("=" * 100)
    print(ARQ.split("/")[-1])
    doc = fitz.open(ARQ)
    p = doc[0]
    print(f"  paginas={doc.page_count} rect={p.rect.width:.1f}x{p.rect.height:.1f} rotate={p.rotation}")
    words = p.get_text("words")
    print(f"  words={len(words)}")
    e_ws = [(w[0], w[1], w[2], w[3], w[4]) for w in words if reE.match(w[4])]
    n_ws = [(w[0], w[1], w[2], w[3], w[4]) for w in words if reN.match(w[4])]
    print(f"  rotulos E={len(e_ws)} N={len(n_ws)}")
    if e_ws:
        xs = [w[0] for w in e_ws]; ys = [w[1] for w in e_ws]
        print(f"    E x {min(xs):.1f}-{max(xs):.1f}  y {min(ys):.1f}-{max(ys):.1f}  valores {sorted(set(w[4] for w in e_ws))[:4]}...")
        # orientacao do texto E (horizontal se largura>altura)
        horiz = sum(1 for w in e_ws if (w[2]-w[0]) > (w[3]-w[1]))
        print(f"    E texto horizontal: {horiz}/{len(e_ws)}")
    if n_ws:
        xs = [w[0] for w in n_ws]; ys = [w[1] for w in n_ws]
        print(f"    N x {min(xs):.1f}-{max(xs):.1f}  y {min(ys):.1f}-{max(ys):.1f}  valores {sorted(set(w[4] for w in n_ws))[:4]}...")
        horiz = sum(1 for w in n_ws if (w[2]-w[0]) > (w[3]-w[1]))
        print(f"    N texto horizontal: {horiz}/{len(n_ws)}")
    # linhas vermelhas da grade
    vermh, vermv = [], []
    for d in p.get_drawings():
        c = d.get("color")
        if c and abs(c[0]-1) < 0.1 and c[1] < 0.2 and c[2] < 0.2:
            bb = d["rect"]
            if bb.width > 500: vermh.append(round(bb.y0, 1))
            elif bb.height > 500: vermv.append(round(bb.x0, 1))
    vermh = sorted(set(vermh)); vermv = sorted(set(vermv))
    if vermh: print(f"  grid h (E) ys {vermh[0]}..{vermh[-1]} n={len(vermh)} esp={round((vermh[-1]-vermh[0])/(len(vermh)-1),1) if len(vermh)>1 else 0}")
    if vermv: print(f"  grid v (N) xs {vermv[0]}..{vermv[-1]} n={len(vermv)} esp={round((vermv[-1]-vermv[0])/(len(vermv)-1),1) if len(vermv)>1 else 0}")
    # vizinhos
    VIZ = ["ITU","ARACARIGUAMA","ARAÇARIGUAMA","ITAPEVI","MAIRINQUE","IBIUNA","IBIÚNA","VARGEM","COTIA","PIRA","SÃO PAULO","SAO PAULO","EMBU"]
    for w in words:
        t = w[4].upper()
        for v in VIZ:
            if v in t:
                print(f"    vizinho {t!r} em ({w[0]:.0f},{w[1]:.0f})")
                break
    # N.M. e rosa: poligonos pretos pequenos + palavra N.M.
    nm = [w for w in words if w[4].strip() == "N.M."]
    if nm: print(f"  palavra N.M.: {[(round(w[0],1), round(w[1],1)) for w in nm]}")
    # LEGENDA
    leg = [w for w in words if w[4] == "LEGENDA"]
    if leg: print(f"  LEGENDA em {[(round(w[0],1), round(w[1],1)) for w in leg]}")
    # ESCALA
    esc = [w for w in words if "ESCALA" in w[4].upper()]
    if esc: print(f"  ESCALA em {[(round(w[0],1), round(w[1],1), w[4]) for w in esc]}")
    # carimbo: ultimas linhas de texto
    linhas = {}
    for x0,y0,x1,y1,t,*_ in words:
        k = round(y0/8)
        linhas.setdefault(k, []).append((x0,t))
    chaves = [k for k in sorted(linhas) if any(u in " ".join(t for _,t in sorted(linhas[k])).upper() for u in ("TÍTULO","TITULO","PLANO DIRETOR","ESCALA","DESENH","PROJETO","FONTE"))]
    for k in chaves[:8]:
        txt = " ".join(t for _,t in sorted(linhas[k]))[:100]
        print(f"    carimbo y~{k*8}: {txt}")
    doc.close()
