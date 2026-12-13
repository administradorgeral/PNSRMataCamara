"""Regressão da triagem sem rede. Com --acervo também refaz a simulação a partir das cópias locais."""
import argparse
import json

from shapely.geometry import box

from conferir_painel_verde import TEMAS, calcular, m, medir, motivo


def testar(acervo):
    assert motivo("intervencao", {"Ref_Geo": 1}) == "sede"
    assert motivo("supressao", {"Ref_Geo": 0, "Info_GEO": "Localização aproximada"}) == "aproximada"
    assert motivo("supressao", {"Ref_Geo": 0, "Info_GEO": "Área de Supressão"}) is None
    dados = {t: [] for t in TEMAS}
    # A mesma área em duas fichas e em dois temas. O terceiro polígono só toca a borda.
    dados["intervencao"] = [box(0, 0, 2, 2)] * 2 + [box(4, 1, 6, 2)]
    dados["reparacao"] = [box(0, 0, 2, 2)]
    dados["supressao"] = [box(3.5, 0, 5, 1)]
    teste = medir(dados, box(0, 0, 4, 4))
    assert teste["intervencao"]["feicoes"] == 2
    assert teste["supressao"]["acima_1_m2"] == 0
    assert teste["uniao_temas_m2"] == 4.5 and teste["autuacao_e_reparacao_m2"] == 4
    publica = json.loads((m.DADOS / "painel-verde.json").read_text("utf8"))
    assert publica["filtro_janela"] == dict(total=407, sede=6, aproximada=1, retidas=400)
    assert publica["mata_500_1000"]["uniao_temas_m2"] == 3303
    assert publica["mata_ligada_500_1000"]["uniao_temas_m2"] == 470.8
    for grupo in [*publica["faixas_externas_m"].values(), *publica["quadrantes_mata_500_1000"].values(),
                  publica["mata_500_1000"], publica["mata_ligada_500_1000"]]:
        assert set(grupo) == set(TEMAS) | {"uniao_temas_m2", "autuacao_e_reparacao_m2"}
        areas = []
        for tema in TEMAS:
            assert set(grupo[tema]) == {"uniao_m2", "feicoes", "acima_1_m2"}
            assert 0 <= grupo[tema]["acima_1_m2"] <= grupo[tema]["feicoes"]
            areas.append(grupo[tema]["uniao_m2"])
        assert max(areas) <= grupo["uniao_temas_m2"] <= sum(areas) + .3
    if acervo:
        assert publica == json.loads(json.dumps(calcular()))
    print("OK · filtros, bordas, duplicações, áreas e agregação" + (", reprodução integral" if acervo else ""))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--acervo", action="store_true")
    testar(cli.parse_args().acervo)
