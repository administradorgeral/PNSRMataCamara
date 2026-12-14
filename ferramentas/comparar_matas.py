"""Triagem de vegetação mapeada além de 500 m. Sem delimitação jurídica."""
import json
from pathlib import Path

import shapely as sh
from shapely.geometry import box, mapping, shape
from pyproj import Transformer

from subzona_pda import medir_subzona
from conferir_cnuc import carregar_parque, verificar

RAIZ = Path(__file__).resolve().parents[1]
FONTES = RAIZ / "fontes_externas"
DADOS = RAIZ / "publico/dados/entorno"
ARQUIVOS = {
    "inventario-sp/inventario-florestal-2020-entorno.geojson": "9b4b1ea12409ca194a205a6933b9db04bb8b2c1f92dbe41d636d3f7ed83fb81a",
    "geodados/geojson/vegetacao-arborea-municipal.geojson": "4f162fce34b9f96d84874113694b8ff0a4d248f92370bfa4abeb948362d6e23c",
    "geodados/geojson/hidrografia-municipal.geojson": "8c377307fb761320df02a868cc09fc7d4b13a39cda90d34022f6cc55f2fab8ad",
    "geodados/geojson/territorio-municipal.geojson": "674cabb96786402179f2cf59307144eb40b2defc5ce8e800197a2b157eca5193",
}
UTM = Transformer.from_crs(4326, 31983, always_xy=True)
LL = Transformer.from_crs(31983, 4326, always_xy=True)
RAIOS = (0, 500, 1000, 2000, 3000)


def projetar(geom, t=UTM):
    return sh.transform(geom, t.transform, interleaved=False)


def carregar(nome):
    arquivo = FONTES / nome
    esperado = ARQUIVOS[nome]
    # Este GeoJSON já estava no Git com LF e no acervo de origem com CRLF.
    # Aceitar exclusivamente as duas assinaturas verificadas, sem regravar a fonte.
    if nome == "geodados/geojson/territorio-municipal.geojson" and b"\r\n" not in arquivo.read_bytes():
        esperado = "16fa8446c679e34a774494914737243fb7fb9e5f2b0d5e160666a81f36890f63"
    verificar(arquivo, esperado)
    return json.loads(arquivo.read_text("utf8"))


def recortar(dados, limite, tipo):
    partes = []
    for f in dados["features"]:
        g = shape(f["geometry"])
        for item in sh.get_parts(g):
            if item.geom_type != tipo:
                continue
            p = projetar(item)
            if not p.intersects(limite):
                continue
            if not p.is_valid:
                raise ValueError(f"Geometria inválida em {f.get('id')}: {sh.is_valid_reason(p)}")
            partes.append(p & limite)
    return sh.union_all(partes)


def tocam_parque(geom, parque):
    # Continuidade da área desenhada, mesmo por uma garganta estreita.
    # Contato só em ponto ou borda não é interseção de área.
    return sh.union_all([p for p in sh.get_parts(geom)
                         if p.geom_type == "Polygon" and (p & parque).area > 0])


def area(geom):
    return round(geom.area / 10000, 2)


def medir(anel, estado, municipio, junto, linhas):
    a, b, ambos = estado & anel, municipio & anel, junto & anel
    if abs((a & b).area - ambos.area) > .1:
        raise ValueError("Inconsistência no recorte")
    return dict(faixa_ha=area(anel), inventario_ha=area(a), municipal_ha=area(b),
                comum_ha=area(ambos), so_inventario_ha=area(a-b), so_municipal_ha=area(b-a),
                drenagens_em_comum_km=round((linhas & ambos).length / 1000, 2))


def feicao(chave, geom):
    # Só a visualização é simplificada. Usar a base métrica para medições.
    g = projetar(geom.simplify(1.5, preserve_topology=True), LL)
    if not g.is_valid or g.is_empty:
        raise ValueError(chave)
    return dict(type="Feature", properties={"classe": chave}, geometry=mapping(g))


