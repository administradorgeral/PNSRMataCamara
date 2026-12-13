"""Conferência da reprodução de desenhos. Não certifica a edição promulgada ou o datum."""
import json
import sys
from collections import defaultdict
from functools import partial

import pymupdf
import shapely as sh
from shapely.geometry import Polygon, LineString, shape
from shapely.affinity import affine_transform

import comparar_matas as m
import subzona_pda as pda

RBCV = {
    "pda-2019/mapa-rbcv-2019-oficial.pdf": "719d998bd773e68a501f611c8fc994716ccf7e136eebc04f9f48988d1dc34f8d",
    "geodados/geojson/rbcv-cinturao-verde.geojson": "cfa149ed3196e81e74a29c0c2950cc3990b07fb28c6a36cec86fe97c533a2512",
}


def partes(g, tipo):
    if g.geom_type == tipo:
        yield g
    elif hasattr(g, "geoms"):
        for p in g.geoms:
            yield from partes(p, tipo)


def caminhos(v):
    anel = []
    for tipo, a, b in v["items"]:
        if tipo != "l":
            raise ValueError("Verificar curvas")
        if not anel or anel[-1] != a:
            if anel:
                yield anel
            anel = [a]
        anel.append(b)
    if anel:
        yield anel


def superficie(v):
    if not v["even_odd"]:
        raise ValueError("Conferir regra de preenchimento")
    # Regra par-ímpar em cada caminho, incluindo furos. Retornos sem área
    # não entram. A união é feita apenas entre pinturas independentes.
    areas = [sh.union_all(list(partes(sh.make_valid(Polygon(r)), "Polygon")))
             for r in caminhos(v) if len(r) >= 3]
    return sh.symmetric_difference_all(areas)


def medir(fontes, regional=False):
    for nome, sha in fontes.items():
        m.verificar(m.FONTES / nome, sha)
    pdf, vetor = [m.FONTES / nome for nome in fontes]
    geo = json.loads(vetor.read_text("utf8"))["features"]
    mapa = {f["properties"]["cor_hex"]: f for f in geo}
    grupos, linhas = defaultdict(list), []
    with pymupdf.open(pdf) as doc:
        pag = doc[0]
        desenhos = pag.get_cdrawings()
        if regional:
            # Marcas opostas de 47 e 46 O, 23, 24 e 25 S. A legenda começa em y=642.
            ticks = [v["rect"] for v in desenhos if v.get("width") and 1.4 < v["width"] < 1.5]
            xs = sorted(set(x for x,y,u,w in ticks if x == u))
            ys = sorted(set(y for x,y,u,w in ticks if y == w))
            if len(xs)!=2 or len(ys)!=3 or abs(ys[0]+ys[2]-2*ys[1])>.01:
                raise ValueError("Rever grade da RBCV")
            a, c = 1/(xs[1]-xs[0]), -2/(ys[2]-ys[0])
            b, e = -47-xs[0]*a, -23-ys[0]*c
            proj = lambda g: m.projetar(affine_transform(g, [a,0,0,c,b,e]))
        else:
            quadro, (a,b,c,e), _ = pda.grade(pag, "1:50.000")
            proj = partial(affine_transform, matrix=[a,0,0,c,b,e])
        for v in desenhos:
            if regional and v["rect"][3] >= 642:
                continue
            if not v.get("fill"):
                if regional and len(v["items"])>1:
                    linhas.extend(proj(LineString(r)) for r in caminhos(v))
                continue
            cor = "#" + "".join(f"{round(x*255):02X}" for x in v["fill"])
            if cor not in mapa:
                continue
            # Os cinco retângulos pequenos do quadro de convenções do PDA.
            if not regional:
                if v["rect"][0] > 1146 and v["rect"][0] < 1148 and len(v["items"])==4:
                    continue
                if pymupdf.Rect(v["rect"]) not in quadro:
                    raise ValueError("Verificar legenda ou moldura")
            grupos[cor].append(proj(superficie(v)))
    saida = {}
    for cor,f in mapa.items():
        props = f["properties"]
        key = props.get("codigo_classe") or props["codigo"]
        g = m.projetar(shape(f["geometry"]))
        if key == "RBCV_LIMITE":
            limite = sh.union_all(linhas)
            saida[key] = dict(pdf_km=round(limite.length/1000,2), vetor_km=round(g.length/1000,2),
                              pdf_fora_500m_km=round((limite-g.buffer(500)).length/1000,2),
                              vetor_fora_500m_km=round((g-limite.buffer(500)).length/1000,2))
            continue
        arq = sh.union_all(grupos[cor])
        portal = sh.union_all(list(partes(g, "Polygon")))
        if not arq.is_valid or not portal.is_valid or min(arq.area, portal.area) <= 0:
            raise ValueError(key)
        saida[key] = dict(pdf_ha=m.area(arq), vetor_ha=m.area(portal),
                          diferenca_simetrica_ha=m.area(arq ^ portal),
                          intersecao_sobre_uniao_pct=round(100*(arq & portal).area/(arq | portal).area,2))
    return saida


def calcular():
    return dict(epsg=31983, fontes={**pda.HASHES, **RBCV},
                pda=medir(pda.HASHES), rbcv=medir(RBCV, True))


if __name__ == "__main__":
    dados = calcular()
    destino = m.DADOS/"reconstrucoes.json"
    if "--testar" in sys.argv:
        assert dados == json.loads(destino.read_text("utf8"))
        assert len(dados["pda"]) == 9 and len(dados["rbcv"]) == 2
        print("Conferidas as nove classes do PDA, núcleos e linha da RBCV.")
    else:
        destino.write_text(json.dumps(dados, ensure_ascii=False, indent=2)+"\n","utf8")
        print(dados["pda"], dados["rbcv"])
