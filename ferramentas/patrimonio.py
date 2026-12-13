"""Patrimônio e mata. Medir janelas cartográficas sem criar polígonos de proteção."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import zipfile

import openpyxl
import pymupdf
import shapely as sh
from pyproj import Transformer
from shapely.geometry import Point, box, shape

import comparar_matas as m
from conferir_cnuc import verificar

PASTA = m.FONTES / "patrimonio"
CNEFE = "https://ftp.ibge.gov.br/Cadastro_Nacional_de_Enderecos_para_Fins_Estatisticos/Censo_Demografico_2022/Arquivos_CNEFE/CSV/Municipio/35_SP/3550605_SAO_ROQUE.zip"
ZIP_SHA = "08d919f038c13a0e2cc16d6ef2891e5a858f8f59bbf652bca2ab29e14d16aea5"
CAMPOS = ("COD_UNICO_ENDERECO", "DSC_ESTABELECIMENTO", "NOM_SEGLOGR", "NUM_ENDERECO",
          "LATITUDE", "LONGITUDE", "NV_GEO_COORD")
# Somente as quatro linhas de equipamentos públicos, na ordem dos campos acima.
PONTOS = {
    "apta": ["95491362", "CAVE CENTRO AGROECOLOGICO DE VITICULTURA E ENOLOGIA", "TRES DE MAIO", "900", "-23.520324", "-47.128168", "1"],
    "brasital": ["63246789", "CENTRO CULTURAL BRASITAL", "ARACAI", "250", "-23.532551", "-47.130891", "1"],
    "parque": ["204678044", "PARQUE MATA DA CAMARA", "MARIO DE ANDRADE", "0", "-23.527760", "-47.113732", "1"],
    "sitio": ["63381839", "SITIO SANTO ANTONIO", "MARIO DE ANDRADE", "6500", "-23.501603", "-47.091608", "1"],
}
FICHAS = {
    "iphan-t-2026-05.xlsx": "869d684316c5046e7dfb7085fb2ae9b0d86da66de064b757dac360c2e32f52d9",
    "carta-viii-2006-lakehouse.pdf": "5d760c3fbb8ccf37ca71c77c794a73518c724cc07587b165dbd6c5eb151ca192",
    "carta-viii-2006-emenda-09.pdf": "c4ac87d5e7daedf91b831a85b5593f3e58e1a24a31b51c1e8afa87907cc9dd22",
    "doe-sp-2018-12-20-p52.pdf": "f9aa2f7e76d33639ecfba0925df1877c0547f4d913bd1e10de3b54fe935819c9",
    "doe-sp-2020-03-04-p32.pdf": "d4aa769e321497000b7ffdbeba2f17f6da13818155b103d7a66f397a57cd9758",
    "doe-sp-2023-10-25-p37.pdf": "c4c3c1cbea33d4f9dca845d87766fa2f8dd7d2bd241ba376d10e06e03195aee8",
}


def conferir_cnefe(conteudo):
    if hashlib.sha256(conteudo).hexdigest() != ZIP_SHA:
        raise ValueError("Conferir a edição do CNEFE antes de alterar os quatro pontos")
    ids = {p[0] for p in PONTOS.values()}
    with zipfile.ZipFile(io.BytesIO(conteudo)) as z, z.open("3550605_SAO_ROQUE.csv") as f:
        linhas = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"), delimiter=";")
        encontrados = [[r[c] for c in CAMPOS] for r in linhas if r["COD_UNICO_ENDERECO"] in ids]
    if sorted(encontrados) != sorted(PONTOS.values()):
        raise ValueError("Rever endereço, posição e homônimos no CNEFE")
    print("CNEFE conferido em memória. Quatro endereços públicos.")


def registros():
    for nome, sha256 in FICHAS.items():
        verificar(PASTA / nome, sha256)
    wb = openpyxl.load_workbook(PASTA/"iphan-t-2026-05.xlsx", read_only=True)
    saida = []
    try:
        for i, r in enumerate(wb["BENS TOMBADOS E PROCESSO ABERTO"].values, 1):
            nome = str(r[5]).casefold()
            if "brasital" in nome or "brazital" in nome:
                raise ValueError("Conferir o registro federal da fábrica")
            if r[2:4] == ("SP", "São Roque"):
                saida.append(dict(linha=i, bem=r[5], processo=r[6], abertura=r[7], situacao=r[8],
                                  sicg=r[9], historico=r[11] and r[11].date().isoformat(),
                                  belas_artes=r[12] and r[12].date().isoformat()))
    finally:
        wb.close()
    if [(a["linha"], a["processo"], a["situacao"]) for a in saida] != [(349,214,"TOMBADO"),(497,346,"TOMBADO")]:
        raise ValueError("Rever ficha do IPHAN e livro de inscrição")
    return saida


def inventario(dados, area):
    partes, reparos = [], []
    for f in dados["features"]:
        if f["properties"]["IBGE"] != "D":
            continue
        for pol in sh.get_parts(shape(f["geometry"])):
            if pol.geom_type != "Polygon":
                continue
            g = m.projetar(pol)
            if not g.intersects(area):
                continue
            if not g.is_valid:
                if f["id"] != "InventarioFlorestal2020.91153":
                    raise ValueError("Feição inválida ainda não conferida")
                rep = sh.union_all([p for a in sh.get_parts(sh.make_valid(g)) for p in sh.get_parts(a)
                                    if p.geom_type == "Polygon"])
                delta = ((rep ^ g.buffer(0)) & area).area
                if not rep.is_valid or delta > .01:
                    raise ValueError("Os reparos do Inventário discordam")
                reparos.append(dict(id=f["id"], motivo=sh.is_valid_reason(g), diferenca_m2=round(delta, 4)))
                g = rep
            partes.append(g & area)
    return sh.union_all(partes), reparos


def calcular():
    federal = registros()
    parque = m.carregar_parque()
    pontos = {}
    alt = Transformer.from_crs(4674, 31983, always_xy=True)
    for key, r in PONTOS.items():
        pt = Point(float(r[5]),float(r[4]))
        pontos[key] = m.projetar(pt)
        if pontos[key].distance(m.projetar(pt,alt)) > .01:
            raise ValueError("Conferir referenciais do cadastro")
    if not parque.contains(pontos["parque"]):
        raise ValueError("Ponto de controle fora da unidade")
    del pontos["parque"]
    faixas = {d:parque.buffer(d, quad_segs=512) for d in (500, 3000, 3500)}
    limite = faixas[3500]
    est, mun, hid, cidade = map(m.carregar,m.ARQUIVOS)
    if (not box(-47.18,-23.59,-47.04,-23.44).contains(m.projetar(limite,m.LL))
            or len(est["features"]) != est["totalFeatures"]
            or not m.projetar(shape(cidade["features"][0]["geometry"])).covers(limite)):
        raise ValueError("Fora da cobertura municipal ou do Inventário")
    estado, reparos = inventario(est,limite)
    municipio = m.recortar(mun, limite, "Polygon")
    rios = m.recortar(hid, limite, "LineString")
    bases = {"comum":estado & municipio, "estadual":estado, "municipal":municipio}
    redes = {b:m.tocam_parque(g,parque) for b,g in bases.items()}
    tres = {b:m.tocam_parque(g & faixas[3000],parque) for b,g in bases.items()}
    if m.area(tres["comum"]-faixas[500]) != 134.18:
        raise ValueError("Divergência com a série de alcance")
    info = dict(consulta="Pontos do CNEFE, sem perímetro de bem, tombamento, entorno ou ZA.",
                cnefe=dict(url=CNEFE, sha256=ZIP_SHA, campos=CAMPOS, linhas=PONTOS), iphan=federal,
                fontes=FICHAS, fontes_mapa=m.ARQUIVOS, epsg=31983, limite_m=3500, reparos=reparos,
                toca_limite={k:bool(g.intersects(limite.boundary)) for k,g in redes.items()}, locais={})
    figuras = [m.feicao("parque",parque), m.feicao("500",faixas[500].boundary),
               m.feicao("3000",faixas[3000].boundary), m.feicao("rios",rios)]
    for k,g in bases.items():
        figuras.extend([m.feicao(k,g),m.feicao(k+"_ligada",redes[k])])
    for k,x in pontos.items():
        janelas = {}
        for d in (100,250,500):
            j = x.buffer(d,quad_segs=128)
            if not limite.covers(j):
                raise ValueError("Janela incompleta")
            item = dict(area_ha=m.area(j), drenagem_m=round((rios&j).length),
                        alem_3000_ha=m.area(j-faixas[3000]), vegetacao={})
            for nome,g in bases.items():
                item["vegetacao"][nome] = dict(total_ha=m.area(g&j), ligada_ha=m.area(redes[nome]&j),
                    ligada_recorte_3000_ha=m.area(tres[nome]&j), ligada_alem_500_ha=m.area((redes[nome]-faixas[500])&j))
            janelas[str(d)] = item
            f = m.feicao("janela",j.boundary)
            f["properties"].update(local=k, raio=d)
            figuras.append(f)
        info["locais"][k] = dict(distancia_divisa_m=round(x.distance(parque.boundary)), janelas=janelas)
    # Separação mínima de componentes em comum que alcançam a janela da
    # Brasital. A distância é entre polígonos, não entre os dois endereços.
    ref = pontos["brasital"]
    manchas = sh.union_all([g for g in sh.get_parts(bases["comum"]) if g.intersects(ref.buffer(250,quad_segs=128))])
    segmento = sh.shortest_line(manchas, redes["comum"])
    info["separacao_brasital"] = dict(entre_poligonos_m=round(segmento.length,2),
        ate_endereco_m=round(ref.distance(segmento)), ate_parque_m=round(parque.distance(segmento)),
        fora_municipal_m=round((segmento-municipio).length,2), fora_estadual_m=round((segmento-estado).length,2))
    import entorno_apta
    info["confronto"], extras = entorno_apta.medir(parque, pontos["apta"], estado, municipio, rios, segmento)
    figuras.extend(extras)
    return info, dict(type="FeatureCollection",features=figuras)


def gerar(destino=m.DADOS):
    info,geo = calcular()
    for nome,dados in [("patrimonio.json",info),("patrimonio.geojson",geo)]:
        opcoes = dict(indent=2) if nome.endswith(".json") else dict(separators=(",",":"))
        (destino/nome).write_text(json.dumps(dados,ensure_ascii=False,**opcoes)+"\n","utf8")
    # Reprodução em orientação original. As duas versões têm páginas distintas.
    for rotulo,janela in [("emenda-09",(888,600,1100,942)),("lakehouse",(829,530,1041,872))]:
        with pymupdf.open(PASTA/f"carta-viii-2006-{rotulo}.pdf") as doc:
            rect = pymupdf.Rect(janela)
            if not all(doc[0].search_for(s,clip=rect) for s in ["AEIA 4","AEIA 10","Brasital"]):
                raise ValueError("Rever os rótulos na carta")
            doc[0].get_pixmap(clip=rect,matrix=pymupdf.Matrix(4,4)).save(destino/f"carta-viii-{rotulo}.png")
    print(info["separacao_brasital"], info["toca_limite"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--conferir-ibge",action="store_true")
    if parser.parse_args().conferir_ibge:
        with urllib.request.urlopen(CNEFE,timeout=35) as res:
            conferir_cnefe(res.read())
    gerar()
