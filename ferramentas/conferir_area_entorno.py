"""Confere as tabelas de uso do solo e uma amostra da carta 5.4.3-1, sem gerar perímetros."""
import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path

import pymupdf
from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / "documentos_processados"
CARTA = "anexo-5-4-3-1-classificacao-de-uso-e-ocupacao-do-solo-no-entorno-ate-500-metros-do-pnmsr-referente-ao-ano-de-2021"
EDICAO = "ae27e4a8545ebd82f658bf20ac9c179132257cd4261e2ca1810e0d78b5b5d2af"


def conferir_tabela(pagina, colunas, cabecalhos):
    arquivo = PROC / "tabelas" / f"relatorio-tecnico__p{pagina}__tr1.csv"
    with arquivo.open(encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.reader(f))
    for coluna in colunas:
        valores = [Decimal(linha[coluna].replace(".", "").replace(",", ".")) for linha in linhas[cabecalhos:]]
        soma = sum(valores[:-1])
        print(f"p.{pagina}, coluna {coluna + 1}: soma {soma}, total impresso {valores[-1]}")
        if soma != valores[-1]:
            raise ValueError(f"p.{pagina}: soma diferente do total impresso")


def conferir_carta():
    catalogo = json.loads((PROC / "catalogo.json").read_text(encoding="utf-8"))
    entrada = catalogo["documentos"][CARTA]
    pdf = RAIZ / entrada["arquivo_origem"]
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != EDICAO:
        raise ValueError("Rever o recorte, a grade e a legenda para esta edição da carta")
    with pymupdf.open(pdf) as documento:
        pagina = documento[0]
        marcas = {w[4]: ((w[0] + w[2]) / 2, (w[1] + w[3]) / 2)
                  for w in pagina.get_text("words") if w[4].isdigit()}
        metros_x = 3600 / (marcas["286200"][0] - marcas["282600"][0])
        metros_y = 2000 / (marcas["7395250"][1] - marcas["7397250"][1])
        # Centros dos símbolos de floresta média/avançada, pastagem, pastagem suja e floresta inicial.
        amostras = [(46, 805), (184, 756), (184, 766), (46, 795)]
        simbolos = [d for d in pagina.get_drawings() if d["fill"] and d["rect"].width < 5]
        cores = {tuple(round(c * 255) for c in d["fill"]) for d in simbolos
                 if any(pymupdf.Point(x, y) in d["rect"] for x, y in amostras)}
        if cores != {(38, 115, 0), (205, 205, 102), (228, 245, 0), (170, 255, 0)}:
            raise ValueError("Rever as amostras da legenda e o enquadramento da carta")
        # Coordenadas em pontos do PDF. O recorte interno evita legenda, mapa de localização,
        # escala e logotipos. Pixels de borda suavizados e outras classes ficam fora da contagem.
        recorte = pymupdf.Rect(240, 130, 1070, 565)
        print(f"Carta {entrada['sha256_12']}, grade UTM: {metros_x:.5f} × {metros_y:.5f} m/ponto PDF")
        for zoom in (1, 2, 3):
            pix = pagina.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=recorte, alpha=False)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            contagens = img.getcolors(maxcolors=img.width * img.height)
            pixels = sum(n for n, rgb in contagens if rgb in cores)
            hectares = pixels * metros_x * metros_y / (zoom ** 2 * 10_000)
            print(f"{zoom * 72} dpi: quatro classes no recorte da carta = {hectares:.2f} ha")


if __name__ == "__main__":
    conferir_tabela(153, [1], 1)
    conferir_tabela(155, [1], 1)
    conferir_tabela(156, [1, 3], 2)
    conferir_carta()
