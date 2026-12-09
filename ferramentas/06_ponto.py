# -*- coding: utf-8 -*-
"""Dossiê do ponto: o contexto multidimensional de um ponto do parque.

Uso: 06_ponto.py LAT LON [--janela metros] [--rotulo texto]
     06_ponto.py --utm E N [--janela metros]

Para cada camada georreferenciada (método grade-utm-impressa, ver 05_gis.py):
recorte centrado no ponto, cor amostrada no centro e posição relativa ao
quadro. Junta o contexto documental (eixos, tabelas, markdown). Saída em
territorio/pontos/<rotulo-ou-coordenada>/: dossie.md + dossie.json + recortes/.

A ferramenta produz EVIDÊNCIA (fatos com coordenada e recorte); o julgamento
é da IA, escrito segundo eixos/analises/_MODELO.md — a máquina não julga.
"""
import argparse
import json
import re
from datetime import date
from pathlib import Path

from PIL import Image
from pyproj import Transformer

RAIZ = Path(__file__).resolve().parent.parent
CAMADAS = RAIZ / "publico/dados/camadas.json"
INDICE_EIXOS = RAIZ / "eixos/indice.json"
PONTOS = RAIZ / "territorio/pontos"
PROC = RAIZ / "documentos_processados"
T_GEO_UTM = Transformer.from_crs("EPSG:4326", "EPSG:31983", always_xy=True)
T_UTM_GEO = Transformer.from_crs("EPSG:31983", "EPSG:4326", always_xy=True)


def esc(s):
    return s.replace("|", "\\|")


