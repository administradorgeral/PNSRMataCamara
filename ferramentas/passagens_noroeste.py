"""Sensibilidade da continuidade entre a mata do noroeste e o parque. Nenhuma rota presumida."""
import json
from pathlib import Path

from pyproj import Transformer
import shapely as sh
from shapely.geometry import box

from cenas_noroeste import CAT, JANELA, ler

LADO = 200
CAMPOS = ("inventario", "municipal", "comum")
DADOS = Path(__file__).resolve().parents[1] / "publico/dados/entorno"


def ha(g):
    return round(g.area / 10000, 2)


def grade(deslocamento):
    x0, y0, x1, y1 = JANELA
    for x in range(x0+deslocamento, x1-LADO+1, LADO):
        for y in range(y0+deslocamento, y1-LADO+1, LADO):
            yield box(x, y, x+LADO, y+LADO)


def testar(base, isolada, parque, trechos, janela):
    """A mudança local deve reconectar o mesmo componente inteiro no desenho."""
    if janela.is_empty:
        return []
    reconecta = []
    for nome, desenho in trechos.items():
        novo = base | (desenho & janela)
        # Um único ponto interior basta para identificar o componente, pois
        # só foram adicionadas superfícies. Contato só em ponto não soma área.
        ponto = isolada.representative_point()
        grupo, = [p for p in sh.get_parts(novo) if p.geom_type == "Polygon" and p.covers(ponto)]
        if (grupo & parque).area > 0:
            if (isolada - grupo).area > .001:
                raise ValueError("O componente de referência mudou")
            reconecta.append(nome)
    return reconecta


def procurar(base, isolada, raiz, parque, raio, alternativas, deslocamento):
    saida = []
    n = 0
    for q in grade(deslocamento):
        n += 1
        # Para ligar os dois componentes, a intervenção precisa tocar ambos.
        if not q.intersects(isolada) or not q.intersects(raiz):
            continue
        def resultado(recorte):
            return testar(base, isolada, parque, alternativas, recorte - parque)
        total = resultado(q)
        if not total:
            continue
        fora, dentro = resultado(q-raio), resultado(q & raio)
        if not set(fora + dentro) <= set(total):
            raise ValueError("Inconsistência entre janela e subáreas")
        saida.append(dict(utm=[int(v) for v in q.bounds], inteira=total,
                          ate_500=dentro, alem_500=fora, central_100m=resultado(q.buffer(-50)),
                          fora_ha=ha(q-raio), dentro_parque_ha=ha(q & parque)))
    return dict(testadas=n, positivas=sorted(saida, key=lambda k: (-k["utm"][1], k["utm"][0])))


def medir(parque, zonas, subzona, estado, municipio, ligada):
    """Geometrias em EPSG:31983. Conserva o mesmo universo de área nos testes."""
    a, b = zonas[1:3]
    alvo = subzona & (b-a)
    comum = estado & municipio
    origens = dict(zip(CAMPOS, (estado & b, municipio & b, comum & b)))
    recuos, avaliacoes = {}, {}
    for nome, g in origens.items():
        avaliacoes[nome] = {}
        for d in (0, 5, 8, 9, 10, 15, 20):
            y = g.buffer(-d) if d else g
            avaliacoes[nome][str(d)] = dict(resta_ha=ha(alvo & y), ligada_ha=ha(alvo & ligada(y, parque)))
            if d in (5, 10):
                recuos[nome, d] = y
    base = recuos["comum", 10]
    raiz = ligada(base, parque)
    maior = max((g for g in sh.get_parts(base) if g.geom_type == "Polygon"),
                key=lambda g: (alvo & g).area)
    restantes = ((base - raiz - maior) & alvo).area
    if (maior & parque).area or (maior & alvo).area <= restantes:
        raise ValueError("Reexaminar os componentes que se separam")
    alternativas = {"inventario": recuos["inventario", 10], "municipal": recuos["municipal", 10],
                    "recuo_5": recuos["comum", 5]}
    grades = [procurar(base, maior, raiz, parque, a, alternativas, offset) for offset in (0, 100)]
    scl = ler("classificacao")[0]
    pan = ler("cbers")[0]
    # As grades WGS84 e SIRGAS aqui se sobrepõem numericamente. Isso não
    # estima o erro posicional das imagens nem das fontes vetoriais.
    t = Transformer.from_crs(31983, 32723, always_xy=True)
    for x in JANELA[::2]:
        for y in JANELA[1::2]:
            u, v = t.transform(x, y)
            if max(abs(u-x), abs(v-y)) > .01:
                raise ValueError("Reprojetar antes de comparar as grades")
    for i, item in enumerate(grades[0]["positivas"]):
        item["id"] = chr(65+i)
        x, y, _, topo = item["utm"]
        j, k = (x-JANELA[0])//20, (JANELA[3]-topo)//20
        itens = scl[k:k+10, j:j+10]
        if itens.size != 100 or (pan[k*10:k*10+100, j*10:j*10+100] <= 0).any():
            raise ValueError("Conferir cobertura das imagens")
        item["scl"] = {str(int(v)): int((itens == v).sum()) for v in set(itens.flat)}
    saida = dict(aviso="Sensibilidade cartográfica. Não comprova rotas, não delimita a ZA ou imóveis.",
                 epsg=31983, janela=JANELA, lado_m=LADO, faixa_m=[500, 1000],
                 cenas={k: v["sha256"] for k, v in CAT["camadas"].items()},
                 recuos_m=avaliacoes, parte_separada_ha=ha(maior & alvo), outros_separados_m2=round(restantes, 2),
                 ligada_10_com_recorte_3km_ha=ha(alvo & ligada((comum & zonas[-1]).buffer(-10), parque)),
                 grade=grades[0], deslocada_100m=grades[1])
    camadas = {**origens, "ligada": raiz, "separada": maior, "parque": parque.boundary, "faixa": a.boundary}
    return saida, camadas


def caminhos(g):
    # Conversão exclusiva para exibição sobre o raster de 2 m.
    ret = []
    for p in sh.get_parts(g.simplify(.8, preserve_topology=True)):
        if p.is_empty:
            continue
        pol = p.geom_type == "Polygon"
        for anel in [p.exterior, *p.interiors] if pol else [p]:
            pts = " ".join(f"{(x-JANELA[0])/2:.1f},{(JANELA[3]-y)/2:.1f}" for x, y in anel.coords)
            ret.append("M"+pts+("Z" if pol else ""))
    return "".join(ret)


def publicar(medidas, camadas):
    DADOS.mkdir(parents=True, exist_ok=True)
    (DADOS/"passagens.json").write_text(json.dumps(medidas, ensure_ascii=False, indent=2)+"\n", "utf8")
    simplificadas = {k: caminhos(g & box(*JANELA)) for k, g in camadas.items()}
    (DADOS/"desenhos-no.json").write_text(json.dumps(simplificadas, separators=(",", ":"))+"\n", "utf8")
    print("Noroeste", medidas["parte_separada_ha"], "ha separados no teste de recuo de 10 m")


if __name__ == "__main__":
    import comparar_matas as m
    # Usar as mesmas bases e checagens de cobertura do estudo principal.
    m.calcular(publicar_passagens=True)
