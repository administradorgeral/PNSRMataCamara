# -*- coding: utf-8 -*-
"""Gerencia as fontes externas (fontes_externas/): manifesto e conversão KMZ→GeoJSON.

Papéis:
  1. Manifesto (derivado): percorre fontes_externas/ e grava MANIFESTO.json
     (sha256, bytes; para PDF nº de páginas, para GeoJSON nº de feições).
     Regenerar sempre que a pasta mudar — igual a catalogo.json e indice.json.
  2. Conversão KMZ → GeoJSON: KML → lon/lat (WGS84/CRS84), cores KML (aabbggrr)
     → #rrggbb, propriedades ExtendedData/Data/SimpleData preservadas.
     Procedência direta do arquivo original — não depende de conversões de
     terceiros (hub pd2), que podem ser reprocessadas de versões antigas.
Uso: python 07_fontes_externas.py             (manifesto + conversões)
     python 07_fontes_externas.py --manifesto (só manifesto)
     --versionados restringe o manifesto às fontes já no índice do Git.
"""
import hashlib
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "fontes_externas"
MANIFESTO = FONTE / "MANIFESTO.json"

NS = {"k": "http://www.opengis.net/kml/2.2"}

ORIGINAIS = {
    "inventario-sp/inventario-florestal-2020-entorno.geojson": ("Instituto Florestal de São Paulo, Inventário Florestal 2020, DataGEO. Resposta WFS em EPSG:4326. Recorte por janela, sem editar as feições.", "https://datageo.ambiente.sp.gov.br/geoserver/datageo/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=datageo:InventarioFlorestal2020&outputFormat=application/json&srsName=EPSG:4326&bbox=-47.18,-23.59,-47.04,-23.44,EPSG:4326"),
    "cnuc/shp_cnuc_2025_08.zip": ("MMA, Cadastro Nacional de Unidades de Conservação, agosto de 2025 (polígonos e pontos)", "https://dados.mma.gov.br/dataset/unidadesdeconservacao/resource/6ba9a557-87e8-4882-acb7-b3e0f0ea192d"),
    "cnuc/cnuc_2026_07.csv": ("MMA, Cadastro Nacional de Unidades de Conservação, julho de 2026 (tabela)", "https://dados.mma.gov.br/dataset/unidadesdeconservacao/resource/72dd3d2d-3cca-4b97-b382-a1c90531e379"),
    "fehidro/ri-246-2025-resposta-semil-contrato-166-2019.pdf": ("Assembleia Legislativa do Estado de São Paulo / SEMIL — resposta oficial ao RI 246/2025, Processo SEI 001.00006578/2025-16", "https://sempapel.al.sp.gov.br/Arquivo/Documents/RI/RI2462025/624781-202506181503511222476YVKYD.pdf?identificador=3200300038003900390037003A00540052004100"),
    "referenciais/ganem-2015-zonas-de-amortecimento.pdf": ("Consultoria Legislativa da Câmara dos Deputados, Roseli Senna Ganem", "https://bd.camara.leg.br/bd/items/58f69aa4-4fd6-447b-a3eb-11b9cd2c94c7"),
    "legislacao/in-icmbio-07-2017-planos-de-manejo.pdf": ("ICMBio", "https://www.gov.br/icmbio/pt-br/acesso-a-informacao/institucional/legislacao/instrucoes-normativas/arquivos/intrucao_normativa_07_2017.pdf"),
    "legislacao/resolucao-conama-428-redacao-508-2025.pdf": ("CONAMA, texto com alterações até a Resolução 508/2025", "https://conama.mma.gov.br/?id=622&option=com_sisconama&task=arquivo.download"),
}

for ext in ("cpg", "prj", "shp", "shx", "dbf"):
    ORIGINAIS[f"ibge-faces/3550605_faces_de_logradouros_2022.{ext}"] = (
        "IBGE, Censo 2022, faces de logradouros, São Roque (3550605). Arquivo original da pasta SP do ZIP estadual.",
        "https://geoftp.ibge.gov.br/recortes_para_fins_estatisticos/malha_de_setores_censitarios/censo_2022/base_de_faces_de_logradouros_versao_2022_censo_demografico/shp/SP_faces_de_logradouros_2022_shp.zip",
    )