def calcular(publicar_passagens=False, publicar_alcance=False):
    parque = carregar_parque()
    zonas = [parque]+[parque.buffer(r, quad_segs=512) for r in RAIOS[1:]]
    limite = zonas[-1]
    inventario, vegetacao, rios, cidade = map(carregar, ARQUIVOS)
    if (inventario["crs"]["properties"]["name"] != "urn:ogc:def:crs:EPSG::4326"
            or inventario["totalFeatures"] != len(inventario["features"])
            or len({f["id"] for f in inventario["features"]}) != inventario["totalFeatures"]):
        raise ValueError("Rever CRS ou paginação do WFS")
    if not box(-47.18, -23.59, -47.04, -23.44).contains(projetar(limite, LL)):
        raise ValueError("A consulta WFS não cobre a análise")
    if not projetar(shape(cidade["features"][0]["geometry"])).covers(limite):
        raise ValueError("Faixa fora do município")
    # Somente floresta, sem a formação pioneira fluvial. Ignorar linhas na base de árvores.
    florestas = {"features": [f for f in inventario["features"] if f["properties"]["IBGE"] == "D"]}
    estado = recortar(florestas, limite, "Polygon")
    municipio = recortar(vegetacao, limite, "Polygon")
    linhas = recortar(rios, limite, "LineString")
    comum = estado & municipio
    faixas = []
    for i, (dentro, fora) in enumerate(zip(zonas, zonas[1:])):
        anel = fora - dentro
        linha = medir(anel, estado, municipio, comum, linhas)
        continua = tocam_parque(comum & fora, parque) & anel
        linha.update(de_m=RAIOS[i], ate_m=RAIOS[i+1], continua_ha=area(continua))
        if area(continua) > linha["comum_ha"]:
            raise ValueError("Área contínua fora do total")
        faixas.append(linha)
    if abs(sum(l["faixa_ha"] for l in faixas)-area(limite-parque)) > .03:
        raise ValueError("Faixas sobrepostas ou incompletas")

    # Quadrantes exploratórios a partir do centroide, usando norte da grade UTM.
    x, y = parque.centroid.coords[0]
    oeste, sul, leste, norte = limite.bounds
    quadrantes = {"NO": box(oeste, y, x, norte), "NE": box(x, y, leste, norte),
                  "SO": box(oeste, sul, x, y), "SE": box(x, sul, leste, y)}
    adicional = zonas[2] - zonas[1]
    trecho = comum & adicional
    ligada = tocam_parque(comum & zonas[2], parque) & adicional
    setores = {}
    for nome, parte in quadrantes.items():
        setores[nome] = medir(adicional & parte, estado, municipio, comum, linhas)
        setores[nome]["continua_ha"] = area(ligada & parte)
    for k in setores["NO"]:
        if abs(sum(d[k] for d in setores.values())-faixas[1][k]) > .03:
            raise ValueError(f"Rever soma de {k} nos quadrantes")
    # Retrações deliberadas ilustram a sensibilidade a passagens estreitas.
    # Não são medidas de erro cartográfico nem distâncias para a fauna.
    subzona, local = medir_subzona(parque, zonas, quadrantes, trecho, ligada, linhas, projetar)
    recuos = subzona['retracao_m_ligada_500_1000_ha'] = {}
    sensibilidade = {}
    for d in [5, 10, 20]:
        interior = (comum & zonas[2]).buffer(-d)
        restante = tocam_parque(interior, parque) & adicional
        sensibilidade[d] = area(restante)
        recuos[str(d)] = area(restante & local)
    tabela = dict(unidade="CNUC 5060.35.3845", base="SIRGAS 2000 / UTM 23S, EPSG:31983",
                  natureza="Simulação histórica. Não delimita a zona, imóveis ou corredores funcionais.",
                  sha256=ARQUIVOS, centroide_utm_m=[round(x, 2), round(y, 2)],
                  faixas=faixas, quadrantes_500_1000=setores, retracao_m_continua_ha=sensibilidade)
    ate_500 = tocam_parque(comum & zonas[2], parque) & (zonas[1] - parque)
    tabela["subzona_pda"] = subzona
    if publicar_alcance:
        import alcance_matas as am
        dados, conjunto, focos = am.calcular(parque, zonas, quadrantes, local, estado, municipio,
                                      linhas, tocam_parque, projetar)
        am.publicar(dados, conjunto, feicao, DADOS, projetar(local - zonas[1], LL).bounds, focos)
        previa = [(k,g) for k,g in conjunto if k != "faces"]
        (DADOS/"alcance.svg").write_text(desenho(previa, tabela)+"\n", "utf8")
    if publicar_passagens:
        import passagens_noroeste as pn
        medidas, camadas = pn.medir(parque, zonas, local, estado, municipio, tocam_parque)
        if medidas["recuos_m"]["comum"]["10"]["ligada_ha"] != recuos["10"]:
            raise ValueError("Rever continuidade da subzona")
        pn.publicar(medidas, camadas)
    grupos = [("interior", ate_500), ("outra", trecho - ligada), ("ligada", ligada), ("parque", parque),
              ("drenagem", linhas & zonas[2]), ("500", zonas[1].boundary), ("1000", zonas[2].boundary),
              ("subzona", local.boundary)]
    feicoes = [feicao(k, g) for k, g in grupos]
    # A janela de consulta só enquadra a parte exterior. Não publicar um
    # polígono de inclusão nem coordenadas de imóveis no dossiê.
    alvo = next(f for f in feicoes if f["properties"]["classe"] == "subzona")
    alvo["properties"]["janela_exterior"] = list(projetar(local - zonas[1], LL).bounds)
    return tabela, dict(type="FeatureCollection", features=feicoes), grupos


