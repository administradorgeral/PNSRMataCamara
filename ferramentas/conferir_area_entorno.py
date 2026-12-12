"""Confere as tabelas e a superfície impressa da carta 5.4.3-1. Não exporta geometrias."""
import argparse
import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / "documentos_processados"
CARTA = "anexo-5-4-3-1-classificacao-de-uso-e-ocupacao-do-solo-no-entorno-ate-500-metros-do-pnmsr-referente-ao-ano-de-2021"
EDICAO = "ae27e4a8545ebd82f658bf20ac9c179132257cd4261e2ca1810e0d78b5b5d2af"


def conferir_versao_2021():
    """Confronta as duas transcrições raster com as tabelas nativas da 2ª etapa."""
    arquivo = RAIZ / "fontes_externas/fehidro/ri-246-2025-resposta-semil-contrato-166-2019.pdf"
    if hashlib.sha256(arquivo.read_bytes()).hexdigest() != "be14e1538c8e82f75cde76d3ab8336046c385a5db109163ed029f2765e5d1784":
        raise ValueError("Rever a paginação do processo SEI 001.00006578/2025-16")
    with pymupdf.open(arquivo) as doc:
        for n, esperado in [(15, "Agosto de 2021"), (160, "430,32 hectares"), (163, "165,03 hectares")]:
            if esperado not in " ".join(doc[n-1].get_text().split()):
                raise ValueError(f"Rever a referência ao relatório parcial, PDF p.{n}")
        for anterior, atual, cabecalhos in [(164, 155, 1), (165, 156, 2)]:
            texto = " ".join(doc[anterior-1].get_text().split())
            # A primeira coluna quebra 'sub-bosque' em duas linhas na p.165.
            corpo = texto.split("Relatório 2 etapa PM_PNMSR")[0]
            corpo = corpo[corpo.rindex("Agricultura"):].strip().replace("sub- bosque", "sub-bosque")
            tabela = PROC / "tabelas" / f"relatorio-tecnico__p{atual}__tr1.csv"
            with tabela.open(encoding="utf-8-sig", newline="") as f:
                linhas = list(csv.reader(f))[cabecalhos:]
            if len(linhas) != 16 or corpo != " ".join(" ".join(linha) for linha in linhas).strip():
                raise ValueError(f"Comparar os originais das pp.{anterior} e {atual} antes de interpretar a diferença")
            print(f"Parcial p.{anterior} e relatório p.{atual}: coincidem as 15 classes e o total, em todas as colunas.")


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


def mascara_da_impressao(pagina):
    # A carta distribui a pintura temática em tiras; grade, rios, legenda e logotipos
    # são desenhados separadamente. Decodificar os pixels evita contar esses elementos.
    tiras = [i for i in pagina.get_image_info(xrefs=True) if i["width"] == 11337]
    if len(tiras) != 140:
        raise ValueError("Rever a composição raster da carta")
    primeira = tiras[0]
    origem_x, origem_y = primeira["bbox"][:2]
    sx = primeira["transform"][0] / primeira["width"]
    sy = -primeira["transform"][3] / primeira["height"]
    altura = round((tiras[-1]["bbox"][3] - origem_y) / sy)
    mascara = np.zeros((altura, primeira["width"]), dtype=bool)
    fim = 0
    for i, tira in enumerate(tiras):
        a, b, c, d, x, _ = tira["transform"]
        if (b or c or abs(x - origem_x) > .001 or abs(a / tira["width"] - sx) > .00001
                or abs(-d / tira["height"] - sy) > .00001 or tira["has-mask"]):
            raise ValueError("Escala, orientação ou transparência inesperada")
        linha = round((tira["bbox"][1] - origem_y) / sy)
        if linha != (fim - 1 if i else 0):
            raise ValueError("Tiras desalinhadas ou incompletas")
        pix = pymupdf.Pixmap(pagina.parent, tira["xref"])
        rgb = np.frombuffer(pix.samples_mv, np.uint8).reshape(pix.height, pix.width, 3)
        fim = linha + pix.height
        # A matriz PDF inverte as linhas. A tira pintada depois cobre uma linha da anterior.
        mascara[linha:fim] = np.any(rgb[::-1] != 255, axis=2)
    return mascara, sx, sy


