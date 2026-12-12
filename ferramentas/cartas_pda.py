"""Cartas municipais de contexto. Não produz classes nem polígonos por ponto."""
import json
import re
from hashlib import sha256
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pymupdf
import yaml
from PIL import Image
from pyproj import CRS, Transformer

RAIZ = Path(__file__).resolve().parents[1]
FONTES = RAIZ / "fontes_externas"
PUBLICO = RAIZ / "publico"
PARA_WEB = Transformer.from_crs(31983, 3857, always_xy=True)
PARA_GRAUS = Transformer.from_crs(3857, 4326, always_xy=True)
PARA_UTM = Transformer.from_crs(3857, 31983, always_xy=True)


def grade(pg, escala):
    """Ajustar pela grade impressa e testar contra os quatro cantos do primeiro VP."""
    doc = pg.parent
    vp = doc.xref_get_key(pg.xref, "VP")[1]
    medida = int(re.search(r"Measure\s+(\d+)", vp)[1])
    gcs = int(doc.xref_get_key(medida, "GCS")[1].split()[0])
    crs = CRS.from_wkt(doc.xref_get_key(gcs, "WKT")[1])
    if (crs.to_epsg() != 31983 or doc.xref_get_key(medida, "LPTS")[1] != "[0 1 0 0 1 0 1 1]"
            or escala not in pg.get_text() or pg.rotation):
        raise ValueError("Rever CRS, orientação ou escala da carta")
    coords = np.fromstring(doc.xref_get_key(medida, "GPTS")[1].strip("[]"), sep=" ").reshape(4, 2)
    trans = Transformer.from_crs(4674, crs, always_xy=True)
    e, n = trans.transform(coords[:, 1], coords[:, 0])
    x0, y0, x1, y1 = map(float, re.search(r"BBox\[([^\]]+)", vp)[1].split())
    y0, y1 = pg.rect.height-y0, pg.rect.height-y1
    controles = [{}, {}]
    for x, y, xx, yy, palavra, *_ in pg.get_text("words"):
        valor = palavra.split(",")[0]
        # A exportação do mapa de declividade duplica alguns rótulos.
        if re.fullmatch(r"(\d{6,7})\1", valor):
            valor = valor[:len(valor)//2]
        if not valor.isdigit():
            continue
        v = int(valor)
        u, t = (x+xx)/2, (y+yy)/2
        if 260000 < v < 310000 and x0 < u < x1 and min(abs(t-y0), abs(t-y1)) < 24:
            controles[0].setdefault(v, []).append(u)
        if 7380000 < v < 7415000 and y0 < t < y1 and min(abs(u-x0), abs(u-x1)) < 24:
            controles[1].setdefault(v, []).append(t)
    ajustes, residuos = [], []
    for marcas in controles:
        if len(marcas) < 2:
            raise ValueError("Grade insuficiente")
        pos = [np.median(itens) for itens in marcas.values()]
        a, b = np.polyfit(pos, list(marcas), 1)
        residuos.extend(abs(a*p+b-v) for v, pontos in marcas.items() for p in pontos)
        ajustes.append((a, b))
    (ae, be), (an, bn) = ajustes
    de = ae*np.array([x0, x0, x1, x1])+be-e
    dn = an*np.array([y1, y0, y0, y1])+bn-n
    erro = np.hypot(de, dn).max()
    nominal = int(escala.split(":")[1].replace(".", ""))*.0254/72
    if (abs(ae/nominal-1) > .01 or abs(-an/nominal-1) > .01
            or max(residuos) > 10 or erro > 15):
        raise ValueError(f"Rever grade e cantos de {doc.name}: {max(residuos):.1f} e {erro:.1f} m")
    controle = {"leste": len(controles[0]), "norte": len(controles[1]),
                "residuo_m": round(float(max(residuos)), 2), "cantos_m": round(float(erro), 2)}
    return pymupdf.Rect(x0, y0, x1, y1), (ae, be, an, bn), controle


def renderizar(pg, rect, zoom):
    pix = pg.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=rect)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples), pix.x, pix.y


