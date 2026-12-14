"""Triagem geométrica de continuidade por drenagens. Sem incidência por imóvel."""
import argparse
import json
from time import perf_counter
from math import hypot
from shapely.affinity import translate

import shapely as sh
from shapely.geometry import box, shape

from alcance_matas import comparar_zonas
from comparar_matas import (ARQUIVOS, LL, RAIZ, area, carregar, carregar_parque,
                           projetar, recortar, tocam_parque)

SAIDA = RAIZ / "publico/dados/entorno/continuidade-drenagens.json"
MAPA = SAIDA.with_suffix(".svg")
LARGURAS = (0, 15, 30, 50)
RAIOS = (500, 1000, 1500, 3000)


def sensibilidade(estado, municipal, faixa, parque, adicional, setores):
    """Deslocar um desenho por vez. Jamais somar os resultados entre cenários."""
    def medir(e, m, f):
        comum = e & m
        direta = tocam_parque(comum, parque)
        ligada = tocam_parque(comum | ((e | m) & f), parque)
        nova = ((comum & ligada) - direta) & adicional
        return {"diferenca_ha": area(nova), "diferenca_se_ha": area(nova & setores["SE"]),
                "toca_borda_externa": bool(ligada.intersects(sh.Polygon(adicional.exterior).boundary))}

    comum = estado & municipal
    saida = {"inicial": medir(estado, municipal, faixa),
             "somente_inventario_na_faixa": medir(estado, comum, faixa),
             "somente_municipal_na_faixa": medir(comum, municipal, faixa)}
    for nome in ("inventario", "municipal", "drenagem"):
        ensaios = []
        for distancia in (5, 10):
            for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
                passo = distancia / hypot(x, y)
                geoms = dict(inventario=estado, municipal=municipal, drenagem=faixa)
                geoms[nome] = translate(geoms[nome], x*passo, y*passo)
                dado = medir(*geoms.values())
                ensaios.append(dict(distancia_m=distancia, direcao=[x,y], **dado))
        saida[nome] = ensaios
        print(f"Deslocamentos de {nome} concluídos", flush=True)
    return saida


