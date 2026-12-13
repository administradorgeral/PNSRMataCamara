"""Cruza os recortes do Painel Verde com a simulação de matas. Somente agregados."""
import argparse
import hashlib
import json
from urllib.request import Request, urlopen

import shapely as sh
from shapely.geometry import box, shape

import comparar_matas as m
from fontes_za import validar

CATALOGO = m.RAIZ / "territorio/fontes-lacunas.json"
TEMAS = ("intervencao", "supressao", "reparacao", "restauracao", "conservacao_manejo")
JANELA = (-47.18, -23.59, -47.04, -23.44)


def motivo(tema, atributos):
    if atributos["Ref_Geo"] == 1:
        return "sede"
    if atributos["Ref_Geo"] != 0:
        raise ValueError("Rever codificação de Ref_Geo")
    if tema == "supressao" and atributos["Info_GEO"].strip() != "Área de Supressão":
        return "aproximada"
    return None


def assinatura_wfs(wfs):
    """Ordem e identificadores temporários do serviço não integram os atributos."""
    def serializar(valor):
        return json.dumps(valor, sort_keys=True, separators=(",", ":"), allow_nan=False)

    linhas = sorted(serializar({k: v for k, v in f.items() if k != "id"}) for f in wfs["features"])
    conteudo = serializar({**wfs, "features": linhas})
    return hashlib.sha256(conteudo.encode("utf8")).hexdigest()


def ler_wfs(item, consultar):
    if consultar:
        if not item["origem"].startswith("https://datageo.ambiente.sp.gov.br/geoserver/datageo/ows?"):
            raise ValueError("Rever endereço estadual")
        with urlopen(Request(item["origem"], headers={"User-Agent": "AcervoPNMSR/1.0"}), timeout=45) as resposta:
            wfs = json.loads(resposta.read(8_000_000))
    else:
        arquivo = m.FONTES / item["arquivo"]
        validar(arquivo, item)
        wfs = json.loads(arquivo.read_bytes())
    if assinatura_wfs(wfs) != item["sha256_conteudo_wfs"]:
        raise ValueError(f"Rever a edição de {item['id']}. Conteúdo alterado, simulação interrompida.")
    return wfs


def carregar(catalogo, consultar):
    fontes = {x["id"]: x for x in catalogo["arquivos"] if x["ref"] == 39}
    contagem = dict(total=0, sede=0, aproximada=0, retidas=0)
    dados = {t: [] for t in TEMAS}
    for tema in TEMAS:
        for ano in range(2019, 2027):
            item = fontes[f"39-{tema}_{ano}"]
            arq = item["arquivo"]
            wfs = ler_wfs(item, consultar)
            fs = wfs["features"]
            if (not item["origem"].endswith("bbox=" + ",".join(map(str, JANELA)))
                    or wfs["totalFeatures"] != len(fs) or len({f["id"] for f in fs}) != len(fs)
                    or (fs and wfs["crs"]["properties"]["name"] != "urn:ogc:def:crs:EPSG::4326")):
                raise ValueError(f"Rever paginação, cobertura ou CRS de {arq}")
            for f in fs:
                p = f["properties"]
                contagem["total"] += 1
                if int(p["Ano_Referencia"]) != ano:
                    raise ValueError(f"Rever ano de {arq}")
                excluir = motivo(tema, p)
                if excluir:
                    contagem[excluir] += 1
                    continue
                geom = m.projetar(shape(f["geometry"]))
                if geom.geom_type not in ("Polygon", "MultiPolygon") or not geom.is_valid or geom.area <= 0:
                    raise ValueError(f"Rever geometria de {arq}")
                dados[tema].append(geom)
                contagem["retidas"] += 1
    return dados, contagem


def recorte(geometrias, zona):
    partes = [g & zona for g in geometrias if g.intersects(zona)]
    return [g for g in partes if g.area > 0]


def medir(dados, zona):
    saida = {}
    unioes = {}
    for tema, geometrias in dados.items():
        partes = recorte(geometrias, zona)
        unioes[tema] = sh.union_all(partes)
        saida[tema] = dict(feicoes=len(partes), acima_1_m2=sum(g.area > 1 for g in partes),
                           uniao_m2=round(unioes[tema].area, 1))
    saida["uniao_temas_m2"] = round(sh.union_all(list(unioes.values())).area, 1)
    saida["autuacao_e_reparacao_m2"] = round((unioes["intervencao"] & unioes["reparacao"]).area, 1)
    return saida


def calcular(consultar=False):
    catalogo = json.loads(CATALOGO.read_text("utf8"))
    dados, filtro = carregar(catalogo, consultar)
    tabela, _, grupos = m.calcular()
    g = dict(grupos)
    parque = g["parque"]
    zonas = [parque] + [parque.buffer(r, quad_segs=512) for r in m.RAIOS[1:]]
    if not box(*JANELA).contains(m.projetar(zonas[-1], m.LL)):
        raise ValueError("Janela não cobre as faixas")
    faixas = {}
    for i, (a, b) in enumerate(zip(zonas, zonas[1:])):
        faixas[f"{m.RAIOS[i]}_{m.RAIOS[i+1]}"] = medir(dados, b - a)
    mata = g["ligada"] | g["outra"]
    x, y = parque.centroid.coords[0]
    o, s, l, n = zonas[2].bounds
    quadrantes = {"NO": box(o, y, x, n), "NE": box(x, y, l, n),
                  "SO": box(o, s, x, y), "SE": box(x, s, l, y)}
    regioes = {q: medir(dados, mata & z) for q, z in quadrantes.items()}
    comum = medir(dados, mata)
    if abs(sum(v["uniao_temas_m2"] for v in regioes.values()) - comum["uniao_temas_m2"]) > .3:
        raise ValueError("Rever soma dos quadrantes")
    return dict(data=catalogo["data"], fonte="DataGEO SP, Painel Verde, 2019 a 2026 parcial, ref. 39 de territorio/fontes-lacunas.json",
                unidade=tabela["unidade"], base=tabela["base"],
                leitura="Feições com área positiva. Uma feição pode atravessar faixas. Uniões descontam sobreposições. Área cartográfica, sem comprovação de perda, recuperação ou responsabilidade.",
                janela_4326=JANELA, filtro_janela=filtro, faixas_externas_m=faixas,
                mata_500_1000=comum, mata_ligada_500_1000=medir(dados, g["ligada"]),
                quadrantes_mata_500_1000=regioes)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--consultar", action="store_true", help="Comparar o WFS ao acervo em memória, sem gravar")
    args = cli.parse_args()
    destino = m.DADOS / "painel-verde.json"
    resultado = calcular(args.consultar)
    texto = json.dumps(resultado, ensure_ascii=False, indent=2) + "\n"
    if args.consultar:
        if json.loads(texto) != json.loads(destino.read_text("utf8")):
            raise ValueError("Agregados diferentes da publicação")
        print("Conteúdo das 40 consultas e agregados conferidos. Nenhum arquivo gravado.")
    else:
        destino.write_text(texto, encoding="utf8", newline="\n")
        print(destino, resultado["filtro_janela"])
