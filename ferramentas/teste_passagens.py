"""Reproduz o ensaio, testa os controles e valida a ficha sem gravar respostas."""
import json
from pathlib import Path

import pymupdf
from shapely.geometry import box

import comparar_matas as m
import passagens_noroeste as pn
from cenas_noroeste import ler

PASTA = Path(__file__).resolve().parents[1] / "publico/dados/entorno"


def testar():
    # Um toque no vértice não forma um componente contínuo de área.
    parque = box(0, 0, 1, 1)
    alvo = box(2, 2, 3, 3)
    ligacoes = {"toque": box(1, 1, 2, 2), "area": box(.5, .5, 2.5, 2.5)}
    assert pn.testar(parque | alvo, alvo, parque, ligacoes, box(0, 0, 3, 3)) == ["area"]
    assert pn.testar(parque | alvo, alvo, parque, ligacoes, box(1, 1, 2, 2)) == []
    for nome in ["cbers", "sentinel", "classificacao"]:
        ler(nome)
    d = json.loads((PASTA/"passagens.json").read_text("utf8"))
    valores = d["recuos_m"]
    for nome, linhas in valores.items():
        anterior = 1e10
        for item in linhas.values():
            assert 0 <= item["ligada_ha"] <= item["resta_ha"] <= anterior
            anterior = item["resta_ha"]
    assert valores["comum"]["10"] == {"ligada_ha": .22, "resta_ha": 32.07}
    assert d["parte_separada_ha"] == 31.85 and d["outros_separados_m2"] == 8.79
    assert d["ligada_10_com_recorte_3km_ha"] == .22
    assert [valores[k]["10"]["ligada_ha"] for k in ("inventario", "municipal")] == [33.12, 38.39]
    assert d["grade"]["testadas"] == 63 and d["deslocada_100m"]["testadas"] == 48
    areas = d["grade"]["positivas"]
    assert [t["id"] for t in areas if t["alem_500"]] == ["A", "B"]
    assert [t["id"] for t in areas if t["ate_500"]] == ["C", "D", "E"]
    assert [t["fora_ha"] for t in areas] == [3.91, 3.08, 0, 0, 0]
    assert all(t["scl"] == {"4": 100} for t in areas)
    assert sum(bool(t["alem_500"]) for t in d["deslocada_100m"]["positivas"]) == 1
    with pymupdf.open(PASTA/"ficha-noroeste.pdf") as doc:
        assert len(doc) == 2
        pagina = doc[1]
        campos = list(pagina.widgets())
        assert len(campos) == 9
        for campo in campos:
            assert not campo.field_value and campo.rect in pagina.rect
            campo.field_value = "Água e vegetação"
            campo.update()
        with pymupdf.open("pdf", doc.tobytes()) as teste:
            assert [w.field_value for w in teste[1].widgets()] == ["Água e vegetação"]*9
    originais = {p: p.read_bytes() for p in [PASTA/"passagens.json", PASTA/"desenhos-no.json"]}
    # Interceptar a saída para evitar sobrescrever o resultado auditado.
    from unittest.mock import patch
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as pasta, patch.object(pn, "DADOS", Path(pasta)):
        m.calcular(publicar_passagens=True)
        for p, dados in originais.items():
            assert json.loads((Path(pasta)/p.name).read_bytes()) == json.loads(dados)
    print("OK · recuos, janelas, recortes, nove campos, controles e reprodução dos desenhos")


if __name__ == "__main__":
    testar()