def mapa_sudeste(parque, corte, comum, rede, rios):
    """Recorte métrico do ensaio de 15 m. A simplificação só afeta o SVG."""
    direta = tocam_parque(comum, parque)
    acrescimo = ((rede & comum) - direta) - corte
    if acrescimo.is_empty:
        raise ValueError("Rever a hipótese e o enquadramento do mapa")
    x0, y0, x1, y1 = sh.total_bounds([parque, acrescimo])
    margem = 210
    janela = box(x0-margem, y0-margem, x1+margem, y1+margem)
    x0, y0, x1, y1 = janela.bounds
    esc = 780 / (x1-x0)
    altura = round((y1-y0)*esc)
    def xy(x, y):
        return f"{(x-x0)*esc:.1f},{(y1-y)*esc:.1f}"
    def linhas(g):
        if g.geom_type == "Polygon":
            yield from [g.exterior, *g.interiors]
        elif g.geom_type in ("LineString", "LinearRing"):
            yield g
        elif hasattr(g, "geoms"):
            for parte in g.geoms:
                yield from linhas(parte)
    def caminho(g, cor, borda="none", largura=1, tracejado="none"):
        pol = (g & janela).simplify(1, preserve_topology=True)
        d = " ".join("M" + " ".join(xy(*p) for p in anel.coords)
                     for anel in linhas(pol) if not anel.is_empty)
        return (f'<path d="{d}" fill-rule="evenodd" fill="{cor}" stroke="{borda}" '
                f'stroke-width="{largura}" stroke-dasharray="{tracejado}"/>')

    cx, cy = parque.representative_point().coords[0]
    barra = 500*esc
    cab = 72
    rod = 176
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="780" height="{altura+cab+rod}" '
           f'viewBox="0 {-cab} 780 {altura+cab+rod}" font-family="system-ui, -apple-system, \'Segoe UI\', sans-serif" font-size="19" fill="#173c34">',
           '<title>Hipótese de ligação a sudeste pela drenagem. Ensaio com 15 m de cada lado.</title>',
           f'<rect x="0" y="{-cab}" width="780" height="{altura+cab+rod}" fill="#faf9f3"/>',
           f'<rect x="0" y="0" width="780" height="{altura}" fill="#f6f5ed"/>',
           '<text x="18" y="-44" font-family="Georgia, \'Times New Roman\', serif" font-size="22" font-weight="bold" fill="#193a2d">Continuidade a sudeste pela drenagem (ensaio de 15 m)</text>',
           '<text x="18" y="-22" font-size="14" fill="#4d6053">134,18 ha diretos + 37,54 ha adicionais a sudeste · 37,39 ha em ZUE-Desenvolvimento Turístico</text>',
           '<line x1="18" y1="-10" x2="762" y2="-10" stroke="#c7d0bd" stroke-width="1"/>',
           caminho(comum, "#d1dfce"), caminho(direta, "#31836e"),
           caminho(acrescimo, "#df8929", "#87450a", 1.2),
           caminho(rede - comum, "#993b73", "#993b73", 1),
           caminho(rios, "none", "#447db2", 1.15),
           caminho(corte.boundary, "none", "#4b4d3f", 2.2, "9 6"),
           caminho(parque, "#153e35", "white", 1.8),
           f'<text x="{(cx-x0)*esc:.1f}" y="{(y1-cy)*esc:.1f}" fill="#fff" font-weight="bold" font-size="20" paint-order="stroke" stroke="#153e35" stroke-width="4" text-anchor="middle">Parque</text>',
           '<path d="M740 34l-10 34 10-6 10 6Z" fill="#173c34"/><text x="733" y="28" font-size="18" font-weight="bold">N</text>',
           f'<g transform="translate(22 {altura-22})"><rect x="-8" y="-36" width="{barra+16}" height="46" rx="4" fill="#fffefa" stroke="#c7d0bd" stroke-width="1" opacity=".95"/>'
           f'<text y="-13" font-size="17" font-weight="bold">500 m</text><path d="M0 -6v6h{barra}v-6" fill="none" stroke="#173c34" stroke-width="3.5"/></g>',
           f'<g transform="translate(0 {altura})"><rect x="12" y="10" width="756" height="{rod-20}" rx="6" fill="#fffefa" stroke="#c7d0bd" stroke-width="1"/>']
    for i, (cor, nome) in enumerate([("#31836e","Mata ligada nos dois mapas"), ("#df8929","Mata ligada só no ensaio¹ (+37,54 ha)"),
                                    ("#d1dfce","Demais matas em comum"), ("#993b73","Trechos de ligação simulada"),
                                    ("#447db2","Drenagem municipal"), ("#4b4d3f","Tracejado a 500 m do parque")]):
        x, y = 26 + (i % 2)*382, 22 + (i//2)*30
        svg.append(f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="{cor}"/>'
                   f'<text x="{x+24}" y="{y+14}" font-size="16">{nome}</text>')
    svg.append('<line x1="26" y1="115" x2="754" y2="115" stroke="#e2e6da" stroke-width="1"/>')
    svg.append('<text x="26" y="135" font-size="14" fill="#4d6053">¹ Parcela além de 500 m. Triagem EPSG:31983, sem efeito cadastral ou delimitação de APP.</text>')
    svg.append('<text x="26" y="154" font-size="14" fill="#4d6053">Marco legal: LC 40/2006 arts. 88–91 (ZUE-IT) · LC 39/2006 arts. 73 e 78 · Lei 11.428/2006 art. 11</text></g></svg>')
    return "\n".join(svg), acrescimo


def calcular():
    inicio = perf_counter()
    parque = carregar_parque()
    limites = {r: parque.buffer(r, quad_segs=512) for r in RAIOS}
    limite = limites[3000]
    x, y = parque.centroid.coords[0]
    a, b, c, d = limite.bounds
    quadrantes = {"NO": box(a, y, x, d), "NE": box(x, y, c, d),
                  "SO": box(a, b, x, y), "SE": box(x, b, c, y)}
    faixas = {r: l - parque for r, l in limites.items()}
    adicional = limite - limites[500]
    setores = {q: g & adicional for q, g in quadrantes.items()}

    inventario, vegetacao, hidro, cidade = map(carregar, ARQUIVOS)
    if not projetar(shape(cidade["features"][0]["geometry"])).covers(limite):
        raise ValueError("Recorte fora do município")
    if not box(-47.18, -23.59, -47.04, -23.44).contains(projetar(limite, LL)):
        raise ValueError("Recorte fora da consulta estadual")
    florestas = {"features": [f for f in inventario["features"] if f["properties"]["IBGE"] == "D"]}
    estado = recortar(florestas, limite, "Polygon")
    municipal = recortar(vegetacao, limite, "Polygon")
    # Apenas eixos lineares. Incluir linhas imediatamente além da janela antes
    # de construir as faixas, para não criar lacunas artificiais junto à borda.
    rios = recortar(hidro, limite.buffer(max(LARGURAS) + 1), "LineString")
    if rios.is_empty or not rios.is_valid:
        raise ValueError("Rever a drenagem")
    bases = {"inventario_D": estado, "municipal": municipal, "comum": estado & municipal}
    print(f"Recorte e projeção em {perf_counter()-inicio:.1f} s", flush=True)
    cenarios = {}
    pelo_menos_uma = estado | municipal
    anteriores = {}
    for m in LARGURAS:
        faixa = (rios.buffer(m, quad_segs=16) & limite) if m else sh.Polygon()
        bloco = {"faixa_externa_ha": area(faixa - parque), "bases": {}}
        for nome, mata in bases.items():
            # Dissolver uma vez por cenário. Só a vegetação original entra na área
            # alcançada, mesmo se a faixa inteira funcionar como conexão no ensaio.
            rede = tocam_parque(mata | faixa, parque)
            alcancada = mata & rede
            ext = alcancada & adicional
            por_setor = {q: (ext & g).area for q, g in setores.items()}
            if abs(sum(por_setor.values()) - ext.area) > .1:
                raise ValueError("Quadrantes não fecham")
            if ext.area + .1 < anteriores.get(nome, 0) or ext.area > (mata & adicional).area + .1:
                raise ValueError("Área fora dos limites do cenário")
            anteriores[nome] = ext.area
            bloco["bases"][nome] = {
                "vegetacao_na_faixa_externa_ha": area(mata & (faixa - parque)),
                "alcancada_por_raio_externo_ha": {str(r): area(alcancada & g) for r, g in faixas.items()},
                "alcancada_500_3000_ha": area(ext),
                "setores_500_3000_ha": {q: round(v/10000, 2) for q, v in por_setor.items()},
                "alcanca_borda": bool(rede.intersects(limite.boundary)),
            }
        # Controle conservador. A faixa só completa uma ligação onde pelo menos
        # uma das cartas representa mata. Medir apenas a mata comum alcançada.
        nos_mapas = faixa & pelo_menos_uma
        limitada = tocam_parque(bases["comum"] | nos_mapas, parque)
        restrita = limitada & bases["comum"] & adicional
        valor = area(restrita)
        base = bloco["bases"]["comum"]["alcancada_500_3000_ha"]
        if not cenarios.get("0", bloco)["bases"]["comum"]["alcancada_500_3000_ha"] <= valor <= base:
            raise ValueError("Controle fora do intervalo de conectividade")
        bloco["controle_mata_em_ao_menos_uma_base"] = {
            "faixa_sem_mata_em_ambas_externa_ha": area((faixa - parque) - pelo_menos_uma),
            "comum_alcancada_500_3000_ha": valor,
            "setores_500_3000_ha": {q: area(restrita & g) for q, g in setores.items()},
            "alcanca_borda": bool(limitada.intersects(limite.boundary)),
        }
        if m == 15:
            desenho, acrescimo = mapa_sudeste(parque, limites[500], bases["comum"], limitada, rios)
            turismo, zonas = comparar_zonas(acrescimo, projetar)
            zonas["turismo_nas_duas_ha"] = area(turismo)
            sens = sensibilidade(estado, municipal, faixa, parque, adicional, setores)
        cenarios[str(m)] = bloco
        print(f"Cenário {m} m concluído em {perf_counter()-inicio:.1f} s acumulados", flush=True)
    controle = json.loads((RAIZ / "publico/dados/entorno/alcance.json").read_text("utf8"))
    if cenarios["0"]["bases"]["comum"]["alcancada_500_3000_ha"] != controle["raios_m"]["3000"]["ligada_externa_ha"]:
        raise ValueError("Controle divergente do estudo de alcance")
    return desenho, {
        "metodo": "EPSG:31983. Busca a 3 km do CNUC. Setores pelo centroide. Faixas laterais em metros a partir das linhas de drenagem, sem lagos e açudes poligonais.",
        "limite": "Hipótese de continuidade integral nas faixas. Mede apenas vegetação mapeada. Não delimita APP, AEIA, ZA, imóvel, passagens de fauna nem área restaurável.",
        "zoneamento_diferenca_15m": zonas, "sensibilidade_15m": sens, "fontes_sha256": ARQUIVOS, "cenarios_m": cenarios,
    }


def testar():
    # Um contato em um único vértice não deve conectar a segunda mata.
    parque = box(0, 0, 1, 1)
    matas = box(0, 0, 2, 2) | box(2, 2, 3, 3)
    assert tocam_parque(matas, parque).area == 4
    assert (tocam_parque(matas | box(1, 1, 2.5, 2.5), parque) & matas).area == 5
    desenho, dados = calcular()
    teste = dados["sensibilidade_15m"]
    assert teste["inicial"]["diferenca_se_ha"] == 37.54
    assert teste["somente_inventario_na_faixa"]["diferenca_ha"] == 0
    assert teste["somente_municipal_na_faixa"]["diferenca_ha"] == 37.54
    deslocados = [v for base in ("inventario", "municipal", "drenagem") for v in teste[base]]
    assert len(deslocados) == 48 and sum(v["diferenca_se_ha"] == 0 for v in deslocados) == 12
    assert not any(v["toca_borda_externa"] for v in deslocados)
    assert dados["zoneamento_diferenca_15m"]["turismo_nas_duas_ha"] == 37.39
    assert MAPA.read_text("utf8") == desenho
    assert json.loads(SAIDA.read_text("utf8")) == dados, "Resultado divergente"
    print("Continuidade por drenagens reproduzida nos quatro cenários.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--testar", action="store_true")
    if parser.parse_args().testar:
        testar()
    else:
        desenho, dados = calcular()
        MAPA.write_text(desenho, encoding="utf8")
        SAIDA.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
