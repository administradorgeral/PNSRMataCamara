"""Aceitação do leitor em navegador móvel emulado. Ver docs/portal-gis.md."""
import argparse
import csv
import hashlib
import io
import json
import re
from decimal import Decimal
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urljoin

from playwright.sync_api import expect, sync_playwright

PUBLICO = Path(__file__).resolve().parents[1] / "publico"


@contextmanager
def servir(base_url):
    if base_url:
        yield base_url.rstrip("/") + "/"
        return

    class Silencioso(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    class ServidorLocal(ThreadingHTTPServer):
        # A galeria solicita as cartas do PDA quase ao mesmo tempo.
        request_queue_size = 32

    with ServidorLocal(("127.0.0.1", 0), partial(Silencioso, directory=PUBLICO)) as http:
        thread = Thread(target=http.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{http.server_port}/"
        finally:
            http.shutdown()
            thread.join()


def verificar(page, base, capturas):
    leitor = urljoin(base, "fontes/ver.html?doc=")
    camadas = json.loads((PUBLICO / "dados/camadas.json").read_text(encoding="utf-8"))
    anexo = next(s for s in camadas["sem_georef"] if s["id"] == "anexo-iii")
    assert [p["pagina"] for p in anexo["pranchas"]] == list(range(1, 10))
    assert [p["pagina"] for p in anexo["pranchas"] if p["gpts"] == "inconsistente"] == [2, 4, 5, 6, 7, 8, 9]
    assert not any("rejeitad" in v["id"] or "2026" in v["id"] for v in camadas["vetores"])
    for p in anexo["pranchas"]:
        n = p["pagina"]
        page.goto(base)
        page.locator("#btn-camadas").tap()
        page.locator("#bloco-sem-geo summary").tap()
        page.get_by_role("link", name=f"Página {n} · {p['titulo']}", exact=True).tap()
        expect(page.locator("#titulo")).to_contain_text("Anexo III")
        expect(page.locator(f"#p-{n}")).to_have_text(f"Página {n} de 9")
        expect(page.locator("h1")).to_have_text(p["titulo"])
        situacao = page.locator("#situacao")
        if n in (8, 9):
            expect(situacao).to_contain_text("Proposta rejeitada em 8 de dezembro de 2026")
            expect(situacao).to_contain_text("LC 103/2020")
            assert situacao.evaluate("el => el.getBoundingClientRect().bottom <= document.querySelector('figure').getBoundingClientRect().top")
            expect(situacao.locator('a[href*="relatorio-de-votacao"]')).to_have_count(2)
        else:
            expect(situacao).to_have_count(0)
        expect(page.get_by_role("link", name="PDF original da Prefeitura")).to_have_attribute(
            "href", f"{anexo['pdf_oficial']}#page={n}")
        img = page.locator("#prancha")
        assert img.evaluate("async el => {await el.decode(); return el.naturalWidth > 1000}")
        assert img.evaluate("el => el.src") == urljoin(base, p["imagem"])
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
        expect(page.locator("#zoom")).to_be_visible()
        page.locator("#zoom").tap()
        assert page.locator("#quadro").evaluate("el => el.scrollWidth > el.clientWidth")
        page.locator("#zoom").tap()
        for sec, leg in zip(page.locator(".legenda").all(), p["legendas"], strict=True):
            itens = sec.locator("li")
            assert itens.all_text_contents() == leg["linhas"]
            assert itens.first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)") >= 16
            if "recorte" in leg:
                sec.locator("summary").tap()
                amostras = sec.locator(".amostra img")
                assert amostras.count() == sum(c is not None for c in leg["centros"])
                assert amostras.evaluate_all("imgs => imgs.every(i => i.complete && i.naturalWidth > 0)")
                recorte = sec.locator("details img")
                recorte.scroll_into_view_if_needed()
                assert recorte.evaluate("async el => {await el.decode(); return el.naturalWidth > 0}")
                assert recorte.evaluate("el => el.src") == urljoin(base, leg["recorte"])
        if capturas:
            page.evaluate("scrollTo(0,0)")
            page.screenshot(path=capturas / f"anexo-iii-p{n}.png", full_page=True)
    page.goto(base)
    page.locator("#btn-perguntar").tap()
    expect(page.locator("#qa-status")).to_contain_text("Acervo carregado")
    page.locator("#qa-input").fill("Qual a área da zona de amortecimento?")
    page.locator("#qa-btn").tap()
    expect(page.locator("#qa-resultados")).to_contain_text("265,29 ha")
    assert page.evaluate("QAIA.blocosDe(QA.ultimoPacote).some(b => b.includes('430,32 ha') && b.includes('165,03 ha'))")
    assert page.evaluate("""() => {
        const pac = qaPacote("vegetação continuidade geométrica além dos 500 metros");
        return pac.achados.some(a => a.simulacao && a.texto.includes('214,08 ha'))
          && qaSecaoResposta(pac).includes('#matas-alem-dos-500-metros')
          && !QAIA.blocosDe(pac).some(b => b.includes('214,08 ha'));
    }""")
    assert page.evaluate("""() => {
        const consultas = ['Como ampliar a zona de amortecimento?', 'Onde ampliar a ZA?',
                           'Quais as bases legais para garantir uma zona de amortecimento maior?'];
        return consultas.map(q => qaPacote(q)).every(pacote =>
            pacote.achados[0]?.texto.includes("Conselho Gestor")
            && pacote.normas.some(n => n.id === 'lei-municipal-5053-2019')
            && pacote.normas.some(n => n.id === 'lei-federal-9985-2000'));
    }""")
    assert page.evaluate("""() => {
        const consultas = ['500 m ou 3 km?', '500m ou 3km?', 'quinhentos metros ou três quilômetros?'];
        return consultas.every(q => qaPacote(q).achados[0]?.texto.includes('até 3 km'))
          && qaPacote('fragilidade potencial do meu bairro').achados[0]?.texto.includes('54,55%');
    }""")
    page.locator("#qa-input").fill("Plano Diretor 2026 proposta rejeitada")
    page.locator("#qa-btn").tap()
    historico = page.locator(".qa-resposta").filter(has=page.get_by_text("Histórico legislativo e documental", exact=True))
    expect(historico).to_contain_text("03/2026")
    expect(historico).to_contain_text("04/2026")
    assert page.evaluate("""() => {
        const pac = QA.ultimoPacote;
        const estudos = qaPacote('Roseli Senna Ganem').referenciais;
        const blocos = QAIA.blocosDe(pac);
        return !pac.normas.some(n => n.tipo === 'projeto-de-lei' || n.tipo === 'referencial' || n.uso)
          && estudos.some(n => n.id === 'ganem-2015-zonas-de-amortecimento')
          && blocos.some(b => b.startsWith('[Histórico') && b.includes('03/2026'))
          && !blocos.some(b => b.startsWith('[Norma') && /REJEITADA/.test(b));
    }""")
    page.locator("#qa-input").fill("Anexo III mapas zona de amortecimento")
    page.locator("#qa-btn").tap()
    assert not page.locator('#qa-resultados a[href*="/blob/main/blob/main/"]').count()
    with page.expect_popup() as destino:
        page.locator('#qa-resultados a[href="fontes/ver.html?doc=anexo-iii&p=1"]').first.tap()
    citacao = destino.value
    expect(citacao.locator("#p-1")).to_have_text("Página 1 de 9")
    citacao.get_by_role("link", name="Página 8", exact=True).tap()
    expect(citacao.locator("#p-8")).to_be_visible()
    citacao.close()
    # Pontos interiores conferidos com GEOS no primeiro polígono da feição 4
    # do PDA 2019. O primeiro cai em um vazio; o segundo, na área da classe.
    resultados = page.evaluate("""async () => {
        const vetores = await qaGeoVetores();
        const camada = "zoneamento-ambiental-pda-2019";
        const classe = vetores[camada].features[4].properties;
        return [[-23.55957148, -47.08786320], [-23.55026633, -47.10219593]]
          .map(([lat, lon]) => (qaIntersecao(lat, lon)[camada] || []).includes(classe));
    }""")
    assert resultados == [False, True]
    page.evaluate("qaDossie({lat: -23.53150, lng: -47.11000})")
    expect(page.locator("#qa-dossie")).to_contain_text("A incidência neste ponto depende de ato e cartografia validados")
    page.goto(leitor + "anexo-iii&p=10")
    expect(page.get_by_role("status")).to_contain_text("A página 10 não existe")
    expect(page.locator("#prancha")).to_have_count(0)
    page.get_by_role("link", name="Página 9", exact=True).tap()
    expect(page.locator("#p-9")).to_be_visible()
    page.goto(leitor + "anexo-iii&p=3x")
    expect(page.get_by_role("status")).to_contain_text("inválida")

    for md in sorted((PUBLICO / "fontes/markdown").glob("*.md")):
        if md.stem == "anexo-iii":
            continue
        page.goto(leitor + md.stem)
        expect(page.locator("#fonte")).to_be_visible()
        marcas = re.findall(r"^\[\[p\.(\d+)\]\]\s*$", md.read_text(encoding="utf-8"), re.M)
        ids = page.locator(".pagina").evaluate_all("as => as.map(a => a.id)")
        assert ids == ["p-" + n for n in marcas] and len(ids) == len(set(ids)), md.stem
        if md.stem == "relatorio-tecnico":
            assert ids == [f"p-{n}" for n in range(1, 249)]
            expect(page.locator("#p-235 + aside")).to_contain_text("revogou")
            expect(page.locator("#p-155 + aside")).to_contain_text("265,29 ha")
            for numero in (153, 155, 156):
                origem = page.locator(f'.origem-tabela a[href$="__p{numero}__tr1.png"]')
                expect(origem).to_have_count(1)
                figura = page.request.get(origem.evaluate("a => a.href"))
                assert figura.ok
                dados = page.locator(f'.origem-tabela a[href$="__p{numero}__tr1.csv"]')
                arquivo = page.request.get(dados.evaluate("a => a.href"))
                assert arquivo.ok
                png = PUBLICO / f"fontes/tabelas/relatorio-tecnico__p{numero}__tr1.png"
                assert hashlib.sha256(figura.body()).digest() == hashlib.sha256(png.read_bytes()).digest()
                tabela = origem.locator("xpath=../following-sibling::table[1]")
                linhas = list(csv.reader(io.StringIO(arquivo.body().decode("utf-8-sig"))))
                assert tabela.locator("tr").evaluate_all("rs => rs.map(r => Array.from(r.cells, c => c.textContent.trim()))") == linhas
                if numero == 155:
                    assert len(linhas[1:-1]) == 15
                    assert sum(Decimal(r[1].replace(",", ".")) for r in linhas[1:-1]) == Decimal("430.32")
                if numero == 156:
                    assert ["Solo exposto", "10,56", "2%", "6,19", "1%", "-1%"] in linhas
            page.locator('.p-anc[href="#p-13"]').first.tap()
            expect(page.locator("#p-13")).to_be_in_viewport()
            assert page.locator("#p-13").bounding_box()["y"] >= page.locator("header").bounding_box()["height"]
        if "analises-quimicas" in md.stem:
            expect(page.locator("td", has_text="54,04").first).to_be_attached()
    page.goto(leitor + "relatorio-tecnico&p=248")
    expect(page.locator("#p-248")).to_be_in_viewport()
    page.goto(leitor + "relatorio-tecnico&p=249")
    expect(page.get_by_role("status")).to_contain_text("A página 249 não existe")
    # O acervo atual tem tabelas em Markdown. Exercita também uma conversão
    # com tabela HTML e legenda de figura entre dois marcadores de página.
    page.evaluate("""() => renderizar('[[p.1]]\\n<table><tr><td>Hidrografia</td></tr></table>\\n'
        + '<!-- Start of picture text -->\\nVista aérea<br><!-- End of picture text -->\\n'
        + '## Ver também [[p.2]]\\n[[p.2]]')""")
    expect(page.locator("td")).to_have_text("Hidrografia")
    expect(page.locator("p").filter(has_text="Vista aérea")).to_have_text("Vista aérea")
    expect(page.locator("h3 a")).to_have_attribute("href", "#p-2")
    expect(page.locator("#p-2")).to_have_count(1)
    page.goto(leitor + "anexo-ii&p=2")
    expect(page.get_by_role("status")).to_contain_text("consta no documento")
    page.route("**/mapas/anexo-iii__p2.webp", lambda route: route.abort())
    page.goto(leitor + "anexo-iii&p=2")
    expect(page.get_by_role("status")).to_contain_text("Falha ao carregar a imagem da página 2")
    page.route("**/mapas/anexo-iii__p4__legenda1.webp", lambda route: route.abort())
    page.goto(leitor + "anexo-iii&p=4")
    expect(page.get_by_role("status")).to_contain_text("Falha ao carregar os símbolos")
    expect(page.get_by_text("Rede viária", exact=True)).to_be_visible()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", help="Portal publicado. O padrão serve publico/ num endereço local.")
    parser.add_argument("--canal", help="Canal do navegador, por exemplo msedge.")
    parser.add_argument("--largura", type=int, default=360)
    parser.add_argument("--capturas", type=Path, help="Pasta opcional para capturas das nove páginas.")
    args = parser.parse_args()
    if args.capturas:
        args.capturas.mkdir(parents=True, exist_ok=True)
    with servir(args.base_url) as url, sync_playwright() as pw:
        browser = pw.chromium.launch(channel=args.canal)
        page = browser.new_page(viewport={"width": args.largura, "height": 800}, is_mobile=True,
                                has_touch=True, device_scale_factor=1)
        erros = []
        page.on("pageerror", lambda erro: erros.append(str(erro)))
        verificar(page, url, args.capturas)
        assert not erros, erros
        browser.close()
    print(f"OK · {args.largura}px · 9 pranchas, 8 recortes, 28 documentos, 248 destinos e avisos.")