def projetar(pg, quadro, ajuste, destino):
    """Remapear a carta para o plano do Leaflet, inclusive a convergência meridiana."""
    ae, be, an, bn = ajuste
    x, y = PARA_WEB.transform(*zip(*[(ae*p.x+be, an*p.y+bn) for p in
                                       (quadro.tl, quadro.bl, quadro.br, quadro.tr)]))
    oeste, sul = PARA_GRAUS.transform(min(x), min(y))
    leste, norte = PARA_GRAUS.transform(max(x), max(y))
    if not (oeste < -47.11 < leste and sul < -23.53 < norte):
        raise ValueError("Carta fora da região do parque")
    dx, dy = max(x)-min(x), max(y)-min(y)
    escala = 2048/max(dx, dy)
    largura, altura = round(dx*escala), round(dy*escala)
    # Suprimir só a moldura externa. Os traços sobre a pintura permanecem.
    zoom = 3200/max(quadro.width, quadro.height)
    img, ox, oy = renderizar(pg, quadro + (2, 2, -2, -2), zoom)
    # Cada quadrilátero usa quatro pontos transformados de Web Mercator para o PDF.
    grade = []
    for a in range(0, largura, 64):
        for b in range(0, altura, 64):
            c, d = min(a+64, largura), min(b+64, altura)
            pts = []
            for u, v in ((a,b), (a,d), (c,d), (c,b)):
                e, n = PARA_UTM.transform(min(x)+u*dx/largura, max(y)-v*dy/altura)
                pts.extend(((e-be)/ae*zoom-ox, (n-bn)/an*zoom-oy))
            grade.append(((a,b,c,d), tuple(pts)))
    imagem = img.transform((largura, altura), Image.Transform.MESH, grade,
                           resample=Image.Resampling.BILINEAR, fillcolor="white")
    imagem.save(destino, quality=93, method=5)
    return dict(oeste=oeste, sul=sul, leste=leste, norte=norte)


def gerar_cartas_pda():
    config = yaml.safe_load((RAIZ / "territorio/cartas-pda.yaml").read_text("utf-8"))
    manifesto = json.loads((FONTES / "MANIFESTO.json").read_text("utf-8"))
    fontes = [a for a in manifesto["arquivos"] if a["arquivo"].startswith("pda-2019/")]
    pasta = PUBLICO / "mapas/pda-2019"
    pasta.mkdir(parents=True, exist_ok=True)
    cartas, vistos = [], set()
    for item in config:
        fonte, = [a for a in fontes if Path(a["arquivo"]).name.startswith(item["arquivo"])]
        pdf = FONTES / fonte["arquivo"]
        if (fonte["paginas"] != 1 or sha256(pdf.read_bytes()).hexdigest() != fonte["sha256"]
                or fonte["sha256"] in vistos):
            raise ValueError(f"Verificar edição, páginas ou duplicação de {pdf}")
        vistos.add(fonte["sha256"])
        slug = "pda-" + item["id"]
        dados = {k: v for k, v in item.items() if k not in ("arquivo", "legenda", "id")}
        dados.update(id=slug, arquivo=fonte["arquivo"], bytes=fonte["bytes"], sha256=fonte["sha256"],
                     pdf="fontes/referencias/"+quote(fonte["arquivo"]), tipo="carta-pda")
        with pymupdf.open(pdf) as doc:
            pg = doc[0]
            mini, _, _ = renderizar(pg, pg.rect, 480/max(pg.rect.width, pg.rect.height))
            mini.save(pasta / f"{slug}-folha.webp", quality=82)
            dados["folha"] = f"mapas/pda-2019/{slug}-folha.webp"
            if "legenda" in item:
                quadro, ajuste, controle = grade(pg, item["escala"])
                ll = projetar(pg, quadro, ajuste, pasta / f"{slug}.webp")
                proporcao = pg.rect.width/680
                legenda = pymupdf.Rect([v*proporcao for v in item["legenda"]])
                img, _, _ = renderizar(pg, legenda, 760/legenda.width)
                img.save(pasta / f"{slug}-legenda.webp", lossless=True)
                dados.update(imagem=f"mapas/pda-2019/{slug}.webp",
                             simbolos=f"mapas/pda-2019/{slug}-legenda.webp",
                             titulo=f"PDA 2019 · Anexo {item['anexo']} · {item['escala']}",
                             georef={"latlon": ll, "metodo": "grade-utm-impressa",
                                     "controle": controle, "confianca": "contexto municipal"})
                print(slug, controle)
        cartas.append(dados)
    if len(set(c["id"] for c in cartas)) != len(cartas):
        raise ValueError("Identificador repetido no catálogo do PDA")
    return cartas