def cor_centro(im, x, y, lados=2):
    px = im.convert("RGB").load()
    amostras = [px[xx, yy] for xx in range(x - lados, x + lados + 1)
                for yy in range(y - lados, y + lados + 1)
                if 0 <= xx < im.width and 0 <= yy < im.height]
    n = len(amostras)
    return tuple(round(sum(c[i] for c in amostras) / n) for i in range(3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lat", nargs="?", type=float)
    ap.add_argument("lon", nargs="?", type=float)
    ap.add_argument("--utm", nargs=2, type=float, metavar=("E", "N"))
    ap.add_argument("--janela", type=float, default=500, help="lado do recorte em metros")
    ap.add_argument("--rotulo", default=None, help="nome curto do ponto (ex.: sede, portaria-norte)")
    args = ap.parse_args()

    if args.utm:
        e, n = args.utm
        lon, lat = T_UTM_GEO.transform(e, n)
    elif args.lat is not None and args.lon is not None:
        lat, lon = args.lat, args.lon
        e, n = T_GEO_UTM.transform(lon, lat)
    else:
        ap.error("informe LAT LON ou --utm E N")

    dados = json.loads(CAMADAS.read_text(encoding="utf-8"))
    indice = json.loads(INDICE_EIXOS.read_text(encoding="utf-8")) if INDICE_EIXOS.exists() else {"eixos": {}}

    stamp = args.rotulo or f"{lat:.5f}-{lon:.5f}"
    stamp = re.sub(r"[^a-z0-9A-Z.\-]+", "-", stamp).strip("-")
    pasta = PONTOS / stamp
    (pasta / "recortes").mkdir(parents=True, exist_ok=True)

    camadas_no_ponto, recortes = [], []
    for c in dados["camadas"]:
        g = c["georef"]
        ll = g["latlon"]
        dentro = ll["sul"] <= lat <= ll["norte"] and ll["oeste"] <= lon <= ll["leste"]
        entrada = {"nome": c["nome"], "id": c["id"], "dentro_do_quadro": dentro,
                   "metodo": g["metodo"], "confianca": g.get("confianca")}
        p = g.get("px_para_utm")
        if p and dentro:
            x = (e - p["bE"]) / p["aE"]
            y = (n - p["bN"]) / p["aN"]
            png = PROC / "mapas" / f"{c['id']}__p1.png"
            if png.exists():
                im = Image.open(png)
                if 0 <= x < im.width and 0 <= y < im.height:
                    dx, dy = (args.janela / 2) / abs(p["aE"]), (args.janela / 2) / abs(p["aN"])
                    caixa = (max(0, int(x - dx)), max(0, int(y - dy)),
                             min(im.width, int(x + dx)), min(im.height, int(y + dy)))
                    rec = im.crop(caixa)
                    if max(rec.size) > 600:
                        f = 600 / max(rec.size)
                        rec = rec.resize((round(rec.width * f), round(rec.height * f)))
                    rel = f"recortes/{c['nome'].replace('·', '').strip()[:28]}.png".replace(" ", "_")
                    rec.save(pasta / rel)
                    recortes.append(rel)
                    entrada["pixel"] = [round(x), round(y)]
                    entrada["cor_centro_rgb"] = cor_centro(im, int(x), int(y))
                    entrada["escala_m_px"] = round(abs(p["aE"]), 2)
        entrada["csv"] = c.get("csv", [])
        entrada["origem_md"] = c.get("origem_md", "")
        camadas_no_ponto.append(entrada)

    dossie_json = {
        "ponto": {"lat": round(lat, 6), "lon": round(lon, 6),
                  "utm_23s": {"E": round(e), "N": round(n)},
                  "datum": "SIRGAS2000 (aprox. WGS84 p/ leitura em campo)", "rotulo": args.rotulo},
        "gerado_em": date.today().isoformat(),
        "janela_m": args.janela,
        "camadas": camadas_no_ponto,
        "sem_georef": [{"titulo": s["titulo"], "motivo": s["motivo"]} for s in dados["sem_georef"]],
        "eixos": {k: v.get("documentos", []) for k, v in indice.get("eixos", {}).items()},
    }
    (pasta / "dossie.json").write_text(json.dumps(dossie_json, ensure_ascii=False, indent=1), encoding="utf-8")

    linhas = [
        f"# Dossiê do ponto {args.rotulo or ''} ({lat:.5f}, {lon:.5f})".strip() + "\n",
        f"- UTM 23S SIRGAS2000: E {round(e)} · N {round(n)} — gerado em {date.today().isoformat()} por `06_ponto.py`",
        f"- Janela dos recortes: {args.janela:.0f} m. Recorte mostra {args.janela:.0f} m de lado, centrado no ponto.",
        "", "## Camadas georreferenciadas no ponto", "",
        "| Camada | No quadro | Cor no centro (RGB) | Confiança |",
        "|---|---|---|---|",
    ]
    for c in camadas_no_ponto:
        cor = f"`{c['cor_centro_rgb'][0]},{c['cor_centro_rgb'][1]},{c['cor_centro_rgb'][2]}`" if "cor_centro_rgb" in c else "—"
        linhas.append(f"| {esc(c['nome'])} | {'sim' if c['dentro_do_quadro'] else 'não'} | {cor} | {c['confianca']} |")
    linhas += ["", "## Recortes (evidência visual para leitura da IA)", ""]
    linhas += [f"- `territorio/pontos/{stamp}/{r}`" for r in recortes] or ["- (nenhum recorte — ponto fora dos quadros)"]
    linhas += ["", "## Contexto documental", ""]
    for k, v in dossie_json["eixos"].items():
        linhas.append(f"- **{k}**: {len(v)} documento(s) — ver `eixos/indice.json`")
    linhas += [
        "", "## Lacunas conhecidas para este ponto", "",
        "- Zoneamento do parque: carta sem georreferência confiável — o que se aplica"
        " em regime de manejo neste ponto exige leitura da carta (ver sem_georef) ou"
        " reexportação do SIG na origem.",
        "- Classes temáticas por cor (uso do solo, pedologia, declividade) exigem"
        " paleta curada (`territorio/paletas.yaml`) para nomeação automática;"
        " sem ela, a IA lê o recorte visualmente contra a legenda da camada.",
        "", "## Como julgar", "",
        "Ler os recortes contra as legendas (`publico/dados/camadas.json` → `legenda`),",
        "cruzar com os documentos dos eixos pertinentes e escrever o julgamento em",
        f"`territorio/pontos/{stamp}/julgamento.md` segundo `eixos/analises/_MODELO.md`",
        "(achados com evidência, conflitos entre eixos, lacunas, qualidade, conclusão).",
    ]
    (pasta / "dossie.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"dossiê: territorio/pontos/{stamp}/ ({len(recortes)} recortes, {len(camadas_no_ponto)} camadas)")


if __name__ == "__main__":
    main()
