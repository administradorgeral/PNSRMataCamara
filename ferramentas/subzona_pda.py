"""Comparação exploratória da carta 8.3.1-1 com a faixa proposta. Sem efeito cadastral."""
import json
from pathlib import Path

import pymupdf
import shapely as sh
from shapely.geometry import Polygon, shape

from cartas_pda import grade
from conferir_cnuc import verificar

FONTES = Path(__file__).resolve().parents[1] / "fontes_externas"
CARTA = "pda-2019/Mapa_Anexo_8.3.1-1_Zoneamento_2019.pdf"
VETOR = "geodados/geojson/zoneamento-ambiental-pda2019.geojson"
HASHES = {
    CARTA: "04b392e5b3157c325bcf592a95e8708801addeb614a74226512f0467cead22bf",
    VETOR: "9de636f044f288f4caf319bbe2d340322de4777cda258348cc8f8f46c2742c82",
}


def ha(g):
    return round(g.area / 10000, 2)


def extrair(parque):
    # Seleção restrita à edição conferida visualmente, sem classificar pixels da legenda.
    poligonos = []
    retornos = []
    with pymupdf.open(FONTES / CARTA) as pdf:
        quadro, (a, b, c, e), controle = grade(pdf[0], "1:50.000")
        for v in pdf[0].get_cdrawings():
            if not v.get("fill") or tuple(round(x*255) for x in v["fill"]) != (76, 230, 0):
                continue
            itens = v["items"]
            if (v["type"] != "f" or not v["even_odd"] or
                    any(i[0] != "l" or i[1] != itens[n-1][2] or i[1] not in quadro
                        for n, i in enumerate(itens))):
                raise ValueError("Rever caminhos e preenchimento da subzona")
            original = Polygon([(a*x+b, c*y+e) for _, (x, y), _ in itens])
            partes = sh.get_parts(sh.make_valid(original))
            pol, = [g for g in partes if g.geom_type == "Polygon"]
            if (abs(pol.area-original.area) > .001 or (pol ^ original.buffer(0)).area > .001
                    or not pol.is_valid):
                raise ValueError("A correção do anel alterou a área")
            retornos.extend(g for g in partes if g.geom_type != "Polygon")
            poligonos.append(pol)
    local, = [g for g in poligonos if (g & parque).area > 0]
    if (len(poligonos) != 4 or len(retornos) != 1 or retornos[0].geom_type != "LineString"
            or abs(ha(local)-264.13) > .2):
        raise ValueError("Conferir subzonas da carta contra o quadro do PDA, p. 120")
    return local, controle, retornos[0].length


def medir_subzona(parque, zonas, quadrantes, trecho, ligada, linhas, projetar):
    for nome, digest in HASHES.items():
        verificar(FONTES / nome, digest)
    local, controle, retorno = extrair(parque)
    dados = json.loads((FONTES / VETOR).read_text("utf8"))
    feicao, = [f for f in dados["features"] if f["properties"]["codigo_classe"] == "ZPBIO"]
    portal, = [p for p in sh.get_parts(projetar(shape(feicao["geometry"])))
               if (p & parque).area > 0]
    if not portal.is_valid or not zonas[-1].covers(local):
        raise ValueError("Rever vetor ZPBIO ou cobertura da análise")
    fora = local - zonas[1]
    anel = fora & zonas[2]
    longe = fora - zonas[2]
    dentro = local & parque
    borda = local & (zonas[1] - parque)
    if abs(sum(g.area for g in (dentro, borda, anel, longe)) - local.area) > .001:
        raise ValueError("Rever partição da subzona")

    def medir(recorte):
        return dict(alem_500_ha=ha(recorte), entre_500_1000_ha=ha(recorte & anel),
                    alem_1000_ha=ha(recorte & longe), mata_comum_500_1000_ha=ha(recorte & trecho),
                    ligada_500_1000_ha=ha(recorte & ligada),
                    drenagem_alem_500_km=round((recorte & linhas).length/1000, 2))

    total = medir(fora)
    setores = {k: medir(fora & q) for k, q in quadrantes.items()}
    for k, v in total.items():
        if abs(sum(s[k] for s in setores.values()) - v) > .03:
            raise ValueError(f"Conferir {k} na subzona")
    resultado = dict(
        fonte="PDA 2019, anexo 8.3.1-1, Siave 126213, p. 1. Simulação, sem efeito legal.",
        sha256=HASHES, grade=controle, retorno_sem_area_m=round(retorno, 2),
        tabela_pda_ha=264.13, carta_ha=ha(local), no_parque_ha=ha(dentro),
        parque_fora_da_subzona_ha=ha(parque-local), entorno_ate_500_ha=ha(borda),
        total=total, quadrantes=setores,
        sensibilidade_exterior_ha={str(d): ha(local-parque.buffer(d, quad_segs=512))
                                   for d in (490, 500, 510)},
        comparacao_portal=dict(area_ha=ha(portal), comum_ha=ha(portal & local),
                               so_carta_ha=ha(local-portal), so_vetor_ha=ha(portal-local),
                               intersecao_sobre_uniao_pct=round(100*(local & portal).area/(local | portal).area, 2),
                               alem_500_ha=ha(portal-zonas[1])))
    return resultado, local
