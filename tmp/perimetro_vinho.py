"""Cruzamento espacial: faces CNEFE (Vinho/Emiliano/SE) x parque x vetor ZUE-DT (Roteiro do Vinho).

Insumos (sem alteracao):
- fontes_externas/ibge-faces/3550605_faces_de_logradouros_2022.shp (EPSG 4674)
- publico/dados/vetores/zoneamento-vigente-lc40-2006.geojson (WGS84)
- ferramentas/conferir_cnuc.py::carregar_parque() (31983)

Saida: relatorio em stdout (sem escrever arquivos).
"""
import json
import sys
from pathlib import Path

import shapefile
import shapely as sh
from shapely.geometry import shape
from pyproj import CRS, Transformer

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "ferramentas"))
from conferir_cnuc import carregar_parque  # noqa: E402

BASE = RAIZ / "fontes_externas/ibge-faces/3550605_faces_de_logradouros_2022"
proj = Transformer.from_crs(4674, 31983, always_xy=True)
inv = Transformer.from_crs(31983, 4674, always_xy=True)

parque = carregar_parque()
print(f"parque: area={parque.area/10000:.2f} ha bounds={[round(v,1) for v in parque.bounds]}")
lonlat = inv.transform_bounds(*parque.bounds)
print(f"parque em WGS84: {[round(v,6) for v in lonlat]}")

# --- faces do CNEFE ---
faces = []
with shapefile.Reader(str(BASE.with_suffix(".shp")), encoding="utf_8") as arq:
    for item in arq.iterShapeRecords(fields=["CD_SETOR", "NM_TIP_LOG", "NM_LOG"]):
        r = item.record
        g = sh.transform(shape(item.shape.__geo_interface__), proj.transform, interleaved=False)
        faces.append(((r.NM_TIP_LOG or "").strip(), (r.NM_LOG or "").strip(), g))
print(f"faces lidas: {len(faces)}")

# --- Estrada do Vinho no CNEFE ---
vinho = [f for f in faces if "VINHO" in f[1].upper()]
if vinho:
    todos = sh.union_all([f[2] for f in vinho])
    print(f"\nfaces 'VINHO': {len(vinho)} trechos; bounds UTM={[round(v,1) for v in todos.bounds]}")
    print(f"  bounds WGS84={[round(v,6) for v in inv.transform_bounds(*todos.bounds)]}")
    print(f"  distancia do parque: {parque.distance(todos):.0f} m")
    nomes = {}
    for t, n, g in vinho:
        nomes[(t, n)] = nomes.get((t, n), 0) + 1
    for k, v in sorted(nomes.items()):
        print(f"    {k}: {v} trechos")
else:
    print("\nsem faces 'VINHO' no CNEFE")

# --- Emiliano di Cavalcanti ---
emi = [f for f in faces if "EMILIANO" in f[1].upper()]
if emi:
    todos = sh.union_all([f[2] for f in emi])
    print(f"\nfaces 'EMILIANO': {len(emi)} trechos; bounds={[round(v,1) for v in todos.bounds]}")
    print(f"  distancia do parque: {parque.distance(todos):.0f} m")
    for t, n, g in emi:
        print(f"    {t} {n}: bounds={[round(v,1) for v in g.bounds]}")
else:
    print("\nsem faces 'EMILIANO'")

# --- quadrante SE: faces a <=1500 m, deslocadas para SE do centro do parque ---
cxc, cyc = sh.centroid(parque).x, sh.centroid(parque).y
janela = parque.buffer(1500, quad_segs=512)
grupos_se = {}
for t, n, g in faces:
    rec = g.intersection(janela)
    if rec.is_empty:
        continue
    pt = sh.line_interpolate_point(rec, 0.5, normalized=True) if rec.geom_type in ("LineString", "MultiLineString") else sh.centroid(rec)
    dx, dy = pt.x - cxc, pt.y - cyc
    if dx > 0 and dy < 0:
        grupos_se[(t, n)] = grupos_se.get((t, n), 0) + rec.length
print(f"\n== grupos de faces no quadrante SE (janela 1500 m, por extensao dentro da janela) ==")
for (t, n), comp in sorted(grupos_se.items(), key=lambda kv: -kv[1])[:18]:
    print(f"  {t or 'sem_tipo'} {n}: {comp:.0f} m")

# --- vetor ZUE-DT (Roteiro do Vinho) ---
gj = json.load(open(RAIZ / "publico/dados/vetores/zoneamento-vigente-lc40-2006.geojson", encoding="utf-8"))
print("\n== ZUE-DT (Roteiro do Vinho) x parque e x faces SE ==")
for i, f in enumerate(gj["features"]):
    p = f["properties"]
    if "Turistico" not in (p.get("zona") or ""):
        continue
    g = sh.transform(shape(f["geometry"]), proj.transform, interleaved=False)
    d_pq = parque.distance(g)
    janela_txt = f"d_parque={d_pq:.0f} m"
    # faces SE dentro do poligono (a 10 m de tolerancia)
    dentro = [(t, n, c) for (t, n), c in grupos_se.items() if g.buffer(10).intersects(
        sh.union_all([rec for tt, nn, rec in [(x[0], x[1], x[2].intersection(janela)) for x in faces]
                      if (tt, nn) == (t, n)])) if rec is not None and not rec.is_empty]
    if d_pq < 3000:
        print(f"  poligono {i}: {janela_txt}; bounds UTM={[round(v,1) for v in g.bounds]}")
        for t, n, c in dentro:
            print(f"    face SE dentro/colada: {t} {n} ({c:.0f} m na janela)")
