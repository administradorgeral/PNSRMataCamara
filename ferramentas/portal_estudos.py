"""Publica os estudos canônicos e seus vínculos com o leitor e o mapa estático."""
import filecmp
import json
import re
import shutil
from html import escape
from pathlib import Path
from string import Template
from urllib.parse import quote, urlencode

import markdown
import yaml

from referencias_pdf import padrao_pdf, pagina_do_link, validar_intervalo

RAIZ = Path(__file__).resolve().parents[1]
PUBLICO = RAIZ / "publico"
SITE = "https://administradorgeral.github.io/PNSRMataCamara/"
REPO = "https://github.com/administradorgeral/PNSRMataCamara/blob/main/"
EIXOS = {"juridico-territorial": "Território e legislação", "social": "Participação social",
         "ambiental": "Biodiversidade", "fisico": "Meio físico", "gestao": "Gestão"}
MODELOS = RAIZ / "ferramentas/modelos-portal"


def carregar_json(caminho):
    return json.loads((RAIZ / caminho).read_text(encoding="utf-8"))


def modelo(nome, **valores):
    return Template((MODELOS / nome).read_text(encoding="utf-8")).substitute(valores)


def comparador_noroeste():
    medidas = carregar_json("publico/dados/entorno/passagens.json")
    paths = carregar_json("publico/dados/entorno/desenhos-no.json")
    celulas = medidas["grade"]["positivas"]
    if [c["id"] for c in celulas] != list("ABCDE") or medidas["lado_m"] != 200:
        raise ValueError("Rever a seleção das janelas e a descrição de cada área")
    xmin, _, _, ymax = medidas["janela"]
    botoes = ['<button type="button" data-trecho="todos" data-vista="0 0 900 700">Todos</button>']
    caixas = []
    for c in celulas:
        x, y = (c["utm"][0]-xmin)//2, (ymax-c["utm"][3])//2
        letra = c["id"]
        vx, vy = max(0, min(580, x-110)), max(0, min(420, y-90))
        botoes.append(f'<button type="button" data-trecho="{letra}" data-vista="{vx} {vy} 320 280">{letra}</button>')
        caixas.append(f'<g transform="translate({x} {y})" data-quadrado="{letra}">'
                      '<rect width="100" height="100"/><rect width="100" height="100"/>'
                      f'<text x="50" y="67">{letra}</text></g>')
    desenhos = [f'<path display="none" data-desenho="{k}" d="{escape(paths[k])}"/>'
                for k in ("municipal", "inventario", "comum")]
    desenhos.append('<g display="none" data-desenho="recuo">'
                    f'<path d="{escape(paths["ligada"])}"/>'
                    f'<path d="{escape(paths["separada"])}" fill="#cd9bff" stroke="#412270"/></g>')
    scl = carregar_json("publico/dados/entorno/alcance.json")["sentinel"]
    pontos = scl["pixels_linha_coluna"]
    if scl["contagem_centros"] != {"4": 1076, "5": 7} or len(pontos) != 7:
        raise ValueError("Rever o texto, a janela e as classes de cena do noroeste")
    pixels = "".join(f'<rect x="{c*10}" y="{l*10}" width="10" height="10"/>' for l,c in pontos)
    vx, vy = min(c for _,c in pontos)*10-70, min(l for l,_ in pontos)*10-65
    botoes.append(f'<button type="button" data-trecho="pixels" data-vista="{vx} {vy} 180 150">7 pixels</button>')
    return modelo("noroeste.html", pixels=pixels, quadrados="".join(caixas), botoes="".join(botoes),
                  desenhos="".join(desenhos), parque=escape(paths["parque"]), faixa=escape(paths["faixa"]))


def link_mapa(camada, estudo):
    return "mapa.html?" + escape(urlencode({"camada": camada, "estudo": estudo}))