ORIGINAIS["patrimonio/iphan-t-2026-05.xlsx"] = (
    "IPHAN. Bens tombados e processos abertos, lista T de maio de 2026.",
    "https://www.gov.br/iphan/pt-br/patrimonio-cultural/patrimonio-material/bens-tombados/2026_05_iphan_t.xlsx/@@download/file",
)
ORIGINAIS["patrimonio/doe-sp-2018-12-20-p52.pdf"] = (
    "Diário Oficial do Estado de São Paulo, Executivo I, 20/12/2018, p. 52. CONDEPHAAT.",
    "https://diariooficial.imprensaoficial.com.br/doflash/prototipo/2018/Dezembro/20/exec1/pdf/pg_0052.pdf",
)
ORIGINAIS["patrimonio/doe-sp-2020-03-04-p32.pdf"] = (
    "Diário Oficial do Estado de São Paulo, Executivo I, 04/03/2020, p. 32. CONDEPHAAT.",
    "https://diariooficial.imprensaoficial.com.br/doflash/prototipo/2020/Mar%C3%A7o/04/exec1/pdf/pg_0032.pdf",
)
ORIGINAIS["patrimonio/doe-sp-2023-10-25-p37.pdf"] = (
    "Diário Oficial do Estado de São Paulo, Executivo I, 25/10/2023, p. 37. CONDEPHAAT.",
    "https://diariooficial.imprensaoficial.com.br/doflash/prototipo/2023/Outubro/25/exec1/pdf/pg_0037.pdf",
)
ORIGINAIS["patrimonio/carta-viii-2006-emenda-09.pdf"] = (
    "Prefeitura de São Roque. Carta VIII, datada de 2006. Mesmo original da referência 86 de fontes-za. Conferir edição promulgada.",
    "https://www.saoroque.sp.gov.br/arquivos/carta_viii_(p_aei)_emenda_09_21102031.pdf",
)

ORIGINAIS["referenciais/apta-sao-roque-vinhedos-2025.pdf"] = (
    "APTA Regional, SAA-SP. Orientações para implantação e manejo de vinhedos e produção de vinhos orgânicos, 2025. PDF p. 9, impressa 3.",
    "https://storage.googleapis.com/saa-repositorio/prd/saa-sites/apta-regional/documentos/2024-12-20-Boletim-VIDEIRA-ORGANICA.pdf",
)
ORIGINAIS["legislacao/stf-adpf-747-merito-2021.pdf"] = (
    "STF, ADPF 747/DF, Plenário, rel. Rosa Weber. Inteiro teor de mérito, sessão concluída em 13/12/2021. Cópia publicada pela CNI.",
    "https://static.portaldaindustria.com.br/media/filer_public/27/0f/270f703a-1454-40bb-9d8f-71575fe47f9f/adpf_747_-_decisao_de_julgamento.pdf",
)
ORIGINAIS["legislacao/stf-adpf-749-merito-2021.pdf"] = (
    "STF, ADPF 749/DF, Plenário, rel. Rosa Weber. Inteiro teor de mérito, sessão concluída em 13/12/2021. Cópia publicada pela CNI.",
    "https://static.portaldaindustria.com.br/media/filer_public/c4/89/c489ab86-eab6-417f-b503-38f593d74607/adpf_749_-_decisao_de_julgamento.pdf",
)

PROVENIENCIA = {
    "pda-2019": "Plano Diretor Ambiental de São Roque, acervo municipal de 2019 (cópia conferida em lakehouse/bronze/temas_ambientais_pda2019)",
    "legislacao": "Câmara Municipal / Prefeitura de São Roque (acervo pd2)",
    "estudos-pdm-2026": "Consulta pública do PDM 2026 — Prefeitura de São Roque (acervo pd2)",
    "geodados/kmz": "Originais oficiais (KMZ) — hub sao-roque-gis-hub / pd2",
    "geodados/geojson": "Hub sao-roque-gis-hub / pd2 (integração ou reconstrução documentada nas propriedades)",
}


