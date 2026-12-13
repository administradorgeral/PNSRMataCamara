"""Reproduz a leitura cumulativa apenas com os mapas locais."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree

from shapely.geometry import shape

import comparar_matas as m


def testar():
    pasta = m.DADOS
    with TemporaryDirectory() as tmp, patch.object(m, "DADOS", Path(tmp)):
        tabela, geo, _ = m.calcular(publicar_alcance=True)
        for ext in ["json", "geojson", "svg"]:
            nome = "alcance." + ext
            assert (pasta/nome).read_text("utf8") == (Path(tmp)/nome).read_text("utf8"), nome
    d = json.loads((pasta/"alcance.json").read_text("utf8"))
    t = d["total"]
    raios = d["raios_m"]
    assert list(map(int, raios)) == [500, 750, 1000, 1250, 1500, 2000, 3000]
    assert [r["ligada_externa_ha"] for r in raios.values()] == [0, 55.28, 101.31, 123.79, 134.18, 134.18, 134.18]
    assert tabela["faixas"][1]["continua_ha"] == raios["1000"]["ligada_externa_ha"]
    for r in raios.values():
        assert abs(r["ligada_externa_ha"]-r["ligada_500_1000_ha"]-r["ligada_alem_1000_ha"]) <= .011
    assert (t["ate_1000_ha"], t["alem_1000_ha"]) == (104.62, 29.56)
    for k in ("original_ha", "ate_1000_ha", "alem_1000_ha", "depende_recorte_1000_ha",
              "drenagem_km", "intersecao_ha", "trajeto_comum_ha", "drenagem_trajeto_comum_km"):
        assert abs(sum(s[k] for s in d["setores"].values())-t[k]) <= .021, k
    assert t["depende_recorte_1000_ha"] == d["setores"]["SO"]["depende_recorte_1000_ha"] == 3.31
    assert (t["original_ha"], t["intersecao_ha"], t["trajeto_comum_ha"]) == (134.18, 109.41, 65.42)
    for s in [t, *d["setores"].values()]:
        assert s["trajeto_comum_ha"] <= s["intersecao_ha"] <= s["menor_ha"] <= s["original_ha"] <= s["maior_ha"]
        assert s["recuo_m_ha"]["20"] <= s["recuo_m_ha"]["10"] <= s["recuo_m_ha"]["5"] <= s["original_ha"]
    ensaios = d["alinhamentos"]
    assert len(ensaios) == 33 and ensaios[0]["mapa"] == "original"
    assert {(r["mapa"], r["distancia_m"], *r["direcao"]) for r in ensaios[1:]} == {
        (nome, dist, i, j) for nome in ("municipal", "estadual") for dist in (5, 10)
        for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j}
    for r in ensaios:
        assert r["alem_1500_ha"] == 0 and abs(sum(r["setores_ha"].values())-r["ligada_externa_ha"]) < .021
    zona = d["zona"]
    assert len(zona["bases"]) == 3 and all("2026" not in nome for nome in zona["bases"])
    assert round(sum(zona[k] for k in ["total_em_acordo_2006_ha", "divergentes_2006_ha",
                                  "sem_classe_unica_2006_ha"]), 2) == t["original_ha"]
    assert zona["classes_iguais_2006_ha"]["ZUE-Desenvolvimento Turistico"] == 107.07
    assert zona["bases"]["zoneamento-ambiental-pda2019"]["uma_classe_ha"]["ZPED_ESCO"] == 79.34
    scl = d["sentinel"]
    assert scl["contagem_centros"] == {"4": 1076, "5": 7}
    assert scl["continua_na_classe_4_ha"] == scl["classe_4_ha"] == 42.74
    assert scl["alvo_no_ha"] == d["setores"]["NO"]["original_ha"]
    assert scl["outras_classes_ha"] == .29
    ElementTree.parse(pasta/"alcance.svg")
    figuras = json.loads((pasta/"alcance.geojson").read_text("utf8"))["features"]
    assert [g["properties"]["classe"] for g in figuras] == [
        "base", "referencia", "comum", "parque", "drenagem", "500", "1500", "subzona", "faces"]
    vias = d["faces_ibge"]
    for campo in ["original_ha", "trajeto_ha", "turismo_ha", "trajeto_turismo_ha"]:
        anterior = 0
        for partes in vias["distancias_m"].values():
            assert anterior <= partes[campo]
            anterior = partes[campo]
            assert abs(sum(p[campo] for p in partes["setores"].values())-anterior) < .021
    assert [v["trajeto_ha"] for v in vias["distancias_m"].values()] == [1.89, 5.29, 11.47, 26.64]
    assert vias["ampliada_25m"]["trajeto_ha"] == 5.29
    assert vias["distancias_m"]["25"]["trajeto_turismo_ha"] == 3.45
    par = vias["comparacao_25m"]
    assert par["uniao"]["trajeto_ha"] == 2.41 and par["intersecao"]["trajeto_ha"] == 1.68
    focos = figuras[-1]["properties"]["focos"]
    assert len(focos) == 13 and focos[0]["nome"] == "ESTRADA CARMEM RIBEIRO SALVETTI"
    assert all(shape(f["geometry"]).length > 0 for f in focos)
    assert figuras[-2]["properties"] == geo["features"][-1]["properties"]
    assert all(shape(g["geometry"]).is_valid for g in figuras)
    print("OK | 7 distâncias, 33 alinhamentos, 4 setores, SCL, zoneamentos e arquivos reproduzidos")


if __name__ == "__main__":
    testar()
