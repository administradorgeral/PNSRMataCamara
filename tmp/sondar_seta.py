import fitz
SRC = "fontes_externas/cartas_vigente_2006/Carta III (P_Macrozonas).dwg alterado-Layout1.pdf"
doc = fitz.open(SRC)
page = doc[0]

REG = fitz.Rect(2450, 1150, 2750, 1400)
print("== drawings que intersectam a regiao da seta ==")
for d in page.get_drawings():
    bb = d["rect"]
    if not bb.intersects(REG): continue
    print(f"  type={d['type']} fill={d.get('fill')} color={d.get('color')} w={d.get('width')} bbox=({bb.x0:.1f},{bb.y0:.1f},{bb.x1:.1f},{bb.y1:.1f}) itens={len(d['items'])}")
    if bb.width < 120 and bb.height < 120:
        for it in d["items"][:8]:
            print("     ", it[0], [f"({p.x:.1f},{p.y:.1f})" if hasattr(p,'x') else p for p in it[1:3]] if it[0]=="l" else it[1:3])

print("\n== imagens na pagina ==")
for img in page.get_images(full=True):
    xref = img[0]
    try:
        bbox = page.get_image_bbox(img)
        print(f"  xref={xref} bbox=({bbox.x0:.1f},{bbox.y0:.1f},{bbox.x1:.1f},{bbox.y1:.1f})")
    except Exception as e:
        print(f"  xref={xref} erro bbox: {e}")

print("\n== get_drawings(extended) na regiao ==")
try:
    for d in page.get_drawings(extended=True):
        bb = d.get("rect")
        if bb is None: continue
        if not bb.intersects(REG): continue
        print(f"  level={d.get('level')} type={d['type']} bbox=({bb.x0:.1f},{bb.y0:.1f},{bb.x1:.1f},{bb.y1:.1f})")
except Exception as e:
    print("  erro extended:", e)

# render da regiao em zoom alto para conferir
pix = page.get_pixmap(matrix=fitz.Matrix(3, 3), clip=REG)
pix.save("tmp/cartaIII-seta-zoom.png")
print("\nrender salvo: tmp/cartaIII-seta-zoom.png")