def sha256_de(arquivo: Path) -> str:
    h = hashlib.sha256()
    with arquivo.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def info_pdf(arquivo: Path) -> dict:
    try:
        import pymupdf

        with pymupdf.open(arquivo) as doc:
            primeira = " ".join(doc[0].get_text().split())[:200]
            return {"paginas": doc.page_count, "abertura": primeira}
    except Exception as e:  # PDF inválido ou pymupdf indisponível: manifesto segue
        return {"erro_leitura": str(e)[:120]}


def info_geojson(arquivo: Path) -> dict:
    try:
        d = json.loads(arquivo.read_text(encoding="utf-8"))
        feats = d.get("features", [])
        crs = (d.get("crs") or {}).get("properties", {}).get("name", "CRS84 (lon/lat)")
        return {"feicoes": len(feats), "crs": crs}
    except Exception as e:
        return {"erro_leitura": str(e)[:120]}


# ---------- conversão KMZ → GeoJSON ----------

def cor_kml_para_hex(cor: str) -> str | None:
    """KML usa aabbggrr (alpha, azul, verde, vermelho)."""
    m = re.fullmatch(r"([0-9a-fA-F]{8})", cor or "")
    if not m:
        return None
    aa, bb, gg, rr = m.group(1)[0:2], m.group(1)[2:4], m.group(1)[4:6], m.group(1)[6:8]
    return f"#{rr}{gg}{bb}".lower()


def resolver_estilos(raiz) -> dict:
    estilos = {}
    for sm in raiz.findall(".//k:StyleMap", NS):
        normal = sm.find("k:Pair[@key='normal']/k:styleUrl", NS)
        if normal is not None:
            estilos[f"#{sm.get('id')}"] = normal.text
    cores = {}
    for st in raiz.findall(".//k:Style", NS):
        cor = None
        pol = st.find("k:PolyStyle/k:color", NS)
        lin = st.find("k:LineStyle/k:color", NS)
        if pol is not None and cor_kml_para_hex(pol.text or ""):
            cor = cor_kml_para_hex(pol.text)
        elif lin is not None:
            cor = cor_kml_para_hex(lin.text or "")
        if cor:
            cores[f"#{st.get('id')}"] = cor
    def final(url: str | None) -> str | None:
        visto = set()
        while url and url in estilos and url not in visto:
            visto.add(url)
            url = estilos[url]
        return cores.get(url) if url else None
    return final


def anel_para_geojson(coordenadas) -> list:
    pts = []
    for trio in (coordenadas.text or "").split():
        partes = trio.split(",")
        if len(partes) >= 2:
            pts.append([float(partes[0]), float(partes[1])])
    return pts


def geometria_de(placemark) -> dict | None:
    aneis_ext = [anel_para_geojson(c) for c in placemark.findall(".//k:outerBoundaryIs/k:LinearRing/k:coordinates", NS)]
    aneis_int = [anel_para_geojson(c) for c in placemark.findall(".//k:innerBoundaryIs/k:LinearRing/k:coordinates", NS)]
    if aneis_ext:
        return {"type": "Polygon", "coordinates": [r + ([] if i >= len(aneis_int) else [aneis_int[i]]) for i, r in enumerate(aneis_ext)]}
    linhas = [anel_para_geojson(c) for c in placemark.findall(".//k:LineString/k:coordinates", NS)]
    if linhas:
        return {"type": "MultiLineString", "coordinates": linhas} if len(linhas) > 1 else {"type": "LineString", "coordinates": linhas[0]}
    pontos = [[float(p.text.split(",")[0]), float(p.text.split(",")[1])]
              for p in placemark.findall(".//k:Point/k:coordinates", NS) if p.text]
    if pontos:
        return {"type": "MultiPoint", "coordinates": pontos} if len(pontos) > 1 else {"type": "Point", "coordinates": pontos[0]}
    return None


