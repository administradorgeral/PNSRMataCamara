"""Audita a folha municipal do PDA. Não reclassifica cores nem recorta setores."""
from collections import Counter
from decimal import Decimal
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image
import pymupdf
from pyproj import CRS, Transformer
from cartas_pda import grade as grade_camara

PDA = Path(__file__).resolve().parents[1] / "fontes_externas/pda-2019"
MAPA = PDA / "Mapa Fragilidade Potencial.pdf"
EDICAO = "fb117ea8195fadf37ae6f8cfd6905a9e92cd6a721081cee31e1bd1159e50e75a"
CLASSES = ("Muito fraca", "Fraca", "Média", "Forte", "Muito forte")
HECTARES = ("3292,23", "3,57", "5862,86", "16754,37", "4796,49")
PERCENTUAIS = ("10,72", "0,02", "19,10", "54,55", "15,61")


def dec(s):
    return Decimal(s.replace(".", "").replace(",", "."))


def quadro(pagina, anexada):
    with pymupdf.open(PDA / "pda-2019-texto-integral.pdf") as relatorio:
        for pg in (pagina, relatorio[111]):
            texto = " ".join(pg.get_text().split()).replace(".", "").lower()
            for nome, ha, pct in zip(CLASSES, HECTARES, PERCENTUAIS):
                if f"{nome.lower()} {ha} {pct}" not in texto:
                    raise ValueError(f"Rever a linha {nome} em {pg.parent.name}")
    texto = " ".join(anexada.get_text().split()).replace(".", "").lower()
    for nome, indice in zip(CLASSES, (0, 1, 3, 2, 4)):
        if f"{nome.lower()} {HECTARES[indice]} {PERCENTUAIS[indice]}" not in texto:
            raise ValueError(f"Rever linha {nome} no arquivo 126211")
    print("Troca confirmada nas linhas Média e Forte da tabela da Câmara")
    total = sum(map(dec, HECTARES))
    soma = sum(map(dec, PERCENTUAIS))
    if total != dec("30709,52") or soma != 100:
        raise ValueError("Conferir os totais")
    print(f"Quadro municipal: {total} ha e {soma}% impressos")
    print("Percentuais recalculados:", [f"{100*dec(x)/total:.2f}" for x in HECTARES])


def grade(pg):
    # Primeiro viewport = município. O segundo é o mapa de localização no estado.
    doc = pg.parent
    crs = CRS.from_wkt(doc.xref_get_key(55, "WKT")[1])
    if crs.to_epsg() != 31983 or "/Measure 56 0 R" not in doc.xref_get_key(pg.xref, "VP")[1]:
        raise ValueError("Rever o enquadramento municipal")
    gpts = np.fromstring(doc.xref_get_key(56, "GPTS")[1].strip("[]"), sep=" ").reshape(4, 2)
    e, n = Transformer.from_crs(4674, crs, always_xy=True).transform(gpts[:, 1], gpts[:, 0])
    quadro = pymupdf.Rect(29.76078, 35.03882, 1693.0042, 1649.7008)
    linhas = [d["rect"] for d in pg.get_cdrawings() if d["type"] == "s"]
    xx = sorted(a for a, b, c, d in linhas if c == a and d-b > 1400)
    yy = sorted((b for a, b, c, d in linhas if d == b and c-a > 1400), reverse=True)
    erros, escalas = [], []
    for pts, valores, inicio, fim, cantos in (
        (xx, range(275000, 300001, 5000), quadro.x0, quadro.x1, e),
        (yy, range(7385000, 7405001, 5000), quadro.y1, quadro.y0, n),
    ):
        a, b = np.polyfit(pts, valores, 1)
        erros.extend(abs(a*np.array(pts)+b-valores))
        erros.extend(abs(a*np.array([inicio, fim])+b-[min(cantos), max(cantos)]))
        escalas.append(abs(a))
    print(f"EPSG:31983, maior diferença grade/cantos: {max(erros):.2f} m")
    if max(erros) > 10:  # 0,2 mm a 1:50.000, controle interno, sem precisão fundiária
        raise ValueError("Divergência da grade ou dos cantos do PDF")
    return quadro, escalas[0]*escalas[1]/10000


def conferir_cores(pg, recorte, ha_por_ponto, camara=False):
    # Mesma renderização para legenda e cores. No arquivo 126211, a chave
    # de cores ocupa uma área em branco a nordeste, dentro da moldura.
    x, ys = (1338, (270, 300, 329, 361, 390)) if camara else (1840, (548, 577, 606, 638, 668))
    legenda = pg.get_pixmap(clip=pymupdf.Rect(x-5, ys[0]-5, x+5, ys[-1]+5))
    cores = [legenda.pixel(x-legenda.x, y-legenda.y) for y in ys]
    if len(set(cores)) != 5 or (255, 255, 255) in cores:
        raise ValueError("Rever posições das amostras")
    print("Cores da legenda:", cores)
    for zoom in (1, 2, 4):
        pix = pg.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=recorte)
        if camara:
            pix.set_rect(pymupdf.IRect(1270*zoom, 150*zoom, 1585*zoom, 430*zoom), (255,255,255))
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        contagem = Counter({rgb: n for n, rgb in img.getcolors(4096)})
        ns = np.array([contagem[cor] for cor in cores])
        if min(ns) <= 0:
            raise ValueError("Cor da legenda não encontrada")
        areas = ns*ha_por_ponto/zoom**2
        print(f"{72*zoom} dpi: {areas.sum():.2f} ha coloridos; proporções sobre as cinco cores")
        for nome, area, proporcao in zip(CLASSES, areas, ns/ns.sum()):
            print(f"  {nome}: {area:.2f} ha, {100*proporcao:.3f}%")


if __name__ == "__main__":
    if hashlib.sha256(MAPA.read_bytes()).hexdigest() != EDICAO:
        raise ValueError("A análise depende da edição, da legenda e dos enquadramentos verificados")
    pymupdf.TOOLS.set_aa_level(0)
    outra = PDA / "camara-7-3-1-1-fragilidade-potencial.pdf"
    if hashlib.sha256(outra.read_bytes()).hexdigest() != "b9670066f82b0273069f7bdaf5b9fb44b90e7395dbd61b2b1840a93dd89246bd":
        raise ValueError("Rever a edição da Câmara")
    with pymupdf.open(MAPA) as doc, pymupdf.open(outra) as camara:
        pg, anexa = doc[0], camara[0]
        quadro(pg, anexa)
        print(MAPA.name)
        conferir_cores(pg, *grade(pg))
        recorte, (a, _, c, _), controle = grade_camara(anexa, "1:50.000")
        print(outra.name, controle)
        conferir_cores(anexa, recorte, abs(a*c)/10000, camara=True)
