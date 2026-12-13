"""Verificação exclusivamente cartográfica da mata comum ligada além de 500 m."""
import json
from functools import reduce
from operator import and_
from math import hypot
from pathlib import Path

from rasterio.features import geometry_mask, shapes
import numpy as np
import shapely as sh
from shapely.affinity import translate
from shapely.geometry import box, shape

from cenas_noroeste import CAT, JANELA, grade, ler
from conferir_cnuc import verificar
import faces_entorno

RAIZ = Path(__file__).resolve().parents[1]
URBANO = {
    "zoneamento-pmd2006-vigente": "803f6bbcfa9bbb180b98bf20678f84d98353f75aaa618c7837c58c9db8c10143",
    "zoneamento-pmd2006-do-kmz": "3bdf4c109c5967b0c2dd2ba64e060cdacb0ccf421f1e59a3bd3f71c274d53dac",
    "zoneamento-ambiental-pda2019": "9de636f044f288f4caf319bbe2d340322de4777cda258348cc8f8f46c2742c82",
}
RAIOS = (500, 750, 1000, 1250, 1500, 2000, 3000)


def ha(g):
    return round(g.area / 10000, 2)


def km(g):
    return round(g.length / 1000, 2)


def checar_particao(partes, total):
    if abs(sum(g.area for g in partes) - total.area) > .01:
        raise ValueError("As parcelas não fecham em m²")


def zoneamento(nome, alvo, projetar):
    """Atribuir classe apenas onde não há sobreposição e conferir vazios."""
    arquivo = RAIZ / "fontes_externas/geodados/geojson" / (nome+".geojson")
    verificar(arquivo, URBANO[nome])
    grupos = {}
    reparos = []
    for f in json.loads(arquivo.read_text("utf8"))["features"]:
        g = projetar(shape(f["geometry"]))
        if not sh.envelope(g).intersects(alvo):
            continue
        p = f["properties"]
        classe = p.get("zona") or p.get("name") or p.get("codigo_classe")
        if not g.is_valid:
            # Um caminho inválido no KMZ em Central. Conservar o arquivo-fonte
            # e testar a concordância de duas operações somente na área medida.
            partes = [a for sub in sh.get_parts(sh.make_valid(g))
                      for a in sh.get_parts(sub) if a.geom_type == "Polygon"]
            pol = sh.union_all(partes)
            dif = ((pol ^ g.buffer(0)) & alvo).area
            if dif > .01 or not pol.is_valid:
                raise ValueError("Rever a geometria de " + classe)
            reparos.append(dict(classe=classe, motivo=sh.is_valid_reason(g), diferenca_m2=round(dif, 3)))
            g = pol
        trecho = g & alvo
        if trecho.area > 0:
            grupos.setdefault(classe, []).append(trecho)
    classes = {k: sh.union_all(gs) for k, gs in grupos.items()}
    zonas = list(classes.values())
    duplas = sh.union_all([g & z for i, g in enumerate(zonas) for z in zonas[:i]])
    vazio = alvo-sh.union_all(zonas)
    exclusivas = {k: g-duplas for k, g in classes.items()}
    checar_particao([vazio, duplas, *exclusivas.values()], alvo)
    return exclusivas, dict(sha256=URBANO[nome], reparos_na_copia=reparos,
                            sem_classe_m2=round(vazio.area, 2), sobreposicao_m2=round(duplas.area, 2),
                            uma_classe_ha={k: ha(g) for k, g in exclusivas.items()})