def propriedades_de(placemark, cor_final) -> dict:
    props = {}
    nome = placemark.find("k:name", NS)
    if nome is not None and nome.text:
        props["name"] = nome.text.strip()
    for d in placemark.findall("k:ExtendedData/k:Data", NS):
        v = d.find("k:value", NS)
        if d.get("name") and v is not None and v.text:
            props[d.get("name")] = v.text.strip()
    for sd in placemark.findall("k:ExtendedData/k:SchemaData/k:SimpleData", NS):
        if sd.get("name") and sd.text:
            props[sd.get("name")] = sd.text.strip()
    desc = placemark.find("k:description", NS)
    if desc is not None and desc.text:
        props["description"] = re.sub(r"<[^>]+>", " ", desc.text).strip()[:300]
    if cor_final:
        props["cor_hex"] = cor_final
    return props


def converter_kmz(kmz: Path, destino: Path) -> dict:
    with zipfile.ZipFile(kmz) as z:
        kml_name = next(n for n in z.namelist() if n.lower().endswith(".kml"))
        raiz = ET.fromstring(z.read(kml_name))
    cor_final = resolver_estilos(raiz)
    feats = []
    for pm in raiz.findall(".//k:Placemark", NS):
        geom = geometria_de(pm)
        if geom is None:
            continue
        url = pm.find("k:styleUrl", NS)
        props = propriedades_de(pm, cor_final(url.text if url is not None else None))
        feats.append({"type": "Feature", "properties": props, "geometry": geom})
    saida = {"type": "FeatureCollection", "crs": {"type": "name", "properties": {"name": "CRS84 (lon/lat WGS84)"}}, "features": feats}
    destino.write_text(json.dumps(saida, ensure_ascii=False), encoding="utf-8")
    return {"feicoes": len(feats), "saida": str(destino.relative_to(RAIZ))}


CONVERSOES_KMZ = [
    ("geodados/kmz/zoneamentos-pl-2026-rejeitado.kmz", "geodados/geojson/zoneamentos-pl-2026-rejeitado.geojson"),
    ("geodados/kmz/zoneamento-pmd2006-vigente.kmz", "geodados/geojson/zoneamento-pmd2006-do-kmz.geojson"),
]


