import fitz, re
ARQS = [
 ("IV", "fontes_externas/cartas_vigente_2006/Carta IV (P_Macrozonas Sede) mod-Layout1.pdf"),
 ("V", "fontes_externas/cartas_vigente_2006/Carta V (P_Macrozonas Mailasqui)-Layout1 (1).pdf"),
 ("VI", "fontes_externas/cartas_vigente_2006/Carta VI (P_Macrozonas SJo\u00c6oNovo) Emenda 30-Layout1.pdf"),
 ("VII", "fontes_externas/cartas_vigente_2006/Carta VII (P_Macrozonas Canguera) REV-Layout1.pdf"),
]
for tag, ARQ in ARQS:
    doc = fitz.open(ARQ)
    p = doc[0]
    print("=" * 90)
    print(f"CARTA {tag}  {p.rect.width:.1f}x{p.rect.height:.1f} rot={p.rotation}")
    words = p.get_text("words")
    # todos os tokens com digitos
    nums = [w for w in words if re.search(r"\d{3}", w[4])]
    for w in sorted(nums, key=lambda w: (round(w[1]/20), w[0])):
        print(f"   ({w[0]:7.1f},{w[1]:7.1f}) w={w[2]-w[0]:5.1f} h={w[3]-w[1]:4.1f}  {w[4]!r}")
    # render
    zoom = 0.35
    pix = p.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
    pix.save(f"tmp/carta{tag}-thumb.png")
    print(f"   thumb: tmp/carta{tag}-thumb.png {pix.width}x{pix.height}")
    doc.close()
