"""Revisão documental. Separar proteção de mananciais, bacias, APA e clima."""
import calendar
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
import json
import re
import sys

from PIL import Image
import shapely as sh
from shapely.geometry import box, shape
from shapely.ops import nearest_points

import comparar_matas as m
from faces_entorno import ler_faces

CAT = json.loads((m.RAIZ / "territorio/fontes-aguas.json").read_text("utf8"))
ARQ = {a["id"]:a for a in CAT["arquivos"]}


def abrir(id_):
    a = ARQ[id_]
    p = m.FONTES/a["arquivo"]
    m.verificar(p, a["sha256"])
    return p


def linhas(id_):
    texto = abrir(id_).read_text("utf8")
    if "A pesquisa não retornou nenhum valor" in texto:
        return []
    tabela = texto[texto.rindex("<table"):]
    if "São Roque" not in tabela or "Precipitação" not in tabela:
        raise ValueError(f"Verificar estação e variável em {id_}")
    registros = [re.findall(r"<td[^>]*>([^<]*)</td>", r)
                 for r in re.findall("<tr>(.*?)</tr>", tabela.split("<tbody>")[1], re.S)]
    if not registros:
        raise ValueError(id_)
    return registros


def clima():
    diario, mensal, fora = {}, {}, []
    for ano in range(2004, 2027):
        for row in linhas(f"diario-{ano}"):
            dia = datetime.strptime(row[1], "%d-%m-%Y").date()
            if (len(row) != 9 or row[0] != "São Roque" or dia in diario or
                    dia.year != ano or dia > date(2026,11,30) or not row[-1]):
                raise ValueError(row)
            chuva = Decimal(row[-1])
            if not chuva.is_finite() or chuva < 0:
                raise ValueError(row)
            diario[dia] = chuva
    for ano in (2000,2009,2014,2018,2026):
        for row in linhas(f"chuva-{ano}"):
            chave = datetime.strptime(row[0], "%m/%Y").strftime("%Y-%m")
            if not "2000-01" <= chave <= "2026-11":
                fora.append(chave)
                continue
            if len(row)!=6 or chave in mensal:
                raise ValueError(row)
            # Zero isolado de chuva é possível. Todos os cinco campos zerados
            # sem um único dia subjacente não demonstram ausência de chuva.
            mensal[chave] = None if all(Decimal(t)==0 for t in row[1:]) else Decimal(row[-1])
    grupos = defaultdict(dict)
    for dia,v in sorted(diario.items()):
        grupos[dia.strftime("%Y-%m")][dia] = v
    meses, anos = {}, {}
    for y in range(2000, 2027):
        for mes in range(1,12 if y==2026 else 13):
            k = f"{y}-{mes:02}"
            dias = grupos[k]
            esperado = calendar.monthrange(y,mes)[1]
            if k in mensal and mensal[k] is None and dias:
                raise ValueError("Rever mês com zeros e observações diárias")
            total = sum(dias.values())
            delta = total - mensal[k] if dias and mensal.get(k) is not None else None
            meses[k] = dict(dias=len(dias), esperados=esperado,
                            mensal_mm=float(mensal[k]) if mensal.get(k) is not None else None,
                            zeros_sem_dias=k in mensal and mensal[k] is None,
                            soma_dias_mm=float(total) if dias else None,
                            diferenca_mm=float(delta) if delta is not None else None)
        serie = {d:v for d,v in diario.items() if d.year==y}
        if not serie:
            continue
        maior = max(serie.values())
        anos[str(y)] = dict(dias=len(serie), faltam=sum(v["esperados"] for k,v in meses.items() if k.startswith(str(y)))-len(serie),
                            soma_observada_mm=float(sum(serie.values())), maxima_observada_mm=float(maior),
                            datas_maxima=[d.isoformat() for d,v in serie.items() if v==maior])
    return dict(estacao=112, local="São Roque", inicio="2000-01", fim="2026-11",
                dias=len(diario), meses=meses, anos=anos, meses_fora_do_corte=fora,
                meses_sem_linha=len(meses)-len(mensal), meses_zerados_sem_dias=sum(x["zeros_sem_dias"] for x in meses.values()),
                meses_com_valor=sum(x["mensal_mm"] is not None for x in meses.values()),
                meses_dias_completos=sum(x["dias"]==x["esperados"] for x in meses.values()))


def feicoes(chave):
    obj = json.loads(abrir(chave).read_text("utf8"))
    if chave != "siap2" and not obj["crs"]["properties"]["name"].endswith("::4326"):
        raise ValueError("Rever CRS")
    if chave in ("ug","sb") and obj["totalFeatures"]!=len(obj["features"]):
        raise ValueError("Resposta incompleta")
    saida = []
    for f in obj["features"]:
        g = m.projetar(shape(f["geometry"]))
        if g.is_empty or not g.is_valid:
            raise ValueError(chave)
        saida.append((f["properties"],g))
    return saida