def fontes_do_estudo(texto, estudo, catalogo, nomes, externos, publicados):
    """Resolve citações consecutivas no mesmo parágrafo e conserva o destino de retorno."""
    referencia = re.compile(
        r"(?P<link>\[[^\]\n]+\]\([^)\n]+\)|`[^`\n]+`)"
        r"|(?:(?P<slug>[a-z0-9-]+)\s+)?\[\[p\.(?P<pag>\d+)\]\]"
        + "|" + padrao_pdf(externos)
    )
    secao, numero = "", 0
    linhas = []

    def pdf(rel):
        if not (RAIZ / "fontes_externas" / rel).is_file():
            raise ValueError(f"Fonte externa ausente: {rel}")
        publicados.add(rel)
        return "../fontes/referencias/" + quote(rel, safe="/")

    for linha in texto.splitlines():
        ultimo = None
        if linha.startswith("## "):
            secao = linha[3:].strip()
        achado = secao == "Achados" and linha.startswith("- ")
        if achado:
            numero += 1
        retorno = {"estudo": estudo}
        if achado:
            retorno["achado"] = numero

        def destino(m):
            nonlocal ultimo
            if m["link"]:
                link = m["link"]
                if link.startswith("`") and link.endswith("`"):
                    rel = link[1:-1]
                    if rel.startswith("fontes_externas/") and rel.endswith(".pdf"):
                        rel_fonte = rel.removeprefix("fontes_externas/")
                        return f"[{escape(Path(rel).name)}]({pdf(rel_fonte)}#page=1)"
                    if (RAIZ / rel).is_file():
                        return f"[{escape(Path(rel).name)}]({REPO}{quote(rel)})"
                    return link
                if "](../../../" in link:
                    alvo = link.split("](../../../", 1)[1][:-1]
                    rel = alvo.partition("#")[0]
                    if not (RAIZ / rel).is_file():
                        raise ValueError(f"Arquivo ausente em {estudo}: {rel}")
                    if rel.startswith("fontes_externas/") and rel.endswith(".pdf"):
                        caminho = rel.removeprefix("fontes_externas/")
                        arq = externos.get(Path(caminho).name)
                        if not arq or arq["arquivo"] != caminho:
                            raise ValueError(f"PDF ausente no manifesto: {caminho}")
                        pag = pagina_do_link(alvo, arq["paginas"])
                        return f'{link.split("](", 1)[0]}]({pdf(caminho)}#page={pag})'
                    return link.replace("](../../../", "](" + REPO)
                link = link.replace("](" + SITE, "](../")
                if "](../fontes/ver.html?" in link:
                    return link[:-1] + "&" + urlencode(retorno) + ")"
                return link
            if m["pdf"]:
                arq = externos.get(m["pdf"])
                if not arq:
                    raise ValueError(f"Fonte externa sem correspondência em {estudo}: {m['pdf']!r}")
                pag = validar_intervalo(m, arq["paginas"])
                rotulo = m[0][m.start("pdf")-m.start():]
                return f"[{rotulo}]({pdf(arq['arquivo'])}#page={pag})"
            prefixo = ""
            if m["slug"] in catalogo:
                ultimo = m["slug"]
            elif m["slug"]:
                prefixo = m["slug"] + " "
            if not ultimo or not 1 <= int(m["pag"]) <= catalogo[ultimo]["paginas"]:
                raise ValueError(f"Citação sem documento ou página válida em {estudo}: {m[0]}")
            nome = nomes.get(ultimo, ultimo.replace("-", " "))
            params = urlencode({"doc": ultimo, "p": m["pag"], **retorno})
            return f"{prefixo}[{nome}, p. {m['pag']}](../fontes/ver.html?{params})"

        linha = referencia.sub(destino, linha)
        if achado:
            linha = f'- <span id="achado-{numero}"></span>' + linha[2:]
        linhas.append(linha)
    return "\n".join(linhas), numero