def main():
    if not FONTE.exists():
        print("fontes_externas/ não existe")
        sys.exit(1)

    conversoes = {}
    if "--manifesto" in sys.argv and MANIFESTO.exists():
        conversoes = json.loads(MANIFESTO.read_text(encoding="utf-8"))["conversoes_kmz"]
    if "--manifesto" not in sys.argv:
        for origem, destino in CONVERSOES_KMZ:
            k = FONTE / origem
            g = FONTE / destino
            if k.exists():
                try:
                    conversoes[origem] = converter_kmz(k, g)
                    print(f"KMZ→GeoJSON: {origem} → {conversoes[origem]['feicoes']} feições")
                except Exception as e:
                    conversoes[origem] = {"erro": str(e)[:200]}
                    print(f"ERRO convertendo {origem}: {e}")

    entradas = []
    indice = RAIZ / "territorio/fontes-za.json"
    catalogo = json.loads(indice.read_text("utf8"))
    apoio = {a["arquivo"]: a for a in catalogo["arquivos"] if a["arquivo"].startswith("apoio-za/")}
    anteriores = len(apoio)
    segundo = RAIZ / "territorio/fontes-lacunas.json"
    lacunas = json.loads(segundo.read_text("utf8"))
    for item in lacunas["arquivos"]:
        if item["arquivo"].startswith("apoio-za/"):
            if apoio.setdefault(item["arquivo"], item)["sha256"] != item["sha256"]:
                raise ValueError(f"Assinaturas incompatíveis para {item['arquivo']}")
    anteriores_lacunas = len(apoio)
    terceiro = RAIZ / "territorio/fontes-camara.json"
    camara = json.loads(terceiro.read_text("utf8"))
    legislativo = {}
    for item in camara["arquivos"]:
        rel = item["arquivo"]
        if rel.startswith("apoio-za/"):
            if apoio.setdefault(rel, item)["sha256"] != item["sha256"]:
                raise ValueError(f"Conflito de edição em {rel}")
        else:
            if sha256_de(FONTE / rel) != item["sha256"]:
                raise ValueError(f"Rever cópia legislativa de {rel}")
            legislativo[rel] = item
    anteriores_camara = len(apoio)
    quarto = RAIZ / "territorio/fontes-aguas.json"
    aguas = json.loads(quarto.read_text("utf8"))
    novas = {}
    for item in aguas["arquivos"]:
        rel = item["arquivo"]
        if rel.startswith("apoio-za/"):
            if apoio.setdefault(rel, item)["sha256"] != item["sha256"]:
                raise ValueError(f"Conflito de edição em {rel}")
        elif rel.startswith("aguas/"):
            if sha256_de(FONTE / rel) != item["sha256"]:
                raise ValueError(f"Rever original em {rel}")
            novas[rel] = item
    cenas = json.loads((RAIZ / "territorio/cenas-noroeste.json").read_text("utf8"))
    recortes = {c["arquivo"]: c for c in cenas["camadas"].values()}
    versionados = None
    if "--versionados" in sys.argv:
        versionados = set(subprocess.check_output(
            ["git", "ls-files", "-z", "--", "."], cwd=FONTE
        ).decode("utf-8").split("\0"))
    for arquivo in sorted(FONTE.rglob("*")):
        if not arquivo.is_file() or arquivo.name == MANIFESTO.name:
            continue  # o manifesto não se descreve (hash de si mesmo seria sempre defasado)
        rel = str(arquivo.relative_to(FONTE)).replace("\\", "/")
        if rel.startswith("apoio-za/"):
            # Evitar publicar aberturas com telefones e endereços pessoais.
            if rel not in apoio or sha256_de(arquivo) != apoio[rel]["sha256"]:
                raise ValueError(f"Rever catálogo bibliográfico: {rel}")
            continue
        if versionados is not None and rel not in versionados:
            continue
        assinatura = sha256_de(arquivo)
        item = {"arquivo": rel, "bytes": arquivo.stat().st_size, "sha256_12": assinatura[:12], "sha256": assinatura}
        sub = rel.split("/")[0] if "/" in rel else ""
        item["proveniencia"] = PROVENIENCIA.get("/".join(rel.split("/")[:2]) if rel.startswith("geodados") else sub, "pd2 (repositório de estudo do PDM/LUOS de São Roque)")
        if rel == "patrimonio/carta-viii-2006-lakehouse.pdf":
            item["proveniencia"] = ("Plano Diretor/lakehouse/bronze/cartas_vigente_2006/cartaVIII.pdf. "
                                     "Cópia de confronto, data impressa 2006, sem certificação da edição promulgada.")
        if rel in ORIGINAIS:
            item["proveniencia"], item["url"] = ORIGINAIS[rel]
        if rel.startswith("aguas/"):
            origem = novas[rel]
            item.update(proveniencia=origem.get("emissor", "CBH-AT, Relatório de Situação 2025, ano-base 2024"),
                        url=origem["origem"])
            if "post" in origem:
                item["post"] = origem["post"]
        if sub == "observacao-no":
            recorte = recortes[rel]
            if recorte["sha256"] != assinatura:
                raise ValueError(f"Rever cena {rel}")
            item.update(proveniencia=recorte["atribuicao"], url=recorte["url"],
                        stac=recorte["stac"], licenca=recorte["licenca"],
                        resolucao_m=recorte["resolucao_m"], epsg=32723, limites=cenas["limites"])
        if rel in legislativo:
            fonte = legislativo[rel]
            if fonte.get("incluir_manifesto"):
                item["proveniencia"] = "Câmara Municipal de São Roque. " + fonte["rotulo"]
                item["url"] = fonte["origem"]
            else:
                item["tambem_em"] = fonte["origem"]
        if rel == "legislacao/tccescanhoela.pdf":
            item["proveniencia"] = "IFSP São Roque, TCC de Cristiane Zamperin Escanhoela (2014), trabalho acadêmico sem natureza normativa"
        if arquivo.suffix.lower() == ".pdf":
            item.update(info_pdf(arquivo))
        elif arquivo.suffix.lower() == ".geojson":
            item.update(info_geojson(arquivo))
        elif arquivo.suffix.lower() == ".kmz":
            item["nota"] = "original oficial (KMZ); conversões regeneráveis por 07_fontes_externas.py"
        entradas.append(item)

    manifesto = {
        "gerado_em": date.today().isoformat(),
        "origem": "Acervo municipal de apoio e fontes complementares identificadas por arquivo. Os relatórios nominais da 42ª sessão da Câmara registram a rejeição dos PLCs 03 e 04 em 08/12/2026.",
        "regra": "fontes externas entram com procedência declarada; leis rejeitadas são registradas como PROPOSTA, nunca como norma vigente (ver eixos/normas.yaml)",
        "conversoes_kmz": conversoes,
        "bibliografia_za": {
            "catalogo": indice.relative_to(RAIZ).as_posix(),
            "sha256": sha256_de(indice),
            "referencias": len(catalogo["referencias"]),
            "copias_locais_catalogadas": anteriores,
            "nota": "Arquivos de apoio separados dos versionados. O catálogo informa URLs, edições, tamanho, páginas e SHA-256. Conferir disponibilidade com ferramentas/fontes_za.py."
        },
        "bibliografia_lacunas": {
            "catalogo": segundo.relative_to(RAIZ).as_posix(),
            "sha256": sha256_de(segundo),
            "referencias": len(lacunas["referencias"]),
            "novas_copias_locais": anteriores_lacunas - anteriores,
            "nota": "Inclui recortes do Painel Verde. Verificar com fontes_za.py --catalogo lacunas. As respostas de serviços dinâmicos podem mudar."
        },
        "bibliografia_camara": {
            "catalogo": terceiro.relative_to(RAIZ).as_posix(),
            "sha256": sha256_de(terceiro),
            "arquivos": len(camara["arquivos"]),
            "novas_copias_locais": anteriores_camara - anteriores_lacunas,
            "nota": "Conferir com fontes_za.py --catalogo camara. As peças do processo de 2019 são distintas da lei publicada."
        },
        "bibliografia_aguas": {
            "catalogo": quarto.relative_to(RAIZ).as_posix(), "sha256": sha256_de(quarto),
            "entradas": sum(a["entradas"] for a in aguas["indices"]),
            "arquivos_catalogados": len(aguas["arquivos"]),
            "novas_copias_locais": len(apoio) - anteriores_camara,
            "nota": "Três índices de pesquisa. Inclui referências repetidas, não coletadas e uma sem endereço. Ver ferramentas/fontes_za.py --catalogo aguas."
        },
        "arquivos": entradas,
    }
    MANIFESTO.write_text(json.dumps(manifesto, ensure_ascii=False, indent=1), encoding="utf-8")
    n_pdf = sum(1 for e in entradas if e["arquivo"].endswith(".pdf"))
    n_geo = sum(1 for e in entradas if e["arquivo"].endswith(".geojson"))
    n_kmz = sum(1 for e in entradas if e["arquivo"].endswith(".kmz"))
    total_mb = sum(e["bytes"] for e in entradas) / 1e6
    print(f"manifesto: {len(entradas)} arquivos ({n_pdf} PDF, {n_geo} geojson, {n_kmz} KMZ) = {total_mb:.1f} MB → {MANIFESTO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
