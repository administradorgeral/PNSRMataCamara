"""Detalhe do poligono 11 e faces SE dentro dele; comparacao com corridor do Vinho."""
import json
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
cxc, cyc = sh.centroid(parque).x, sh.centroid(parque).y
janela = parque.buffer(1500, quad_segs=512)

gj = json.load(open(RAIZ / "publico/dados/vetores/zoneamento-vigente-lc40-2006.geojson", encoding="utf-8"))
polis = []
for i, f in enumerate(gj["features"]):
    p = f["properties"]
    if "Turistico" not in (p.get("zona") or ""):
        continue
    g = sh.transform(shape(f["geometry"]), proj.transform, interleaved=False)
    polis.append((i, g))
    print(f"poligono {i}: area={g.area/10000:.1f} ha tipo={g.geom_type} d_parque={parque.distance(g):.0f} m "
          f"bounds={[round(v,1) for v in g.bounds]}")

# faces do CNEFE na janela SE
se = []
with shapefile.Reader(str(BASE.with_suffix(".shp")), encoding="utf_8") as arq:
    for item in arq.iterShapeRecords(fields=["CD_SETOR", "NM_TIP_LOG", "NM_LOG"]):
        r = item.record
        g = sh.transform(shape(item.shape.__geo_interface__), proj.transform, interleaved=False)
        rec = g.intersection(janela)
        if rec.is_empty:
            continue
        pt = sh.line_interpolate_point(rec, 0.5, normalized=True)
        if pt.x > cxc and pt.y < cyc:
            se.append(((r.NM_TIP_LOG or "sem_tipo").strip(), (r.NM_LOG or "").strip(), rec))

print(f"\ntotal de trechos SE na janela: {len(se)}")

for idx in (11, 9, 10):
    g = dict(polis)[idx]
    cobertos = {}
    for t, n, rec in se:
        inter = rec.intersection(g.buffer(15))
        if not inter.is_empty and inter.length > 0:
            cobertos[(t, n)] = cobertos.get((t, n), 0) + inter.length
    print(f"\n== poligono {idx}: faces SE dentro/coladas (<=15 m) ==")
    if not cobertos:
        print("  (nenhuma)")
    for (t, n), comp in sorted(cobertos.items(), key=lambda kv: -kv[1])[:14]:
        print(f"  {t} {n}: {comp:.0f} m")
    # parcela do poligono na janela do parque
    print(f"  area do poligono dentro da janela 1500 m: {g.intersection(janela).area/10000:.1f} ha")

# o poligono 11 cobre o parque inteiro?
g11 = dict(polis)[11]
inter11 = g11.intersection(parque)
print(f"\npoligono 11 x parque: area intersecao={inter11.area/10000:.2f} ha "
      f"({100*inter11.area/parque.area:.1f}% da gleba); cobre={g11.covers(parque.buffer(5))}")