def medir():
    cidade = m.projetar(shape(m.carregar(list(m.ARQUIVOS)[-1])["features"][0]["geometry"]))
    parque = m.carregar_parque()
    (at,apa), = feicoes("siap2")
    (wt,wfs), = feicoes("siap")
    if (at["OBJECTID"]!=wt["OBJECTID"] or at["OBJECTID"]!=1910132
            or "Itupararanga" not in at["nomUnidade"] or (apa ^ wfs).area>50):
        raise ValueError("Conferir o objeto da SEMIL nas duas interfaces")
    # No WFS a contagem anunciada é zero embora a feição conste da resposta.
    # Usar o registro consultado pelo identificador no serviço de origem.
    antigo = json.loads((m.FONTES/"geodados/geojson/apa-itupararanga-sao-roque.geojson").read_text("utf8"))
    anterior, = [m.projetar(shape(f["geometry"])) for f in antigo["features"]
                 if f["properties"]["codigo"]=="POLIGONO_APA"]
    dados = dict(epsg=31983, municipio_ha=m.area(cidade), parque_ha=m.area(parque),
                 apa=dict(id=at["OBJECTID"], distancia_m=round(parque.distance(apa),2),
                          controle_anterior_m=round(parque.distance(anterior),2),
                          controle_wfs_m=round(parque.distance(wfs),2), diferenca_wfs_m2=round((apa^wfs).area,2),
                          no_municipio_ha=m.area(cidade & apa), no_parque_ha=m.area(parque & apa),
                          no_recorte_3km_ha=m.area(parque.buffer(3000,quad_segs=512)&apa)))
    recortes = {}
    for chave,campo in [("ug","Codigo"),("sb","NUGRHI")]:
        registros = feicoes(chave)
        if {p[campo] for p,_ in registros}!={6,10}:
            raise ValueError("Conferir bacias")
        alto,medio = [sh.union_all([g for p,g in registros if p[campo]==i]) for i in [6,10]]
        if (cidade - (alto|medio)).area > 1 or (cidade & alto & medio).area > 1:
            raise ValueError("Conferir sobreposição e vazios")
        recortes[chave]=alto & cidade
        dados[chave] = dict(na_06_ha=m.area(cidade & alto), na_10_ha=m.area(cidade & medio),
                             parque_na_06_ha=m.area(parque & alto), parque_na_10_ha=m.area(parque & medio))
    dados["discordancia_06_ha"]=m.area(recortes["ug"] ^ recortes["sb"])
    # Extensão dos pixels exibidos, nunca polígono jurídico de mananciais.
    for nome in ("apmA","apmB"):
        with Image.open(abrir(nome)) as im:
            if im.size!=(1600,1900):
                raise ValueError("Rever dimensões do WMS")
            b=im.convert("RGBA").getbbox()
        dados[nome]=dict(pixels_extensao=b)
        if b:
            x,y,u,v=b
            envelope=box(-47.30+x/5000,-23.34-v/5000,-47.30+u/5000,-23.34-y/5000)
            dados[nome]["envelope_intersecta_municipio"]=envelope.intersects(m.projetar(cidade,m.LL))
    via = ler_faces(cidade)[1]["ESTRADA","DO CARMO"]
    rios = m.recortar(m.carregar(list(m.ARQUIVOS)[2]),cidade,"LineString")
    cruzamentos=sh.get_parts(via & rios)
    if not all(p.geom_type=="Point" for p in cruzamentos):
        raise ValueError("Conferir coincidência entre linhas")
    dados["carmo"] = dict(distancia_min_via_m=round(parque.distance(via)),
                          cruzamentos_m=sorted(round(parque.distance(p)) for p in cruzamentos),
                          na_apa=sum(apa.covers(p) for p in cruzamentos))
    return dados,(cidade,parque,apa,recortes,via)