def regioes_da_carta(pintura, vizinhanca):
    conexao = ndimage.generate_binary_structure(2, vizinhanca)
    regioes, _ = ndimage.label(~pintura, structure=conexao)
    h, w = pintura.shape
    fundo, miolo = regioes[0, 0], regioes[h // 2, w // 2]
    if (not fundo or not miolo or miolo == fundo
            or not np.all(regioes[[0, -1], :] == fundo) or not np.all(regioes[:, [0, -1]] == fundo)):
        raise ValueError("O quadro precisa conter o anel inteiro e um miolo fechado")
    interior = regioes == miolo
    # Buracos brancos pequenos dentro de polígonos hachurados pertencem à faixa.
    return interior, (regioes != fundo) & ~interior


def desenhar_figura(interno, faixa, dx):
    cor_faixa, cor_miolo = "#43754e", "#f0d69f"
    amostra = (faixa[::8, ::8].astype(np.uint8) + 2 * interno[::8, ::8]).astype(np.uint8)
    img = Image.fromarray(amostra).convert("P")
    img.putpalette([250, 249, 244, 67, 117, 78, 240, 214, 159] + [0] * 759)
    img = img.convert("RGB")
    largura = 1080
    altura = round(largura * img.height / img.width)
    figura = Image.new("RGB", (largura, altura + 174), "#faf9f4")
    figura.paste(img.resize((largura, altura), Image.Resampling.LANCZOS), (0, 62))
    desenho = ImageDraw.Draw(figura)
    fonte = ImageFont.load_default(size=24)
    pequeno = ImageFont.load_default(size=18)
    desenho.text((22, 16), "Faixa desenhada na carta de uso do solo de 2021", font=fonte, fill="#203e31")
    y = altura + 74
    for x, cor, rotulo in [(22, cor_faixa, "Faixa externa"), (275, cor_miolo, "Interior sem classes de uso")]:
        desenho.rectangle((x, y + 2, x + 26, y + 24), fill=cor)
        desenho.text((x + 36, y), rotulo, font=fonte, fill="#203e31")
    escala = round(500 / dx * largura / faixa.shape[1])
    x = largura - escala - 25
    desenho.line((x, y + 25, x + escala, y + 25), fill="#203e31", width=4)
    desenho.text((x, y - 2), "500 m", font=pequeno, fill="#203e31")
    desenho.text((22, y + 51), "Anexo 5.4.3-1 do plano de manejo. Medida sobre a carta municipal.", font=pequeno, fill="#344c3c")
    saida = RAIZ / "publico/estudos/figuras/carta-2021-faixa.png"
    saida.parent.mkdir(parents=True, exist_ok=True)
    figura.save(saida, optimize=True)


def conferir_faixa(pagina, metros_x, metros_y, figura):
    pintura, sx, sy = mascara_da_impressao(pagina)
    dx, dy = metros_x * sx, metros_y * sy
    ha = dx * dy / 10_000
    for viz in (1, 2):
        interno, faixa = regioes_da_carta(pintura, viz)
        print(f"{4 * viz} vizinhos: miolo {interno.sum() * ha:.5f} ha; faixa {faixa.sum() * ha:.5f} ha")
    if figura:
        desenhar_figura(interno, faixa, dx)
    for passo in (8, 4, 2):
        for origem in (0, passo // 2):
            amostra = np.s_[origem::passo, origem::passo]
            miolo, anel = interno[amostra], faixa[amostra]
            dist = ndimage.distance_transform_edt(~miolo, sampling=(dy * passo, dx * passo))
            if min(dist[0].min(), dist[-1].min(), dist[:, 0].min(), dist[:, -1].min()) <= 500:
                raise ValueError("A simulação da faixa extrapola o quadro da carta")
            simulado = (dist <= 500) & ~miolo
            comum = (simulado & anel).sum() / (simulado | anel).sum()
            print(f"Passo {passo}, origem {origem}, célula {dx * passo:.3f} m: faixa simulada "
                  f"{simulado.sum() * ha * passo**2:.2f} ha; interseção/união {100 * comum:.3f}%")


def conferir_carta(figura=False):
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
        conferir_faixa(pagina, metros_x, metros_y, figura)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--figura", action="store_true", help="Regenera a figura de leitura do estudo.")
    args = cli.parse_args()
    conferir_versao_2021()
    conferir_tabela(153, [1], 1)
    conferir_tabela(155, [1], 1)
    conferir_tabela(156, [1, 3], 2)
    conferir_carta(args.figura)
