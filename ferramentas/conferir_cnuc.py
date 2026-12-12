"""Compara o cadastro do MMA, o anel teórico de 500 m e a impressão de 2021.

O ensaio não publica uma camada, não ajusta a geometria à área esperada e não
presume que o arquivo cadastral seja o utilizado pelos autores do diagnóstico.
"""
import csv
import hashlib
import io
import json
import zipfile

import numpy as np
import pymupdf
import shapefile
import shapely
from pyproj import CRS, Transformer

from conferir_area_entorno import CARTA, EDICAO, PROC, RAIZ, mascara_da_impressao, regioes_da_carta

BASE = RAIZ / "fontes_externas/cnuc"
CODIGO = "5060.35.3845"


def verificar(arquivo, esperado):
    if hashlib.sha256(arquivo.read_bytes()).hexdigest() != esperado:
        raise ValueError(f"Edição diferente de {arquivo.name}. Rever campos, sistema de coordenadas e recortes.")


def carregar_parque():
    arquivo = BASE / "shp_cnuc_2025_08.zip"
    verificar(arquivo, "97d754c1e01881d5f94e2f9e465fa95fe37b58c24a3df46989c7b30a9bb93fc6")
    with zipfile.ZipFile(arquivo) as z:
        def ler(ext):
            return z.read("cnuc_2025_08." + ext)  # Não usar a camada de pontos.

        crs = CRS.from_wkt(ler("prj").decode())
        if crs.to_epsg() != 4674:
            raise ValueError("O arquivo não confirmou SIRGAS 2000 geográfico")
        partes = {k: io.BytesIO(ler(k)) for k in ("dbf", "shp", "shx")}
        with shapefile.Reader(**partes, encoding=ler("cpg").decode().strip()) as r:
            registro, = [i for i in r.iterRecords(fields=["cd_cnuc"]) if i[0] == CODIGO]
            ficha = r.record(registro.oid).as_dict()
            poligono = shapely.geometry.shape(r.shape(registro.oid).__geo_interface__)
    tabela = BASE / "cnuc_2026_07.csv"
    verificar(tabela, "fe04bb6cafdfb5ef1dd98c8c4bf755cdd58ca8817981d1ce58119b7df4de61f1")
    with tabela.open(encoding="latin1", newline="") as f:
        linha, = [i for i in csv.DictReader(f, delimiter=";") if i["Código UC"] == CODIGO]
    if (ficha["nome_uc"] != linha["Nome da UC"] or linha["UF"] != "SP"
            or linha["Código WDPA"] != ficha["wdpa_pid"] or ficha["limite"] != "uc"):
        raise ValueError("Rever a identidade da unidade e o tipo do limite")
    print(f"{CODIGO} {ficha['nome_uc']} • SHP 2025-08: {ficha['quali_pol']}")
    print(f"ha_total {ficha['ha_total']}, ha_ato {ficha['ha_ato']}. CSV 2026-07: soma biomas "
          f"{linha['Área soma biomas']}, ato {linha['Área Ato Legal de Criação']} ha")
    projetar = Transformer.from_crs(crs, 31983, always_xy=True)
    parque = shapely.transform(poligono, projetar.transform, interleaved=False)
    if (parque.geom_type not in ("Polygon", "MultiPolygon") or parque.is_empty
            or not poligono.is_valid or not parque.is_valid):
        raise ValueError("Geometria inválida. Não corrigir silenciosamente.")
    return parque


def comparar_impressao(parque, faixa):
    origem = json.loads((PROC / "catalogo.json").read_text("utf-8"))["documentos"][CARTA]
    arquivo = RAIZ / origem["arquivo_origem"]
    verificar(arquivo, EDICAO)
    with pymupdf.open(arquivo) as d:
        pg = d[0]
        if "Datum: SIRGAS 2000" not in pg.get_text():
            raise ValueError("Rever datum da carta")
        marcas = {w[4]: ((w[0]+w[2])/2, (w[1]+w[3])/2) for w in pg.get_text("words")}
        tira = next(i for i in pg.get_image_info(xrefs=True) if i["width"] == 11337)
        pintura, sx, sy = mascara_da_impressao(pg)
        miolo, anel = regioes_da_carta(pintura, 1)

    def coordenadas(eixo, valores, tamanho, passo):
        # Ajuste independente por eixo, somente pelos rótulos da grade impressa.
        pontos = np.array([marcas[str(v)][eixo] for v in valores])
        a, b = np.polyfit(pontos, valores, 1)
        erro = max(abs(a * pontos + b - valores))
        print(f"Grade {eixo}: resíduo máximo dos rótulos {erro:.3f} m")
        if erro > 1:
            raise ValueError("Rever o ajuste da grade")
        return a * (tira["bbox"][eixo] + (np.arange(tamanho) + .5) * passo) + b

    x = coordenadas(0, range(282600, 286201, 600), pintura.shape[1], sx)
    y = coordenadas(1, range(7395250, 7397251, 250), pintura.shape[0], sy)
    if not shapely.box(x.min(), y.min(), x.max(), y.max()).contains(faixa):
        raise ValueError("A faixa simulada ultrapassa a impressão")
    for rotulo, geom, matriz in (("parque/miolo", parque, miolo), ("faixa/anel", faixa, anel)):
        shapely.prepare(geom)
        for salto in (8, 4, 2):
            for inicio in (0, salto // 2):
                parte = slice(inicio, None, salto)
                teste = shapely.contains_xy(geom, x[parte], y[parte, None])
                desenho = matriz[parte, parte]
                razao = (teste & desenho).sum() / (teste | desenho).sum()
                print(f"{rotulo}, passo {salto}, origem {inicio}, interseção/união {100*razao:.4f}%")


if __name__ == "__main__":
    parque = carregar_parque()
    print(f"UTM 23S: {parque.area/10000:.6f} ha, perímetro {parque.length:.2f} m")
    areas = []
    for n in (32, 64, 128, 256, 512, 1024):
        faixa = parque.buffer(500, quad_segs=n).difference(parque)
        areas.append(faixa.area / 10000)
        print(f"{n} segmentos/quadrante: {areas[-1]:.6f} ha externos")
    if max(areas[-3:]) - min(areas[-3:]) > .002 or len(set(round(v, 2) for v in areas[-3:])) != 1:
        raise ValueError("Área sem convergência na precisão publicada")
    comparar_impressao(parque, faixa)