def comparar_zonas(alvo, projetar):
    arquivos = [zoneamento(n, alvo, projetar) for n in URBANO]
    a, b = arquivos[0][0], arquivos[1][0]
    if a.keys() != b.keys():
        raise ValueError("Conferir nomes das classes de 2006")
    consenso = {k: a[k] & b[k] for k in a}
    distintas = (sh.union_all(list(a.values())) & sh.union_all(list(b.values()))) - sh.union_all(list(consenso.values()))
    resto = alvo - sh.union_all([*consenso.values(), distintas])
    checar_particao([*consenso.values(), distintas, resto], alvo)
    return consenso["ZUE-Desenvolvimento Turistico"], dict(bases={k: arq[1] for k, arq in zip(URBANO, arquivos)},
                classes_iguais_2006_ha={k: ha(g) for k, g in consenso.items()},
                divergentes_2006_ha=ha(distintas), sem_classe_unica_2006_ha=ha(resto),
                total_em_acordo_2006_ha=ha(sh.union_all(list(consenso.values()))))


def conferir_cena(ligada, alvo, parque, tocar):
    """Usar a classe nativa de 20 m, sem reamostrar a imagem de cor natural."""
    janela = box(*JANELA)
    if not janela.covers(alvo):
        raise ValueError("A cena não cobre a parcela NO")
    scl = ler("classificacao")[0]
    mascara = geometry_mask([alvo], scl.shape, grade(20), invert=True)
    celulas = np.argwhere(mascara & (scl != 4))
    classe = {str(int(x)): int((scl[mascara] == x).sum()) for x in np.unique(scl[mascara])}
    # O cálculo de superfície usa todos os polígonos da classe 4 intersectados
    # com o vetor. A contagem de centros serve exclusivamente para localizar pixels.
    veg = sh.union_all([shape(poly) for poly, v in shapes(scl, mask=(scl == 4), transform=grade(20))])
    suporte = (ligada & janela) & veg
    propria = tocar(suporte, parque) & alvo
    if abs((tocar(ligada & janela, parque) & alvo).area-alvo.area) > .01:
        raise ValueError("A janela recorta a ligação do noroeste")
    return dict(sha256_scl=CAT["camadas"]["classificacao"]["sha256"], contagem_centros=classe,
                pixels_linha_coluna=celulas.tolist(), alvo_no_ha=ha(alvo),
                classe_4_ha=ha(veg & alvo), outras_classes_ha=ha(alvo-veg),
                continua_na_classe_4_ha=ha(propria))


def deslocar(inventario, municipal, parque, limite, tocar):
    """Original e 32 simulações. O parque, os anéis e os setores ficam fixos."""
    # Margem de 30 m maior que a maior translação. Fontes já recortadas a 3 km.
    area = box(*limite.buffer(30).bounds)
    e, m = inventario & area, municipal & area
    for d in (5, 10):
        for nome, mover, fixa in [("municipal", m, e), ("estadual", e, m)]:
            for i, j in [(1,0), (-1,0), (0,1), (0,-1), (1,1), (1,-1), (-1,1), (-1,-1)]:
                passo = d/hypot(i, j)
                alterada = translate(mover, i*passo, j*passo)
                g = tocar((alterada & fixa) & limite, parque)
                if g.intersects(limite.boundary):
                    raise ValueError("Aumentar o recorte antes de medir deslocamentos")
                yield dict(mapa=nome, distancia_m=d, direcao=[i,j]), g