def mapa(cidade,parque,apa,recortes,via):
    xmin,ymin,xmax,ymax=cidade.bounds
    escala=556/(ymax-ymin)
    def xy(x,y):
        return (round(300+(x-(xmin+xmax)/2)*escala,1),round(60+(ymax-y)*escala,1))
    def linha(g):
        return "M"+" ".join(f"{x},{y}" for x,y in (xy(*v) for v in g.coords))
    def d(g):
        if g.is_empty:return ""
        if g.geom_type=="Polygon":return d(g.exterior)+"Z"+"".join(d(r)+"Z" for r in g.interiors)
        if hasattr(g,"geoms"):return "".join(d(p) for p in g.geoms)
        return linha(g)
    def forma(g,cor,borda="none",esp=1):
        return f'<path fill-rule="evenodd" d="{d(g.simplify(12))}" fill="{cor}" stroke="{borda}" stroke-width="{esp}"/>'
    a,b=nearest_points(parque,apa)
    x1,y1=xy(a.x,a.y)
    x2,y2=xy(b.x,b.y)
    distancia = f"{parque.distance(apa)/1000:.2f}".replace(".",",")
    x,y=xy(parque.centroid.x,parque.centroid.y)
    barra=round(5000*escala,1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 818" font-family="system-ui, -apple-system, 'Segoe UI', Arial, sans-serif" fill="#103c33">
<title>São Roque, a Mata da Câmara e a APA Itupararanga</title>
<rect width="600" height="818" fill="#faf9f3"/>
<text x="20" y="32" font-family="Georgia, 'Times New Roman', serif" font-size="22" font-weight="bold" fill="#193a2d">São Roque · parque, bacias e APA Itupararanga</text>
<text x="20" y="51" font-size="12" fill="#4d6053">Distância à APA (4,78 km), divisões hidrográficas (UGRHI 06/10) e Estrada do Carmo</text>
<line x1="20" y1="60" x2="580" y2="60" stroke="#c7d0bd" stroke-width="1"/>
<g transform="translate(0, 14)">
{forma(cidade,"#e1eadf","#446357",2)}
{forma(cidade & apa,"#8bc7cc","#296a71",1.6)}
{forma(recortes["sb"],"#efcc92")}
{forma(recortes["ug"],"#913d67")}
{forma(parque,"#00513a","#003929",2)}
{forma(via,"none","#382552",4)}
<path d="M{x1},{y1} L{x2},{y2}" stroke="#9b3720" stroke-width="3.5" stroke-dasharray="6 3"/>
<g font-size="16" font-weight="bold" fill="#103c33" paint-order="stroke" stroke="#faf9f3" stroke-width="4" stroke-linejoin="round">
<text x="{x+18}" y="{y-8}">Mata da Câmara</text>
<text x="{x1+14}" y="{(y1+y2)/2+6}" fill="#8b301f">{distancia} km</text>
<text x="132" y="492" fill="#184a50">APA Itupararanga</text>
<path d="M391,538L425,582H441" stroke="#382552" stroke-width="2" fill="none"/>
<text x="403" y="603" font-size="14.5" fill="#382552">Estrada do Carmo</text>
</g>
<path stroke="#163a32" stroke-width="2.6" fill="none" d="M24,588v8h{barra}v-8 M39 112v-36l-7 14m7-14l7 14"/>
<text x="33" y="68" font-size="14" font-weight="bold">N</text><text x="23" y="579" font-size="13.5" font-weight="bold">5 km</text>
</g>
<rect x="16" y="622" width="568" height="182" rx="6" fill="#fffefa" stroke="#c7d0bd" stroke-width="1"/>
<g font-size="13.2" fill="#283e33">
<rect x="28" y="636" width="14" height="14" rx="2" fill="#00513a"/><text x="49" y="648">PNMSR Mata da Câmara (120,05 ha · UGRHI 10)</text>
<rect x="334" y="636" width="14" height="14" rx="2" fill="#8bc7cc" stroke="#296a71"/><text x="355" y="648">APA Itupararanga (4,78 km ao sul)</text>
<line x1="28" y1="670" x2="42" y2="670" stroke="#382552" stroke-width="3.5"/><text x="49" y="674">Estrada do Carmo (5 cruzamentos na APA)</text>
<line x1="334" y1="670" x2="348" y2="670" stroke="#9b3720" stroke-width="2.8" stroke-dasharray="4 2"/><text x="355" y="674">Menor distância parque–APA</text>
<text x="28" y="704" font-weight="bold" fill="#193a2d">Trechos municipais atribuídos à UGRHI 06 (divergência entre bases):</text>
<rect x="28" y="714" width="14" height="14" rx="2" fill="#efcc92"/><text x="49" y="726">Sub-bacias 2013 (3.439,48 ha)</text>
<rect x="304" y="714" width="14" height="14" rx="2" fill="#913d67"/><text x="325" y="726">Limite UGRHI (195,65 ha)</text>
<line x1="28" y1="744" x2="572" y2="744" stroke="#e2e6da" stroke-width="1"/>
<text x="28" y="764" font-size="11.5" fill="#4d6053">Fontes: CNUC 5060.35.3845 · SEMIL/SIAP 1910132 · DataGEO · IBGE 2022 · base municipal (EPSG:31983)</text>
<text x="28" y="784" font-size="11.5" fill="#4d6053">Marco legal: Lei Est. 11.579/2003 (APA) · Lei Est. 9.866/1997 (APM) · Lei Est. 16.568/2017 (Alto Cotia)</text>
</g></svg>"""


def gerar():
    dados,geometrias=medir()
    dados["clima"]=clima()
    return {"aguas.json":json.dumps(dados,ensure_ascii=False,indent=2)+"\n",
            "aguas.svg":mapa(*geometrias)+"\n"}


if __name__=="__main__":
    for nome,conteudo in gerar().items():
        destino=m.DADOS/nome
        if "--testar" in sys.argv:
            if destino.read_text("utf8")!=conteudo:
                raise ValueError("Rever "+nome)
        else:
            destino.write_text(conteudo,"utf8",newline="\n")
        print(nome,"OK")
