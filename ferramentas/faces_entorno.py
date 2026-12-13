"""Proximidade da mata a faces de logradouros do IBGE. Não mede barreiras."""
from collections import Counter
from pathlib import Path

import shapefile
import shapely as sh
from shapely.geometry import shape
from pyproj import CRS, Transformer

from conferir_cnuc import verificar

BASE = Path(__file__).resolve().parents[1]/"fontes_externas/ibge-faces/3550605_faces_de_logradouros_2022"
HASHES = {
    "cpg": "3ad3031f5503a4404af825262ee8232cc04d4ea6683d42c5dd0a2f2a27ac9824",
    "dbf": "11bb911c5762fe97a00a98fafaa50ed14115f3ff2079fe3f11933c382cb59917",
    "prj": "c9b61f7c5c0d268153118af4183b06d943c1652e94e1201f513a6dcf0ab06567",
    "shp": "96e866da82a664ca1d83598b0b4944626bfc5a098bffaa1ca3f26ef771fa5306",
    "shx": "f7e54f62e6959415596e795f439a61e1d39176044d9a2c70054bde5f05865a8b",
}
PRINCIPAL = {"RUA", "ESTRADA", "AVENIDA", "RODOVIA", "ALAMEDA", "VIA", "VARIANTE", "TRAVESSA",
             "ACESSO", "LADEIRA", "VIADUTO"}
AMPLIADA = PRINCIPAL | {"VIELA", "CAMINHO", "TRAVESSIA", "ATALHO"}


def ler_faces(limite):
    for ext, hash_ in HASHES.items():
        verificar(BASE.with_suffix("."+ext), hash_)
    if CRS.from_wkt(BASE.with_suffix(".prj").read_text()).to_epsg() != 4674:
        raise ValueError("Rever CRS das faces")
    proj = Transformer.from_crs(4674, 31983, always_xy=True)
    # Usar a caixa apenas como pré-filtro. A extensão efetiva inclui 100 m
    # adicionais para não eliminar vizinhos externos ao corte de 1.500 m.
    bbox = Transformer.from_crs(31983, 4674, always_xy=True).transform_bounds(*limite.bounds)
    tipos, grupos = Counter(), {}
    with shapefile.Reader(str(BASE.with_suffix(".shp")), encoding="utf_8") as arq:
        if len(arq) != 7936 or arq.shapeType != shapefile.POLYLINE:
            raise ValueError("Rever edição da base de faces")
        for item in arq.iterShapeRecords(bbox=bbox, fields=["CD_SETOR", "NM_TIP_LOG", "NM_LOG"]):
            r = item.record
            if not r.CD_SETOR.startswith("3550605"):
                raise ValueError("Município diferente de São Roque")
            g = sh.transform(shape(item.shape.__geo_interface__), proj.transform, interleaved=False)
            if not g.is_valid:
                raise ValueError("Face inválida")
            if not g.intersects(limite):
                continue
            tipo = r.NM_TIP_LOG.strip()
            tipos[tipo or "sem_tipo"] += 1
            if tipo in AMPLIADA:
                grupos.setdefault((tipo, r.NM_LOG.strip()), []).append(g & limite)
    return tipos, {k: sh.union_all(gs) for k, gs in grupos.items()}


def medir(parque, alvo, comuns, turistico, quadrantes):
    limite = parque.buffer(1500, quad_segs=512)
    if not limite.buffer(.01).covers(alvo):
        raise ValueError("Rever janela das faces")
    tipos, grupos = ler_faces(parque.buffer(1601, quad_segs=512))
    base = {k:g for k,g in grupos.items() if k[0] in PRINCIPAL}
    linhas = sh.union_all(list(base.values()))
    def ha(g):
        return round(g.area/10000, 2)
    # As classes de 2006 já estão recortadas pelo alvo. Manter só polígonos
    # antes de novos cruzamentos, sem linhas ou pontos de contato das bordas.
    def area_util(g):
        if g.geom_type in ("MultiPolygon", "Polygon"):
            return g
        return sh.union_all([p for parte in sh.get_parts(g) for p in sh.get_parts(parte)
                             if p.geom_type == "Polygon"])
    turistico = area_util(turistico)
    if (turistico-alvo).area > .01 or (comuns-alvo).area > .01:
        raise ValueError("Área de interesse fora da rede original")
    comum_turismo = area_util(comuns & turistico)
    def medir_uma(faixa):
        faixa = area_util(faixa)
        return dict(original_ha=ha(faixa & alvo), trajeto_ha=ha(faixa & comuns),
                    turismo_ha=ha(faixa & turistico), trajeto_turismo_ha=ha(faixa & comum_turismo))
    medidas = {}
    # Distâncias de leitura para testar a sensibilidade. União antes de medir
    # para que os dois lados da via ou vários logradouros não dupliquem área.
    for distancia in (10, 25, 50, 100):
        faixa = linhas.buffer(distancia, quad_segs=32)
        atual = medir_uma(faixa)
        atual["setores"] = {nome:medir_uma(faixa & q) for nome,q in quadrantes.items()}
        medidas[str(distancia)] = atual
    alternativas = medir_uma(sh.union_all(list(grupos.values())).buffer(25, quad_segs=32))
    nomes, focos = [], []
    vizinhanca = comuns.buffer(25, quad_segs=32)
    for (tipo, nome), g in base.items():
        if nome and nome != "SEM DENOMINACAO" and g.distance(comuns) <= 25:
            valores = medir_uma(g.buffer(25, quad_segs=32))
            nomes.append(dict(tipo=tipo, nome=nome, **valores))
            # Mostrar só os trechos próximos da mata com caminho comum.
            if valores["trajeto_ha"] > 0:
                via = g & vizinhanca
                trecho = sh.union_all([p for p in sh.get_parts(via) if p.geom_type == "LineString"])
                if trecho.length > 0:
                    focos.append((tipo+" "+nome, trecho, valores["trajeto_ha"]))
    # As duas maiores parcelas por nome aparecem na mesma região. Combinar
    # as faixas antes de medir e verificar a inclusão-exclusão sem arredondar.
    nomes.sort(key=lambda k: -k["trajeto_ha"])
    par = [(v["tipo"], v["nome"]) for v in nomes[:2]]
    a, b = [base[k].buffer(25, quad_segs=32) for k in par]
    uniao, ambos = medir_uma(a | b), medir_uma(a & b)
    if abs(((a & comuns).area+(b & comuns).area) -
           (((a | b) & comuns).area+((a & b) & comuns).area)) > .01:
        raise ValueError("Rever sobreposição dos logradouros")
    dados = dict(fonte=BASE.name, epsg_origem=4674, sha256=HASHES, tipos_na_janela=dict(sorted(tipos.items())),
                 tipos_incluidos=sorted(PRINCIPAL), adicionais=sorted(AMPLIADA-PRINCIPAL),
                 distancias_m=medidas, ampliada_25m=alternativas,
                 exemplos_25m_nao_somar=nomes,
                 comparacao_25m=dict(nomes=par, uniao=uniao, intersecao=ambos),
                 limite="Faces de endereçamento. Proximidade não prova barreira, tráfego, vista ou faixa legal.")
    return dados, linhas & limite, sorted(focos, key=lambda v:-v[2])