def galeria_pda(cartas, estudo, publicados):
    """Mantém a seleção cartográfica na mesma fonte do mapa. Funciona sem JS."""
    abertas, documentos = [], []
    for c in cartas:
        publicados.add(c["arquivo"])
        nome = escape(c["nome"])
        pdf = escape(c["pdf"])
        mb = f"{c['bytes']/1e6:.1f}".replace(".", ",")
        ref = "Anexo " + c["anexo"] if c.get("anexo") else "Mapa regional"
        nota = c.get("leitura", c.get("aviso", ""))
        mapa = ""
        if c.get("georef"):
            href = "../" + link_mapa(c["id"], estudo)
            mapa = f'<a class="ver-camada" href="{href}">Ver no mapa<span> · {nome}</span></a>'
        cartao = (f'<div class="folha-pda"><img loading="lazy" src="../{c["folha"]}" alt="">'
                  f'<small>{ref}</small><h3>{nome}</h3>'
                  + (f'<p>{escape(nota)}</p>' if nota else "")
                  + f'<div>{mapa}<a href="../{pdf}">PDF · {mb} MB<span> · {nome}</span></a></div></div>')
        (abertas if mapa else documentos).append(cartao)
    if not abertas or not documentos:
        raise ValueError("Regenerar o catálogo com 05_gis.py")
    comparar = "../" + link_mapa("pda-vegetacao", estudo) + "&amp;comparar=pda-hidrografia"
    return (f'<div class="guia-pda"><a class="acao" href="{comparar}">Comparar vegetação e hidrografia →</a>'
            f'<div class="cartas-pda">{"".join(abertas)}</div>'
            f'<details><summary>Consultar as outras {len(documentos)} cartas em PDF</summary>'
            f'<div class="cartas-pda">{"".join(documentos)}</div></details></div>')


def biblioteca_za():
    inventario = carregar_json("territorio/fontes-za.json")
    itens = []
    for fonte in inventario["arquivos"]:
        if fonte["grupo"] != "campo":
            continue
        if not fonte["origem"].startswith("https://"):
            raise ValueError("Verificar URL bibliográfica")
        url = escape(fonte["origem"]) + ("#page=33" if fonte["id"] == "73_19" else "")
        itens.append(f'<li><a href="{url}">{escape(fonte["rotulo"])}</a> '
                     f'<small>PDF · {fonte["paginas"]} p. · {fonte["bytes"]/1e6:.1f} MB</small></li>')
    return (f'<details class="biblioteca-za"><summary>Consultar {len(itens)} pesquisas e guias da Mata da Câmara e região</summary>'
            '<p>Os links abrem os documentos nas fontes de origem. Há artigos, relatórios, guias e versões do mesmo levantamento. '
            'Nem todos estudam a área externa ao parque.</p><ul>' + "".join(itens) + '</ul></details>')


