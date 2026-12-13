"""Repetir o ensaio patrimonial sem rede, preservando os originais."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely.geometry import shape

import patrimonio as pat


def testar():
    pasta = pat.m.DADOS
    with TemporaryDirectory() as tmp:
        pat.gerar(Path(tmp))
        for f in Path(tmp).iterdir():
            atual = pasta / f.name
            if f.suffix == ".png":
                assert atual.read_bytes() == f.read_bytes()
            else:
                assert atual.read_text("utf8") == f.read_text("utf8")
    d = json.loads((pasta/"patrimonio.json").read_text("utf8"))
    assert d["iphan"][0]["belas_artes"] == "1941-01-22"
    assert d["iphan"][1]["historico"] == "1950-02-15"
    assert d["reparos"][0]["diferenca_m2"] == 0
    assert d["toca_limite"] == {"municipal":True,"estadual":True,"comum":False}
    assert set(d["cnefe"]["linhas"]) == {"parque", "brasital", "sitio"}
    for id_,dist,tot,liga in [("brasital",943,3.55,7.43),("sitio",2864,3.85,5.40)]:
        s = d["locais"][id_]
        assert s["distancia_divisa_m"] == dist
        j = s["janelas"]
        assert j["250"]["area_ha"] == 19.63
        assert j["250"]["vegetacao"]["comum"]["total_ha"] == tot
        assert j["250"]["vegetacao"]["municipal"]["ligada_ha"] == liga
        for k in ["estadual","comum"]:
            assert j["250"]["vegetacao"][k]["ligada_ha"] == 0
        for k in ["municipal","estadual","comum"]:
            anteriores = [0,0]
            for r in ["100","250","500"]:
                v = j[r]["vegetacao"][k]
                assert v["ligada_recorte_3000_ha"] <= v["ligada_ha"] <= v["total_ha"] <= j[r]["area_ha"]
                assert v["ligada_alem_500_ha"] <= v["ligada_ha"]
                assert v["total_ha"] >= anteriores[0] and v["ligada_ha"] >= anteriores[1]
                anteriores = [v["total_ha"],v["ligada_ha"]]
                assert j[r]["vegetacao"]["comum"]["total_ha"] <= v["total_ha"]
    assert d["locais"]["sitio"]["janelas"]["250"]["alem_3000_ha"] == 3.46
    assert d["separacao_brasital"]["entre_poligonos_m"] == 5.89
    assert d["separacao_brasital"]["fora_municipal_m"] == 0
    geo = json.loads((pasta/"patrimonio.geojson").read_text("utf8"))
    assert len(geo["features"]) == 16
    assert all(shape(g["geometry"]).is_valid for g in geo["features"])
    assert sum(g["properties"]["classe"] == "janela" for g in geo["features"]) == 6
    print("OK · IPHAN, CNEFE local, cartas, 18 leituras, áreas e separação. Arquivos reproduzidos.")


if __name__ == "__main__":
    testar()
