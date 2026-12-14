"""Percursos públicos entre estudo, achado, fonte, camada e consulta livre."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import expect, sync_playwright

from teste_leitor import PUBLICO, servir
from referencias_pdf import pagina_do_link


def verificar(browser, base, largura, captura):
    indice = json.loads((PUBLICO / "dados/estudos.json").read_text("utf-8"))
    pack = json.loads((PUBLICO / "dados/qa/pack.json").read_text("utf-8"))
    vp = {"width": largura, "height": 820}
    contexto = browser.new_context(viewport=vp, has_touch=True)
    page = contexto.new_page()
    erros = []
    page.on("pageerror", lambda exc: erros.append(str(exc)))
    page.goto(base)
    expect(page.locator(".cartao")).to_have_count(len(indice))
    assert page.locator(".carta img").evaluate("async i => { await i.decode(); return i.naturalWidth > 500 }")
    if captura:
        page.screenshot(path=captura)
    expect(page.locator(".destaque h2")).to_contain_text("Como ampliar a zona de amortecimento")
    page.goto(urljoin(base, "estudos/zoneamento-do-entorno-apos-rejeicao-dos-pls-2026.html"))
    expect(page.locator("h1")).to_contain_text("Quais regras de uso do solo")
    expect(page.locator(".texto")).to_contain_text("A série publicada pela Prefeitura sob “MAPAS VIGENTES” confirma publicação e identificação")
    expect(page.locator('a[href*="carta_viii_%28p_aei%29_emenda_09_21102031.pdf"]')).to_have_count(3)
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    page.goto(base)
    page.get_by_role("link", name="Conclusão do estudo").click()
    expect(page.locator("#conclusao-do-estudo")).to_be_in_viewport()
    linhas = page.locator("#balanco-lacunas tbody tr")
    expect(linhas).to_have_count(len(pack["lacunas"]))
    for i,l in enumerate(pack["lacunas"]):
        expect(linhas.nth(i)).to_contain_text(l.get("sintese") or l["descricao"])
    assert not page.locator("#em-aberto").count()
    page.goto(base)
    page.get_by_role("link", name="Água e clima").click()
    expect(page.locator("#agua-e-clima")).to_be_in_viewport()
    assert page.locator('img[src$="aguas.svg"]').evaluate("async i=>{await i.decode();return i.naturalHeight>0 && i.width<=innerWidth}")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    dados = page.request.get(urljoin(base, "dados/entorno/aguas.json")).json()
    assert dados["apa"]["no_recorte_3km_ha"] == 0 and round(dados["apa"]["distancia_m"]/1000, 2) == 4.78
    assert dados["clima"]["dias"] == 5141 and dados["clima"]["meses_zerados_sem_dias"] == 57
    assert dados["clima"]["meses"]["2018-01"]["mensal_mm"] is None
    for rotulo in ["Abrir a APA no mapa", "Abrir a drenagem do parque"]:
        page.get_by_role("link", name=rotulo).click()
        page.wait_for_url("**/mapa.html?camada=*", wait_until="domcontentloaded")
        page.wait_for_function("""() => typeof camadas !== "undefined" && camadas.filter(c=>c.visivel).length === 1
                              && camadas.find(c=>c.visivel).cfg.id === parametrosPortal.get("camada")""")
        if "APA" in rotulo:
            page.wait_for_function("""() => mapa.hasLayer(localizador) && mapa.getBounds().contains(pontoParque)
                    && porId("apa-itupararanga").overlay.getLayers()[0]?.feature.properties.OBJECTID === 1910132""")
        page.locator("#voltar-estudo").click()
        expect(page.locator("#agua-e-clima")).to_be_in_viewport()
    page.goto(base)
    page.get_by_role("link", name="APTA Regional de São Roque").click()
    expect(page.locator("#apta-regional-de-sao-roque")).to_be_in_viewport()
    page.get_by_role("link", name="Abrir a APTA no mapa").click()
    page.locator("#legenda-matas summary").click(timeout=20000)
    expect(page.locator("#apta-teste")).to_contain_text("33 de 33")
    expect(page.locator("#pat-conta")).to_contain_text("1,44 ha")
    expect(page.locator("#pat-fontes")).to_have_attribute("href", urljoin(base, "estudos/zona-de-amortecimento-e-revisao-rejeitada.html#apta-regional-de-sao-roque"))
    page.locator("#apta-vias").click()
    expect(page.locator(".leaflet-tooltip")).to_have_text(["APTA","Mata da Câmara"])
    for classe in ["via-mario","via-silveira"]:
        expect(page.locator(".leaflet-matas-pane path." + classe).first).to_be_visible()
    assert page.evaluate("mapa.getBounds().contains(pontoParque) && mapa.getBounds().contains([-23.520324,-47.128168])")
    page.locator("#voltar-estudo").click()
    assert urlsplit(page.url).fragment == "apta-regional-de-sao-roque"
    page.goto(base)
    page.get_by_role("link", name="Licenciamento 2025–2026").click()
    expect(page.locator("#regime-de-licenciamento-20252026")).to_be_in_viewport()
    expect(page.locator(".texto")).to_contain_text("15.190/2025")
    expect(page.locator(".texto")).to_contain_text("3.704,49 m")
    page.goto(base)
    page.get_by_role("link", name="Morro do Saboó").click()
    expect(page.locator("#morro-do-saboo")).to_be_in_viewport()
    assert page.locator('img[src$="saboo.svg"]').evaluate("async i=>{await i.decode();return i.naturalHeight>0 && i.width<=innerWidth}")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    d25 = page.request.get(urljoin(base, "dados/entorno/d25.json")).json()
    assert round(d25["parque"]["distancia_divisa_municipal_m"], 2) == 3704.49
    assert d25["aneis_m"]["3000"]["fora_sao_roque_ha"] == 0.0
    assert round(d25["saboo"]["distancia_parque_m"], 2) == 7334.01
    assert d25["saboo"]["conectividade_parque"]["comum"]["intersecao_1km_ha"] == 0.0
    assert d25["panoramax"]["imagens"] == 0
    page.goto(base)
    page.get_by_role("link", name="Imagens ao nível do solo").click()
    expect(page.locator("#imagens-ao-nivel-do-solo")).to_be_in_viewport()
    expect(page.locator(".texto")).to_contain_text("Panoramax")
    page.goto(base)
    page.get_by_role("link", name="Brasital e Sítio Santo Antônio").click()
    expect(page.locator("#patrimonio-e-mata")).to_be_in_viewport()
    img_carta = page.locator('img[src$="carta-viii-pmd2006-norte-up.png"]')
    assert img_carta.evaluate("async i=>{await i.decode(); return i.naturalHeight > 1000}")
    link_integral = img_carta.locator("xpath=ancestor::a[1]").get_attribute("href")
    assert link_integral.endswith("carta-VIII-aeias-interesse-ambiental-norte-up.png")
    assert link_integral.startswith("https://administradorgeral.github.io/PNSRMataCamara/")
    if base.startswith("https://"):
        assert page.request.get(link_integral).status == 200
    from PIL import Image
    assert Image.open(PUBLICO / "dados/cartas/carta-VIII-aeias-interesse-ambiental-norte-up.png").size == (3246, 2856)
    assert page.get_by_text("Toque ou clique na prancha", exact=False).count() == 1
    assert page.get_by_text("O derivado não substitui a fonte", exact=False).count() == 1
    page.get_by_role("link", name="Abrir a Brasital no mapa").click()
    legenda = page.locator("#legenda-matas summary")
    expect(legenda).to_contain_text("Brasital", timeout=20000)
    dados = json.loads((PUBLICO / "dados/entorno/patrimonio.json").read_text("utf8"))
    for local in ["apta", "brasital", "sitio"]:
        legenda.click()
        page.locator("#pat-local").select_option(local)
        for raio in ["100","250","500"]:
            legenda.click()
            page.locator("#pat-raio").select_option(raio)
            for chave in ["estadual","municipal","comum"]:
                legenda.click()
                page.locator("#pat-base").select_option(chave)
                parcela = dados["locais"][local]["janelas"][raio]["vegetacao"][chave]
                for campo in ["total_ha","ligada_ha"]:
                    expect(page.locator("#pat-conta")).to_contain_text(f"{parcela[campo]:.2f}".replace(".",",")+" ha")
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    legenda.click()
    page.locator("#pat-geral").click()
    expect(page.locator(".leaflet-tooltip")).to_have_count(3)
    page.locator("#voltar-estudo").click()
    assert urlsplit(page.url).fragment == "patrimonio-e-mata"
    page.goto(base)
    page.get_by_role("link", name="Comparar os quatro setores").click()
    inicio = page.locator("#ate-onde-a-mata-continua")
    expect(inicio).to_be_in_viewport()
    assert page.locator('img[src$="entorno/alcance.svg"]').evaluate("async i => { await i.decode(); return i.naturalWidth > 0 }")
    alcance = json.loads((PUBLICO / "dados/entorno/alcance.json").read_text("utf8"))
    for pos, grupo, chaves in [(1, "setores", ["original_ha", "intersecao_ha", "trajeto_comum_ha"]),
                               (2, "raios_m", ["faixa_adicional_ha", "ligada_externa_ha", "drenagem_na_ligada_km"])]:
        linhas = inicio.locator(f"xpath=following::table[{pos}]").locator("tbody tr")
        itens = alcance[grupo]
        for i, k in enumerate(["SO", "SE", "NO", "NE"] if pos == 1 else itens):
            celulas = linhas.nth(i).locator("td").all_text_contents()
            assert celulas[1:] == [f"{itens[k][campo]:,.2f}".translate(str.maketrans(",.", ".,")) for campo in chaves]
    page.get_by_role("link", name="Abrir as ligações até 1,5 km").click()
    expect(page.locator(".leaflet-matas-pane path")).to_have_count(8)
    expect(page.locator("#legenda-matas summary")).to_contain_text("1,5 km")
    page.locator("#legenda-matas summary").click()
    expect(page.locator("#ligacao-matas")).to_contain_text("33 alinhamentos")
    expect(page.locator("#trocar-matas")).to_contain_text("1 km")
    page.locator("#ver-faces").check()
    expect(page.locator(".leaflet-matas-pane path")).to_have_count(9)
    assert "vias=1" in page.url
    page.locator("#ver-faces").uncheck()
    expect(page.locator(".leaflet-matas-pane path")).to_have_count(8)
    assert "vias=1" not in page.url
    expect(page.locator("#trecho-faces option")).to_have_count(14)
    page.locator("#trecho-faces").select_option("0")
    expect(page.locator("#legenda-matas summary")).to_contain_text("SALVETTI")
    expect(page.locator(".leaflet-matas-pane path")).to_have_count(10)
    page.locator("#legenda-matas summary").click()
    expect(page.locator("#texto-faces")).to_contain_text("2,21 ha")
    expect(page.locator("#texto-faces")).to_contain_text("2,41 ha")
    page.locator("#ver-faces").uncheck()
    expect(page.locator(".leaflet-matas-pane path")).to_have_count(8)
    assert page.locator("#estudo-matas").get_attribute("href").endswith("#ate-onde-a-mata-continua")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    page.locator("#voltar-estudo").click()
    assert urlsplit(page.url).fragment == "ate-onde-a-mata-continua"
    page.get_by_role("link", name="Ver os logradouros sobre a mata").click()
    expect(page.locator("#ver-faces")).to_be_checked()
    expect(page.locator(".leaflet-matas-pane path")).to_have_count(9)
    page.locator("#voltar-estudo").click()
    assert urlsplit(page.url).fragment == "vias-turismo-e-protecao-da-paisagem"
    expect(page.locator("#vias-turismo-e-protecao-da-paisagem")).to_be_in_viewport()
    expect(page.locator("#historico-za blockquote")).to_be_hidden()
    page.locator("#historico-za summary").click()
    fala = page.locator(".texto blockquote")
    expect(fala).to_contain_text("Conselho Gestor")
    expect(fala).to_contain_text("10.804/2026")
    expect(page.locator('a[href$="13112026164721.pdf#page=6"]').first).to_be_visible()
    expect(page.locator('a[href$="19112026161410.pdf#page=11"]').first).to_be_visible()
    expect(page.locator(".texto")).to_contain_text("127,8903 ha")
    expect(page.locator(".texto")).to_contain_text("16/12/2026")
    expect(page.locator('a[href$="lei-5053-2019-conselho-gestor.pdf#page=1"]').first).to_be_visible()
    expect(page.get_by_role("link", name="Critérios do roteiro paulista")).to_have_attribute(
        "href", "../fontes/referencias/referenciais/roteiro-metodologico-sp-2022-planos-de-manejo-ucs.pdf#page=49")
    expect(page.locator('a[href$="lc-39-2006-plano-diretor-vigente.pdf#page=14"]').first).to_be_visible()
    with page.expect_download() as arquivo:
        page.get_by_role("link", name="Baixar o pedido", exact=False).click()
    pedido = arquivo.value.path().read_text("utf-8")
    assert "\n\n".join(fala.locator("p").all_text_contents()) in pedido
    assert "511/2026" in pedido and "Lei municipal 5.053/2019" in pedido
    assert "214 hectares" in pedido and "A e B" in pedido and "ficha-noroeste.pdf" in pedido
    page.goto(base)
    page.get_by_role("link", name="Comparar imagens de 2026").click()
    expect(page.locator("#onde-conferir-as-passagens")).to_be_in_viewport()
    figura = page.locator("#comparador-no")
    expect(figura.locator("svg")).to_be_visible()
    for letra in "ABCDE":
        figura.locator(f'button[data-trecho="{letra}"]').click()
        expect(figura.locator("[aria-pressed=true]")).to_have_text(letra)
        expect(figura.locator("[data-quadrado]:visible")).to_have_count(1)
        expect(figura.locator("#no-situacao")).to_contain_text(letra + " ·")
    for nome in ["sentinel", "cbers"]:
        figura.locator("#no-cena").select_option(nome)
        img = figura.locator("#no-" + nome)
        expect(img).to_be_visible()
        assert img.evaluate("async i => {const a = new Image(); a.src = i.href.baseVal; await a.decode(); return a.naturalWidth > 0}")
    for opcao in ["comum", "municipal", "inventario", "recuo"]:
        figura.locator("#no-cobertura").select_option(opcao)
        expect(figura.locator(f'[data-desenho="{opcao}"]')).to_be_visible()
    expect(figura.locator("#no-roxo")).to_be_visible()
    figura.locator("button[data-trecho=todos]").click()
    expect(figura.locator("[data-quadrado]:visible")).to_have_count(5)
    figura.locator("button[data-trecho=pixels]").click()
    expect(figura.locator("#no-pixels rect:visible")).to_have_count(7)
    expect(figura.locator("#no-sentinel")).to_be_visible()
    expect(figura.locator("#no-cobertura")).to_have_value("")
    expect(figura.locator("[data-quadrado]:visible")).to_have_count(0)
    figura.locator("button[data-trecho=todos]").click()
    expect(figura.locator("#no-pixels")).to_be_hidden()
    page.locator("#historico-za summary").click()
    with page.expect_download() as ficha:
        page.locator('a[download][href$="ficha-noroeste.pdf"]').click()
    assert ficha.value.path().read_bytes() == (PUBLICO / "dados/entorno/ficha-noroeste.pdf").read_bytes()
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    page.goto(base)
    page.get_by_role("link", name="Ver o mapa e as medidas", exact=False).click()
    expect(page.locator("#matas-alem-dos-500-metros")).to_be_in_viewport()
    assert page.locator('img[src$="entorno/matas.svg"]').evaluate("async i => { await i.decode(); return i.naturalWidth > 0 }")
    biblioteca = page.locator(".biblioteca-za")
    biblioteca.locator("summary").click()
    expect(biblioteca.locator('a[href^="https://"]')).to_have_count(27)
    expect(biblioteca.locator('a[href$="v5n18.pdf#page=33"]')).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    medicoes = json.loads((PUBLICO / "dados/entorno/faixas.json").read_text("utf-8"))
    subzona = medicoes["subzona_pda"]["total"]
    assert subzona == medicoes["subzona_pda"]["quadrantes"]["NO"]
    for chave in ("alem_500_ha", "entre_500_1000_ha", "alem_1000_ha", "ligada_500_1000_ha"):
        expect(page.locator(".texto")).to_contain_text(f"{subzona[chave]:.2f} ha".replace(".", ","))
    expect(page.locator('a[href$="lc-103-2020-plano-diretor-ambiental.pdf#page=13"]').first).to_be_visible()
    painel = json.loads((PUBLICO / "dados/entorno/painel-verde.json").read_text("utf-8"))
    expect(page.locator('a[href$="/painel-verde.json"]')).to_be_visible()
    trecho = page.locator("#o-que-o-painel-verde-mostra-alem-de-500-m")
    tabela = trecho.locator("xpath=following::table[1]")
    total = painel["mata_500_1000"]["uniao_temas_m2"]
    expect(page.locator(".texto")).to_contain_text(f"{total:,.0f} m²".replace(",", "."))
    for nome, valores in medicoes["quadrantes_500_1000"].items():
        rotulo = {"NO": "Noroeste", "SO": "Sudoeste", "SE": "Sudeste", "NE": "Nordeste"}[nome]
        area = painel["quadrantes_mata_500_1000"][nome]["uniao_temas_m2"]
        expect(tabela.locator("tr").filter(has_text=rotulo)).to_contain_text(f"{area:,.0f} m²".replace(",", "."))
        linha = page.locator("#matas-alem-dos-500-metros").locator("xpath=following::table[1]").locator("tr").filter(has_text=rotulo)
        for campo in ["comum_ha", "continua_ha", "drenagens_em_comum_km"]:
            expect(linha).to_contain_text(f"{valores[campo]:.2f}".replace(".", ","))
    page.get_by_role("link", name="Explorar a simulação no mapa").click()
    expect(page.locator(".leaflet-matas-pane path")).to_have_count(8)
    expect(page.locator("#ver-matas")).to_be_checked()
    page.locator("#legenda-matas summary").click()
    expect(page.locator("#legenda-matas")).to_contain_text("Subzona de biodiversidade")
    expect(page.locator("#legenda-matas")).to_contain_text("não delimita a zona legal")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    page.locator("#voltar-estudo").click()
    assert urlsplit(page.url).fragment == "matas-alem-dos-500-metros"
    page.get_by_role("link", name="Ver o trecho a noroeste no mapa").click()
    expect(page.locator("#legenda-matas summary")).to_contain_text("Noroeste")
    zoom = page.evaluate("mapa.getZoom()")
    page.locator("#legenda-matas summary").click()
    page.locator("#foco-matas").click()
    assert page.evaluate("mapa.getZoom()") < zoom
    page.locator("#legenda-matas summary").click()
    page.locator("#foco-subzona").click()
    assert page.evaluate("mapa.getZoom()") == zoom
    page.locator("#voltar-estudo").click()
    assert urlsplit(page.url).fragment == "o-que-fica-de-fora-a-noroeste"
    expect(page.locator("#o-que-fica-de-fora-a-noroeste")).to_be_in_viewport()
    page.route("**/dados/entorno/triagem.geojson*", lambda rota: rota.abort(), times=1)
    page.get_by_text("Comparar com o uso do solo", exact=True).first.click()
    expect(page.locator("#estado-matas")).to_contain_text("indisponível")
    page.locator(".leaflet-image-layer").evaluate("i=>i.decode()")
    page.locator("#btn-camadas").click()
    page.locator("#ver-matas").check()
    expect(page.locator(".leaflet-matas-pane path")).to_have_count(8)
    page.locator("#ver-matas").uncheck()
    expect(page.locator("#legenda-matas")).to_be_hidden()
    assert page.evaluate("porId('pda-uso').visivel")
    achados = 0
    for id_estudo, estudo in indice.items():
        page.goto(base)
        page.locator(".cartao h3").get_by_text(estudo["titulo"], exact=True).click()
        expect(page.locator("h1")).to_have_text(estudo["titulo"])
        itens = page.locator('[id^="achado-"]')
        achados += itens.count()
        assert itens.count() > 0
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
        assert page.locator(".sumario nav a").evaluate_all("as => as.every(a => document.getElementById(a.hash.slice(1)))")
        assert "[[p." not in page.locator(".texto").inner_text()
        if id_estudo == "zona-de-amortecimento-e-revisao-rejeitada":
            artigo = page.locator(".texto")
            expect(artigo).to_contain_text("99,68%")
            expect(artigo).to_contain_text("45 graus")
            expect(artigo.locator("tr").filter(has_text="Média").filter(has_text="19,10%")).to_contain_text("54,76%")
            expect(artigo.locator("tr").filter(has_text="Média").filter(has_text="19,10%")).to_contain_text("54,57%")
            expect(artigo.locator('a[href$="Mapa%20Fragilidade%20Potencial.pdf#page=1"]').first).to_be_visible()
            expect(artigo.locator('a[href$="pda-2019-texto-integral.pdf#page=111"]').first).to_contain_text("111–113")
            expect(artigo.locator('a[href$="Hidro%20.pdf"]').first).to_be_visible()
            assert artigo.locator('img[src$="carta-2021-faixa.png"]').evaluate_all("imgs => Promise.all(imgs.map(i => i.decode())).then(() => imgs.length > 0)")
        link = page.locator('article a[href*="achado="]').first
        origem = link.get_attribute("href")
        link.click()
        expect(page.locator("#voltar-estudo")).to_have_accessible_name("Voltar ao estudo · " + estudo["titulo"])
        page.locator("#voltar-estudo").click()
        assert urlsplit(page.url).fragment == "achado-" + origem.split("achado=")[1]
        if estudo["camada"]:
            page.locator(".recurso .acao").click()
            page.wait_for_function("typeof camadas !== 'undefined' && camadas.some(c => c.visivel)")
            assert page.evaluate("camadas.filter(c=>c.visivel).map(c=>c.cfg.id)") == [estudo["camada"]]
            page.locator("#btn-camadas").click()
            li = page.locator(".camada").filter(has=page.locator('.bt-vis[aria-pressed="true"]'))
            li.locator("summary").click()
            expect(li.get_by_text("Ler o estudo · " + estudo["titulo"])).to_have_attribute("href", "estudos/" + id_estudo + ".html")
        else:
            assert page.locator('a[href*="camada="]').count() == 0
    assert achados == sum(len(a["achados"]) for a in pack["analises_estruturadas"])

    page.goto(base)
    page.get_by_role("link", name="Consultar os 21 mapas ambientais", exact=False).click()
    guia = page.locator(".guia-pda")
    expect(guia.locator(".folha-pda")).to_have_count(21)
    expect(guia.locator(".ver-camada")).to_have_count(6)
    guia.locator("summary").click()
    expect(guia).to_contain_text("Quatro cores divergem")
    falhas = guia.locator(".folha-pda img").evaluate_all("""async ls => {
        const falhas = [];
        await Promise.all(ls.map(async i => {
            i.loading = 'eager';
            try { await i.decode() }
            catch(e) { falhas.push([i.currentSrc || i.src, e.message]) }
        }));
        return falhas;
    }""")
    assert not falhas, falhas
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    guia.locator("a.acao").click()
    page.wait_for_function("typeof modoComparar !== 'undefined' && modoComparar?.b === 'pda-hidrografia'")
    assert page.evaluate("modoComparar.a === 'pda-vegetacao' && mapa.hasLayer(localizador)")
    page.locator(".leaflet-image-layer").evaluate_all("imgs=>Promise.all(imgs.map(i=>i.decode()))")
    page.locator("#divisor").press("ArrowLeft")
    page.evaluate("mapa.zoomIn(1, {animate:false}); mapa.panBy([45, 8], {animate:false})")
    # Os recortes dos dois rasters devem coincidir com o divisor no espaço da tela.
    assert page.evaluate("""() => {
      const eixo = divisor.getBoundingClientRect().left + divisor.offsetWidth/2;
      return ["a","b"].every(lado => {
        const img = porId(modoComparar[lado]).overlay.getElement();
        const caixa = img.getBoundingClientRect();
        const fracao = parseFloat(img.style.clipPath.match(/[0-9.]+%/)[0])/100;
        const borda = lado === "a" ? caixa.right-fracao*caixa.width : caixa.left+fracao*caixa.width;
        return Math.abs(borda-eixo) < 1;
      });
    }""")
    page.locator("#btn-camadas").click()
    page.locator("#btn-pda").click()
    expect(page.locator("details[open] .legenda-pda")).to_have_count(2)
    page.locator("#btn-fechar").click()
    page.locator("#voltar-estudo").click()
    expect(page.locator("#mapas-ambientais-de-sao-roque")).to_be_in_viewport()

    links = guia.locator(".ver-camada").evaluate_all("as => as.map(a => a.href)")
    for url in links:
        page.goto(url)
        page.wait_for_function("typeof camadas !== 'undefined' && camadas.some(c => c.visivel)")
        assert page.evaluate("""() => {
          const ativas = camadas.filter(c => c.visivel);
          return ativas.length === 1 && ativas[0].cfg.id === parametrosPortal.get("camada")
            && mapa.hasLayer(localizador) && mapa.getBounds().contains(pontoParque);
        }""")
        page.locator(".leaflet-image-layer").evaluate("i=>i.decode()")
        page.locator("#btn-camadas").click()
        page.locator("#btn-pda").click()
        legenda = page.locator("details[open] .legenda-pda img")
        legenda.scroll_into_view_if_needed()
        assert legenda.evaluate("async i => {await i.decode(); return i.naturalWidth >= 750}")
    page.goto(urljoin(base, "mapa.html?camada=proposta-rejeitada"))
    expect(page.locator("#dica-geo")).to_contain_text("Camada indisponível")
    page.locator("#btn-camadas").click()
    vetor = page.locator(".camada").filter(has_text="Zoneamento vigente (LC 40/2006)")
    vetor.locator(".bt-vis").click()
    page.wait_for_function("porId('zoneamento-vigente-lc40-2006').overlay.getLayers().length > 0")
    page.locator("#chk-osm").check()
    assert page.evaluate("mapa.hasLayer(baseOsm)")
    page.locator("#chk-osm").uncheck()
    page.locator("#btn-comparar").click()
    page.locator("#btn-comparar").click()
    expect(vetor.locator(".bt-vis")).to_have_attribute("aria-pressed", "true")
    # Uma interrupção inicial e uma segunda requisição lenta reproduzem a conexão móvel.
    busca = urljoin(base, "mapa.html?painel=perguntar")
    page.route("**/dados/qa/pack.json", lambda rota: rota.abort(), times=1)
    page.goto(busca)
    expect(page.locator("#qa-status")).to_contain_text("tentar novamente")
    pendentes = []
    page.route("**/dados/qa/pack.json", lambda rota: pendentes.append(rota), times=1)
    page.locator("#qa-input").fill("Qual é a área da zona de amortecimento?")
    with page.expect_request("**/dados/qa/pack.json"):
        page.locator("#qa-btn").click()
    expect(page.locator("#qa-status")).to_contain_text("responder à pergunta")
    pendentes[0].continue_()
    expect(page.locator("#qa-resultados")).to_contain_text("Limites das evidências")
    page.locator("#qa-input").fill("APTA Regional CAVE")
    page.locator("#qa-btn").click()
    expect(page.locator("#qa-resultados")).to_contain_text("1,44 ha")
    page.locator("#qa-input").fill("Lei 15.190 CETESB")
    page.locator("#qa-btn").click()
    expect(page.locator("#qa-resultados")).to_contain_text("15.190/2025")
    page.locator("#qa-input").fill("Morro do Saboó")
    page.locator("#qa-btn").click()
    expect(page.locator("#qa-resultados")).to_contain_text("7,33 km")
    page.locator("#qa-input").fill("Street View Panoramax")
    page.locator("#qa-btn").click()
    expect(page.locator("#qa-resultados")).to_contain_text("Panoramax")
    page.evaluate("qaDossie({lat:-23.520324, lng:-47.128168})")
    expect(page.locator("#qa-dossie")).to_contain_text("distância até o limite fica indeterminada")
    expect(page.locator("#qa-dossie")).not_to_contain_text("limite da RBCV mais próximo")
    page.locator('#qa-resultados a[href^="estudos/"]').first.click()
    expect(page.locator("#achados")).to_be_visible()
    assert not erros, erros
    contexto.close()

    sem_js = browser.new_context(java_script_enabled=False, viewport=vp)
    leitura = sem_js.new_page()
    leitura.goto(base)
    leitura.locator(".link-achados").first.click()
    expect(leitura.locator("#achados")).to_be_visible()
    leitura.goto(base)
    leitura.get_by_role("link", name="Comparar imagens de 2026").click()
    expect(leitura.locator("#comparador-no svg")).to_be_visible()
    expect(leitura.locator(".no-controles")).to_be_hidden()
    leitura.locator("#historico-za summary").click()
    expect(leitura.locator('a[download][href$="ficha-noroeste.pdf"]')).to_be_visible()
    sem_js.close()
    return len(indice), achados


if __name__ == "__main__":
    assert pagina_do_link("arquivo.pdf#page=9", 9) == 9
    for fragmento in ("page=10", "page=0", "page=x", "page=-1"):
        try:
            pagina_do_link("arquivo.pdf#" + fragmento, 9)
        except ValueError:
            continue
        raise AssertionError(f"Página inválida aceita: {fragmento}")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url")
    parser.add_argument("--largura", type=int, default=390)
    parser.add_argument("--canal")
    parser.add_argument("--captura", type=Path)
    args = parser.parse_args()
    pasta = PUBLICO / "fontes/referencias"
    for pdf in pasta.rglob("*.pdf"):
        origem = PUBLICO.parent / "fontes_externas" / pdf.relative_to(pasta)
        assert hashlib.sha256(pdf.read_bytes()).digest() == hashlib.sha256(origem.read_bytes()).digest()
    with servir(args.base_url) as url, sync_playwright() as pw:
        navegador = pw.chromium.launch(channel=args.canal)
        estudos, achados = verificar(navegador, url, args.largura, args.captura)
        navegador.close()
    print(f"OK · {args.largura}px · {estudos} estudos, {achados} achados, retorno à leitura, mapa, perguntas e leitura sem JS.")