def publicar(fontes_qa=()):
    catalogo = carregar_json("documentos_processados/catalogo.json")["documentos"]
    camadas = carregar_json("publico/dados/camadas.json")
    mapas = {c["id"]: c for c in camadas["camadas"] + camadas["vetores"]}
    externos = {Path(a["arquivo"]).name: a for a in carregar_json("fontes_externas/MANIFESTO.json")["arquivos"]}
    lacunas = {l["id"]: l for l in yaml.safe_load((RAIZ / "eixos/lacunas.yaml").read_text("utf-8"))["lacunas"]}
    config = yaml.safe_load((RAIZ / "eixos/portal.yaml").read_text("utf-8"))
    editoria = config["estudos"]
    raiz_md = RAIZ / "eixos/analises"
    analises = {p.relative_to(raiz_md).with_suffix("").as_posix(): p for p in raiz_md.glob("*/*.md")}
    if set(analises) != set(editoria):
        raise ValueError(f"Estudos sem correspondência editorial: {set(analises) ^ set(editoria)}")
    publicados = set(fontes_qa)
    nomes = {c["id"]: c["nome"] for c in camadas["camadas"]}
    nomes.update({"relatorio-tecnico": "Relatório técnico", "anexo-i": "Anexo I",
                  "anexo-iii": "Anexo III", "anexo-6-4-1-percepcao-da-sociedade-quanto-ao-pnmsr": "Questionário de percepção"})
    cartoes, paginas, navegacao = [], {}, {}
    pedidos = {}
    total = 0
    guia = ""
    for chave, ed in editoria.items():
        caminho = analises[chave]
        estudo = caminho.stem
        if not re.fullmatch(r"[a-z0-9-]+", estudo) or estudo in paginas:
            raise ValueError(f"Identificador de leitura inválido ou repetido: {estudo}")
        _, cab, texto = caminho.read_text("utf-8").split("---", 2)
        meta = yaml.safe_load(cab)
        titulo, resumo = escape(ed["titulo"]), escape(ed["resumo"])
        tema = escape(EIXOS[meta["eixo"]])
        url = f"estudos/{estudo}.html"
        corpo = texto.split("\n## ", 1)[1]
        texto_citado, n = fontes_do_estudo("## " + corpo, estudo, catalogo, nomes, externos, publicados)
        total += n
        cartoes.append(modelo("cartao.html", tema=tema, titulo=titulo, url=url,
                              resumo=resumo, n=n))

        md = markdown.Markdown(extensions=["tables", "toc"])
        artigo = md.convert(texto_citado)
        if "<!-- balanco-lacunas -->" in artigo:
            nomes_finais = {"respondida": "Respondida", "parcial": "Resposta parcial",
                            "limite": "Sem dados suficientes", "excluida": "Excluída do escopo"}
            linhas = []
            for l in lacunas.values():
                rotulo = nomes_finais[l["desfecho"]] if l["status"] == "fechada" else "Em aberto"
                linhas.append(f'<tr><th scope="row">{escape(l["id"].split("-")[1])} · {rotulo}</th>'
                              f'<td>{escape(l.get("sintese") or l["descricao"])}</td></tr>')
            artigo = artigo.replace("<!-- balanco-lacunas -->",
                '<table id="balanco-lacunas"><thead><tr><th>Questão</th><th>Resultado</th></tr></thead><tbody>'
                + "".join(linhas) + '</tbody></table>')
        if "<!-- esquema-paisagem -->" in artigo:
            artigo = artigo.replace("<!-- esquema-paisagem -->", modelo("conceitos-paisagem.html"))
        if "<!-- grafico-setores -->" in artigo:
            artigo = artigo.replace("<!-- grafico-setores -->", modelo("conceitos-dados.html"))
        if "<!-- passagens-no -->" in artigo:
            artigo = artigo.replace("<!-- passagens-no -->", comparador_noroeste())
        if "<!-- biblioteca-za -->" in artigo:
            artigo = artigo.replace("<!-- biblioteca-za -->", biblioteca_za())
        if "<!-- baixar-contribuicao -->" in artigo:
            bloco = re.search(r"^((?:>[^\n]*\n)+)\n<!-- baixar-contribuicao -->", corpo, re.M)
            if not bloco or artigo.count("<!-- baixar-contribuicao -->") != 1:
                raise ValueError(f"Esperado um modelo de contribuição em citação simples: {estudo}")
            pedido = "\n".join(l[1:].lstrip() for l in bloco[1].splitlines())
            pedidos[estudo] = modelo("contribuicao.txt", pedido=pedido, estudo=SITE + url)
            artigo = artigo.replace("<!-- baixar-contribuicao -->", (
                f'<p><a href="contribuicao-{escape(estudo)}.txt" download>'
                'Baixar o pedido para adaptar (TXT)</a></p>'))
            artigo = artigo.replace("<!-- historico-inicio -->", (
                '<details id="historico-za"><summary>Consultar o pedido e a ficha da etapa anterior</summary>'
                '<p>Material de arquivo. Os cálculos desta página usam somente a cartografia disponível.</p>'
                '<p><a href="../dados/entorno/ficha-noroeste.pdf" download>Ficha com mapa (PDF)</a></p>'))
            artigo = artigo.replace("<!-- historico-fim -->", "</details>")
        if "<!-- cartas-pda -->" in artigo:
            guia = (f'<a href="{url}#mapas-ambientais-de-sao-roque">'
                    f'Consultar os {len(camadas["cartas_pda"])} mapas ambientais do PDA →</a>')
            artigo = artigo.replace("<!-- cartas-pda -->", galeria_pda(camadas["cartas_pda"], estudo, publicados))
        indice = "".join(f'<a href="#{escape(h["id"])}">{escape(h["name"])}</a>' for h in md.toc_tokens)
        camada = ed.get("camada")
        navegacao[estudo] = {"titulo": ed["titulo"], "camada": camada}
        recurso = ""
        if camada:
            cfg = mapas[camada]
            recurso = (f'<aside class="recurso"><h2>Este estudo no mapa</h2><p>{escape(ed["leitura_mapa"])}</p>'
                       f'<a class="acao" href="../{link_mapa(camada, estudo)}">{escape(cfg["nome"])} →</a></aside>')
        proximo = ""
        if ed.get("lacuna"):
            lac = lacunas[ed["lacuna"]]
            if lac["status"] == "aberta":
                proximo = f'<aside id="em-aberto" class="recurso"><h2>O que falta verificar</h2><p>{escape(lac["como_fechar"])}</p></aside>'
        conteudo = modelo("estudo.html", tema=tema, titulo=titulo, resumo=resumo, indice=indice,
                          artigo=artigo, recurso=recurso, proximo=proximo,
                          data=meta.get("revisado_em", meta["elaborado_em"]).strftime("%d/%m/%Y"),
                          original=REPO + caminho.relative_to(RAIZ).as_posix())
        paginas[estudo] = modelo("pagina.html", titulo=titulo, raiz="../", conteudo=conteudo)
    destaque = config["destaque"]
    primeiro = editoria[destaque]
    capa = config["capa"]
    carta = mapas[capa["camada"]]
    destino = f"estudos/{Path(destaque).name}.html"
    pendente = lacunas.get(primeiro.get("lacuna"), {}).get("status") == "aberta"
    if Path(destaque).name in pedidos:
        ler = (f'<a href="{destino}#conclusao-do-estudo">Conclusão do estudo →</a> '
               f'<a href="{destino}#apta-regional-de-sao-roque">APTA Regional de São Roque →</a> '
               f'<a href="{destino}#agua-e-clima">Água e clima →</a> '
               f'<a href="{destino}#ate-onde-a-mata-continua">Comparar os quatro setores →</a> '
               f'<a href="{destino}#drenagem-e-mata-a-sudeste">Drenagem e mata a sudeste →</a>'
               f'<a href="{destino}#patrimonio-e-mata">Brasital e Sítio Santo Antônio →</a> '
               f'<a href="{destino}#vias-turismo-e-protecao-da-paisagem">Vias, turismo e paisagem →</a> '
               f'<a href="{destino}#regime-de-licenciamento-20252026">Licenciamento 2025–2026 →</a> '
               f'<a href="{destino}#morro-do-saboo">Morro do Saboó e rede de serras →</a> '
               f'<a href="{destino}#imagens-ao-nivel-do-solo">Imagens ao nível do solo →</a> '
               f'<a href="{destino}#matas-alem-dos-500-metros">Ver o mapa e as medidas →</a> '
               f'<a href="{destino}#onde-conferir-as-passagens">Comparar imagens de 2026 →</a> '
               f'<a href="{destino}#o-que-o-painel-verde-mostra-alem-de-500-m">Consultar o Painel Verde →</a>')
    else:
        ler = (f'<a href="{destino}#em-aberto">O que falta verificar →</a>' if pendente
               else f'<a href="{destino}#achados">Consultar os achados →</a>')
    inicio = modelo("inicio.html", titulo=escape(primeiro["titulo"]), resumo=escape(primeiro["resumo"]),
                    estudo=destino, ler=ler, guia=guia, imagem=escape(carta["imagem"]),
                    legenda=escape(capa["legenda"]), referencia=escape(capa["referencia"]),
                    vista="mapa.html?" + urlencode({"camada": carta["id"]}), cartoes="".join(cartoes),
                    quantidade=len(paginas), total=total)
    saida = PUBLICO / "estudos"
    saida.mkdir(exist_ok=True)
    for nome, pedido in pedidos.items():
        (saida / f"contribuicao-{nome}.txt").write_text(pedido, encoding="utf-8")
    for rel in sorted(publicados):
        destino = PUBLICO / "fontes/referencias" / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        origem = RAIZ / "fontes_externas" / rel
        # Um PDF aberto no leitor pode estar bloqueado contra escrita no Windows.
        if not destino.is_file() or not filecmp.cmp(origem, destino, shallow=False):
            shutil.copyfile(origem, destino)
    for nome, html in paginas.items():
        (saida / f"{nome}.html").write_text(html, encoding="utf-8")
    for antigo in saida.glob("*.html"):
        if antigo.stem not in paginas and "<!-- Gerado por portal_estudos.py -->" in antigo.read_text("utf-8"):
            antigo.unlink()
    (PUBLICO / "index.html").write_text(modelo("pagina.html", titulo="Estudos e mapas do parque", raiz="", conteudo=inicio), encoding="utf-8")
    (PUBLICO / "dados/estudos.json").write_text(json.dumps(navegacao, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Portal: {len(paginas)} estudos integrais, {total} achados.")


if __name__ == "__main__":
    publicar()