def calcular(parque, zonas, quadrantes, local, estado, municipio, rios, tocar, projetar):
    a, b, dois, tres = zonas[1:]
    comum = estado & municipio
    por_raio, ligadas = {}, {}
    for raio in RAIOS:
        limite = parque.buffer(raio, quad_segs=512)
        rede = tocar(comum & limite, parque)
        ext = rede-a
        ligadas[raio] = rede
        por_raio[str(raio)] = dict(faixa_adicional_ha=ha(limite-a), ligada_externa_ha=ha(ext),
                                   ligada_500_1000_ha=ha(ext & b), ligada_alem_1000_ha=ha(ext-b),
                                   drenagem_na_ligada_km=km(ext & rios), na_subzona_ha=ha(ext & local))
    inicial = ligadas[2000]
    alvo = inicial-a
    if inicial.intersects(dois.boundary) or (inicial ^ ligadas[3000]).area > .01:
        raise ValueError("O recorte de 2 km alterou a conectividade")
    # A mesma superfície pode estar ligada em cada desenho por trajetos distintos.
    redes = [inicial]
    testes = [dict(mapa="original", distancia_m=0, direcao=[0,0])]
    for identificacao, g in deslocar(estado, municipio, parque, dois, tocar):
        redes.append(g)
        testes.append(identificacao)
    for item, g in zip(testes, redes):
        item["ligada_externa_ha"] = ha(g-a)
        item["setores_ha"] = {n: ha((g-a) & q) for n,q in quadrantes.items()}
        item["alem_1500_ha"] = ha(g-parque.buffer(1500, quad_segs=512))
    consenso = reduce(and_, redes)
    trajeto = tocar(consenso, parque)
    recuos = {d: tocar((comum & dois).buffer(-d), parque) for d in [5, 10, 20]}
    if (trajeto-inicial).area > .01 or (consenso-inicial).area > .01:
        raise ValueError("Resultado fora do desenho original")
    def medir(q):
        setor = q-a
        g = alvo & setor
        fixo = trajeto & setor
        valores = [ha(t & setor) for t in redes]
        return dict(original_ha=ha(g), ate_1000_ha=ha(g & b), alem_1000_ha=ha(g-b),
                    depende_recorte_1000_ha=ha((g & b)-ligadas[1000]),
                    drenagem_km=km(g & rios), subzona_ha=ha(g & local),
                    menor_ha=min(valores), maior_ha=max(valores),
                    intersecao_ha=ha(consenso & setor), trajeto_comum_ha=ha(fixo),
                    drenagem_trajeto_comum_km=km(fixo & rios),
                    recuo_m_ha={str(d):ha(r & setor) for d,r in recuos.items()})
    setores = {n: medir(q) for n,q in quadrantes.items()}
    checar_particao([q & alvo for q in quadrantes.values()], alvo)
    turismo, zona = comparar_zonas(alvo, projetar)
    faces, viario, focos = faces_entorno.medir(parque, alvo, trajeto-a, turismo, quadrantes)
    dados = dict(descricao="Ensaio com os mapas existentes. Não é delimitação da ZA, imóvel ou passagem de fauna.",
                 epsg=31983, distancia_inicial_m=500, limite_busca_m=2000, raios_m=por_raio,
                 setores=setores, total=medir(tres), alinhamentos=testes,
                 zona=zona, faces_ibge=faces,
                 sentinel=conferir_cena(inicial, alvo & quadrantes["NO"], parque, tocar))
    # Formas simplificadas só na exportação para a tela.
    grupos = [("base", inicial & (a-parque)), ("referencia", alvo), ("comum", trajeto-a),
              ("parque", parque), ("drenagem", rios & parque.buffer(1500, quad_segs=512)),
              ("500", a.boundary), ("1500", parque.buffer(1500, quad_segs=512).boundary),
              ("subzona", local.boundary), ("faces", viario)]
    return dados, grupos, focos


def publicar(dados, grupos, feicao, diretorio, janela, focos):
    geo = dict(type="FeatureCollection", features=[feicao(k, g) for k,g in grupos])
    subzona = next(f for f in geo["features"] if f["properties"]["classe"] == "subzona")
    subzona["properties"]["janela_exterior"] = list(janela)
    vias = next(f for f in geo["features"] if f["properties"]["classe"] == "faces")
    vias["properties"]["focos"] = [
        dict(nome=n, ha=a, geometry=feicao("trecho", g)["geometry"]) for n,g,a in focos
    ]
    (diretorio/"alcance.geojson").write_text(json.dumps(geo, separators=(",", ":"))+"\n", "utf8")
    (diretorio/"alcance.json").write_text(json.dumps(dados, indent=2, ensure_ascii=False)+"\n", "utf8")
    print("Mata ligada além de 500 m", dados["total"])