def desenho(grupos, tabela):
    """Prévia vetorial na mesma grade métrica. Eixos e barra em metros reais."""
    x, y = tabela["centroide_utm_m"]
    formas = dict(grupos)
    maior = "1500" if "1500" in formas else "1000"
    a, b, c, d = sh.total_bounds([formas[maior], formas["subzona"]])
    w, h = round(c-a+390), round(d-b+380)
    def xy(u, v):
        return round(u-a+195), round(d-v+190)
    cx, cy = xy(x, y)
    cab = 480
    rod = 960
    h_tot = h + cab + rod
    if maior == "1500":
        titulo_doc = ("Vegetação ligada além de 500 m em ocre. Em verde escuro, a parte que "
                      "mantém caminho comum nos 33 alinhamentos. Simulação histórica até 1.500 m.")
        titulo_vis = "Alcance contínuo da mata além de 500 m (ensaio de 33 alinhamentos)"
        sub_vis = "134,18 ha ligados no original · 65,42 ha com caminho comum · saturação plena em 1,5 km"
        leg = [
            ("#d4e2ca", "#254931", "Parque (120,05 ha)"),
            ("#006647", "none", "Caminho comum nos 33 (65,42 ha)"),
            ("#db9227", "none", "Ligada além de 500 m (134,18 ha)"),
            ("#6eb39b", "none", "Mata ligada até 500 m (187,00 ha)"),
            ("#2482b2", "none", "Drenagem municipal (4,67 km)"),
            ("#9c400d", "none", "Faixa de 500 m (proposta atual)"),
            ("#47365d", "none", "Raio 1,5 km (saturação 0 m)"),
            ("#ae145b", "none", "Subzona ZPPB 2019 (40,09 ha)"),
        ]
        marco = "SIRGAS 2000 / UTM 23S · INV SP 2020 + PDA 2019 · SNUC arts. 25, 27 e 28 · sem efeito cadastral"
    else:
        titulo_doc = "Subzona de biodiversidade do PDA e vegetação coincidente entre 500 e 1.000 m do parque. Simulação histórica."
        titulo_vis = "Subzona ZPPB do PDA 2019 e mata comum entre 500 m e 1 km"
        sub_vis = "214,08 ha em comum (500–1.000 m) · 101,31 ha ligados no recorte · 51,15 ha da ZPPB além de 500 m a noroeste"
        leg = [
            ("#d4e2ca", "#254931", "Parque (120,05 ha)"),
            ("#6eb39b", "none", "Mata até 500 m (187,00 ha)"),
            ("#006647", "none", "Ligada 500–1.000 m (101,31 ha)"),
            ("#a0c88a", "#476c34", "Demais matas em comum"),
            ("#2482b2", "none", "Drenagem municipal"),
            ("#9c400d", "none", "Faixa de 500 m"),
            ("#47365d", "none", "Raio de 1.000 m (1 km)"),
            ("#ae145b", "none", "Subzona ZPPB PDA 2019"),
        ]
        marco = "SIRGAS 2000 / UTM 23S · INV SP 2020 + PDA 2019 · LC 103/2020 arts. 11–13 · sem efeito cadastral"

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-cab} {w} {h_tot}" width="1200" height="{round(1200*h_tot/w)}">',
           f'<title>{titulo_doc}</title>',
           f'<rect x="0" y="{-cab}" width="{w}" height="{h_tot}" fill="#faf9f3"/>',
           f'<rect x="0" y="0" width="{w}" height="{h}" fill="#f2f1e9"/>',
           f'<text x="110" y="{-cab+190}" font-family="Georgia, \'Times New Roman\', serif" font-size="178" font-weight="bold" fill="#193a2d">{titulo_vis}</text>',
           f'<text x="110" y="{-cab+350}" font-family="system-ui, -apple-system, \'Segoe UI\', sans-serif" font-size="112" fill="#4d6053">{sub_vis}</text>',
           f'<line x1="110" y1="{-cab+415}" x2="{w-110}" y2="{-cab+415}" stroke="#c7d0bd" stroke-width="8"/>',
           f'<path d="M0 {cy}h{w} M{cx} 0v{h}" stroke="#888a7a" stroke-dasharray="21 22" stroke-width="7"/>']
    estilos = {"parque": 'fill="#d4e2ca" stroke="#254931" stroke-width="17"',
               "interior": 'fill="#6eb39b"',
               "ligada": 'fill="#006647"', "outra": 'fill="#a0c88a" stroke="#476c34" stroke-width="4"',
               "drenagem": 'fill="none" stroke="#2482b2" stroke-width="9"',
               "subzona": 'fill="none" stroke="#ae145b" stroke-width="18" stroke-dasharray="76 22 13 22"',
               "500": 'fill="none" stroke="#9c400d" stroke-width="20"',
               "1000": 'fill="none" stroke="#47365d" stroke-width="17" stroke-dasharray="51 31"'}
    estilos.update({"base": estilos["interior"], "referencia": 'fill="#db9227"',
                    "comum": estilos["ligada"], "1500": estilos["1000"]})
    for chave, g in grupos:
        for parte in sh.get_parts(g.simplify(2)):
            pol = parte.geom_type == "Polygon"
            aneis = [parte.exterior, *parte.interiors] if pol else [parte]
            paths = ["M"+" ".join("%d,%d" % xy(*p) for p in anel.coords)+("Z" if pol else "")
                     for anel in aneis]
            svg.append(f'<path fill-rule="evenodd" {estilos[chave]} d="{" ".join(paths)}"/>')
    svg.append('<g font-family="system-ui, -apple-system, \'Segoe UI\', sans-serif" font-size="152" font-weight="bold" fill="#1d3023" '
               'stroke="#f2f1e9" stroke-width="28" paint-order="stroke" stroke-linejoin="round">')
    for nome, u, v in [("NO", 90, 210), ("NE", w-320, 210), ("SO", 90, h-85),
                       ("SE", w-320, h-85), ("Parque", cx-340, cy+70)]:
        svg.append(f'<text x="{u}" y="{v}">{nome}</text>')
    svg += [f'<text x="{w-1120}" y="{h-220}" font-size="126">500 m</text>',
            f'<text x="{w-310}" y="410" font-size="120" text-anchor="middle">N</text></g>',
            f'<path d="M{w-310} 230v-130l-34 60m34-60l34 60" fill="none" stroke="#172f28" stroke-width="18" stroke-linecap="round"/>',
            f'<path d="M{w-1145} {h-203}v70h500v-70" fill="none" stroke="#172f28" stroke-width="22"/>',
            f'<rect x="90" y="{h+50}" width="{w-180}" height="{rod-100}" rx="34" fill="#fffefa" stroke="#c7d0bd" stroke-width="8"/>',
            '<g font-family="system-ui, -apple-system, \'Segoe UI\', sans-serif" font-size="104" fill="#283e33">']
    col_w = (w - 320) // 2
    for idx, (cor, borda, rot) in enumerate(leg):
        lx = 160 + (idx % 2) * col_w
        ly = h + 135 + (idx // 2) * 145
        st = f' stroke="{borda}" stroke-width="8"' if borda != "none" else ""
        svg.append(f'<rect x="{lx}" y="{ly}" width="80" height="80" rx="14" fill="{cor}"{st}/>'
                   f'<text x="{lx+112}" y="{ly+68}">{rot}</text>')
    svg.append(f'<line x1="160" y1="{h+720}" x2="{w-160}" y2="{h+720}" stroke="#e2e6da" stroke-width="6"/>')
    svg.append(f'<text x="160" y="{h+815}" font-size="94" fill="#4d6053">{marco}</text>')
    svg.append('</g></svg>')
    return "\n".join(svg)


if __name__ == "__main__":
    DADOS.mkdir(exist_ok=True, parents=True)
    tabela, geo, grupos = calcular(publicar_passagens=True, publicar_alcance=True)
    (DADOS/"faixas.json").write_text(json.dumps(tabela, indent=2, ensure_ascii=False)+"\n", "utf8")
    (DADOS/"triagem.geojson").write_text(json.dumps(geo, separators=(",", ":"))+"\n", "utf8")
    (DADOS/"matas.svg").write_text(desenho(grupos, tabela)+"\n", "utf8")
    print(json.dumps(tabela, ensure_ascii=False))
