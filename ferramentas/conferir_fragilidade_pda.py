"""Audita a folha municipal do PDA. Não reclassifica cores nem recorta setores."""
from collections import Counter
from decimal import Decimal
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image
import pymupdf
from pyproj import CRS, Transformer

PDA = Path(__file__).resolve().parents[1] / "fontes_externas/pda-2019"
MAPA = PDA / "Mapa Fragilidade Potencial.pdf"
EDICAO = "fb117ea8195fadf37ae6f8cfd6905a9e92cd6a721081cee31e1bd1159e50e75a"
CLASSES = ("Muito fraca", "Fraca", "Média", "Forte", "Muito forte")
HECTARES = ("3292,23", "3,57", "5862,86", "16754,37", "4796,49")
PERCENTUAIS = ("10,72", "0,02", "19,10", "54,55", "15,61")


def dec(s):
    return Decimal(s.replace(".", "").replace(",", "."))


def quadro(pagina):
    with pymupdf.open(PDA / "pda-2019-texto-integral.pdf") as relatorio:
        for pg in (pagina, relatorio[111]):
            texto = " ".join(pg.get_text().split()).replace(".", "").lower()
            for nome, ha, pct in zip(CLASSES, HECTARES, PERCENTUAIS):
                if f"{nome.lower()} {ha} {pct}" not in texto:
                    raise ValueError(f"Rever a linha {nome} em {pg.parent.name}")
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


def conferir_cores(pg, recorte, ha_por_ponto):
    # A legenda fica fora do quadro municipal. Usar a mesma renderização para
    # amostras e mapa evita diferenças de um nível na conversão RGB.
    legenda = pg.get_pixmap(clip=pymupdf.Rect(1820, 530, 1868, 685))
    cores = [legenda.pixel(1840-legenda.x, y-legenda.y) for y in (548, 577, 606, 638, 668)]
    if len(set(cores)) != 5 or (255, 255, 255) in cores:
        raise ValueError("Rever posições das amostras")
    print("Cores da legenda:", cores)
    for zoom in (1, 2, 4):
        pix = pg.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=recorte)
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
    with pymupdf.open(MAPA) as doc:
        pg = doc[0]
        quadro(pg)
        conferir_cores(pg, *grade(pg))
