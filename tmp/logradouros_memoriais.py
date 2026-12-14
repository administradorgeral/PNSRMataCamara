"""Bounds/distancia de logradouros-chave dos memoriais (Canguera, art. 89, AEIA 4)."""
import sys
from pathlib import Path

import shapefile
import shapely as sh
from shapely.geometry import shape
from pyproj import Transformer

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "ferramentas"))
from conferir_cnuc import carregar_parque  # noqa: E402

BASE = RAIZ / "fontes_externas/ibge-faces/3550605_faces_de_logradouros_2022"
proj = Transformer.from_crs(4674, 31983, always_xy=True)
parque = carregar_parque()

alvos = ["DARCY PENTEADO", "CAATINGA", "BENEDITO SILVINO", "BENEDITO DE MORAES",
         "PORFIRIO", "PONTE LAVRADA", "QUINTINO", "CARLOS GHIRARDELLO",
         "PINHEIRINHO", "DOS MENDES", "MARIO DE ANDRADE", "MAILASQUI"]
achados = {}
with shapefile.Reader(str(BASE.with_suffix(".shp")), encoding="utf_8") as arq:
    for item in arq.iterShapeRecords(fields=["CD_SETOR", "NM_TIP_LOG", "NM_LOG"]):
        r = item.record
        nome = (r.NM_LOG or "").upper()
        for a in alvos:
            if a in nome:
                g = sh.transform(shape(item.shape.__geo_interface__), proj.transform, interleaved=False)
                achados.setdefault(a, []).append(g)

print(f"{'logradouro':<28} {'trechos':>7} {'d_parque_m':>11}  bounds UTM 31983")
for a in alvos:
    gs = achados.get(a, [])
    if not gs:
        print(f"{a:<28} {'-':>7}")
        continue
    u = sh.union_all(gs)
    print(f"{a:<28} {len(gs):>7} {parque.distance(u):>11.0f}  {[round(v,1) for v in u.bounds]}")
