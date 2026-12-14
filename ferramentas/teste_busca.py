"""Aceitação do Pergunte ao mapa, com PDF, interface e blocos da IA sem rede externa."""
import argparse
import hashlib
import json
import re
import subprocess
from urllib.parse import urljoin

import pymupdf
from playwright.sync_api import expect, sync_playwright

from externas import PUBLICAVEIS, RAIZ, validar_catalogo
from teste_leitor import PUBLICO, servir

LC39 = "lc-39-2006"
CF = "lei-12651-2012"
PDA = "lc-103-2020"
CASOS = [
    ("AEIA 9 várzeas rios córregos", LC39, 16, "Art. 78. A AEIA 9", "AEIA 9"),
    ("APP do Código Florestal largura do córrego", CF, 5, "a) 30 (trinta) metros", "APP"),
    ("Transferência do Direito de Construir preservação ambiental", LC39, 8,
     "Transferência de Potencial Construtivo da porção alienada", "TDC"),
    ("direito de preempção AEIA imóveis à venda", LC39, 7, "Art. 31. O Município", "direito de preempção"),
    ("EIV parecer do órgão ambiental paisagem", LC39, 5, "Art. 15. O Estudo de Impacto sobre a Vizinhança", "EIV"),
    ("APP de floresta ripária nascentes e restauração", CF, 5,
     "nascentes e dos olhos", "APP"),
    ("lei da Mata Atlântica supressão de vegetação em corredor entre remanescentes",
     "lei-11428-2006", 4, "formar corredores entre remanescentes", "corredores entre remanescentes"),
    ("qual a função do Código Florestal para corredor ecológico", CF, 10, "a formação de corredores ecológicos", "reserva legal"),
    ("LC 103 art. 36", PDA, 23, "Art. 36 Poderão ser declaradas", "APP municipal"),
    ("LC 103 art. 35 imunidade ao corte", PDA, 23, "imunes ao corte", "imunidade ao corte"),
    ("AEIA 4", LC39, 15, "Art. 73. A AEIA 4", "AEIA 4"),
    ("LC 40 art. 143", "lc-40-2006", 38, "edificações permanentes", "ZUPA"),
    ("LC 39 art 16", LC39, 5, "parecer do órgão ambiental", "EIV"),
    ("Lei 12.651/2012 art. 14", CF, 10, "Reserva Legal", "reserva legal"),
    ("licenciamento CETESB certidão municipal", "cetesb-017-2026", 3, "certidão municipal", "CETESB"),
    ("preempcao", LC39, 7, "alienação onerosa", "direito de preempção"),
    ("TDC", LC39, 8, "porção alienada", "TDC"),
    ("aeia-9", LC39, 16, "criar corredores ecológicos", "AEIA 9"),
]


def conferir_pack():
    pack = json.loads((PUBLICO / "dados/qa/pack.json").read_text("utf8"))
    catalogo, textos = validar_catalogo()
    fontes = pack["mapa_fontes_externas"]
    assert set(fontes) == PUBLICAVEIS
    assert set(pack["documentos_externos"]) == set(catalogo)
    for slug, doc in fontes.items():
        rel = catalogo[slug]["arquivo"]
        assert doc["arquivo"] == rel and not rel.startswith("apoio-za/")
        subprocess.run(["git", "ls-files", "--error-unmatch", "fontes_externas/" + rel],
                       cwd=RAIZ, check=True, stdout=subprocess.DEVNULL)
        copia = PUBLICO / "fontes/referencias" / rel
        assert hashlib.sha256(copia.read_bytes()).hexdigest() == doc["sha256"]
        with pymupdf.open(copia) as pdf:
            assert len(pdf) == len(doc["paginas"]) == pack["documentos_externos"][slug]["paginas"]
            for n, texto in textos[slug].items():
                assert texto == doc["paginas"][str(n)]
                if doc["metodo"] == "nativo_pymupdf":
                    assert texto == pdf[n - 1].get_text("text", sort=True).strip(), (slug, n)
    for it in pack["instrumentos"]:
        for ref in it["evidencias"]:
            if ref["documento"] not in fontes:
                assert "trecho" not in ref and ref.get("origem")
    return fontes


def verificar(pagina, base, fontes):
    erros = []
    pagina.on("pageerror", lambda erro: erros.append(str(erro)))
    pagina.goto(urljoin(base, "mapa.html"))
    pagina.locator("#btn-perguntar").click()
    expect(pagina.locator("#qa-status")).to_contain_text(f"{len(fontes)} fontes externas por página")
    entrada, botao = pagina.locator("#qa-input"), pagina.locator("#qa-btn")
    primeiro = pagina.locator(".qa-externas li").first
    itens = pagina.locator(".qa-instrumentos li")

    def buscar(q, i=0):
        entrada.fill(q)
        if i % 3 == 0:
            botao.click()
        elif i % 3 == 1:
            botao.tap()
        else:
            entrada.press("Enter")
        assert pagina.evaluate("QA.ultimaConsulta") == q, q

    for i, (q, slug, n, trecho, termo) in enumerate(CASOS):
        buscar(q, i)
        expect(primeiro.locator("span")).to_contain_text(trecho)
        expect(itens.first.locator("strong")).to_have_text(termo)
        expect(primeiro.locator("a")).to_have_attribute("href", f"fontes/referencias/{fontes[slug]['arquivo']}#page={n}")
        if slug == PDA:
            expect(primeiro).to_contain_text("OCR")
        if q == "LC 103 art. 36":
            expect(itens.first).to_contain_text("[[p.24]]")
            expect(pagina.locator(".qa-externas li").nth(1)).to_contain_text("Qualquer local que tenha excepcional valor")
        if termo == "EIV" and "paisagem" in q:
            expect(pagina.locator(".qa-externas li").nth(1)).to_contain_text("parecer do órgão ambiental")
        respostas = pagina.evaluate("QA.ultimoPacote.fontesExternas")
        assert (respostas[0]["id"], respostas[0]["pagina"]) == (slug, n), q
        for r in respostas:
            literal = r["texto"].removeprefix("… ").removesuffix(" …")
            original = fontes[r["id"]]["paginas"][str(r["pagina"])]
            assert literal in " ".join(original.split()), (q, r)
            assert len(re.findall(r"\bArt(?:igo|\.)\s*\d+", literal)) <= 1, (q, literal)
        assert pagina.evaluate("""([slug,n,trecho]) => {
          const prompt = QAIA.montarPrompt(QA.ultimaConsulta);
          const ref = '{' + slug + '} [[p.' + n + ']]';
          return prompt.usuario.includes(ref) && prompt.usuario.includes(trecho)
            && !QAIA.validar(ref, prompt.permitidas).length
            && QAIA.renderTexto(ref, prompt).includes('#page=' + n)
            && QAIA.validar('{outra-fonte} [[p.' + n + ']]', prompt.permitidas).length > 0
            && QAIA.validar('[[p.' + n + ']]', prompt.permitidas).length > 0
            && QAIA.validar('sem referência', prompt.permitidas).length > 0
            && !QAIA.validar('LACUNA: falta evidência', prompt.permitidas).length;
        }""", [slug, n, trecho]), q
        assert pagina.locator("#qa-resultados").evaluate("e => e.scrollWidth <= e.clientWidth + 1 && e.innerText.length < 30000"), q
    for q in ("AEIA 99", "Código Florestal art. 999", "Plano Diretor 2026 proposta rejeitada", "qzzwxx"):
        buscar(q)
        expect(pagina.locator(".qa-externas, .qa-instrumentos")).to_have_count(0)
    buscar("SNUC art. 25")
    expect(itens.first).to_contain_text("texto sem paginação")
    assert "[[p." not in itens.first.inner_text()
    expect(pagina.locator(".qa-externas")).to_have_count(0)
    buscar("APTA Boa Vista Emenda 51")
    expect(itens.first).to_contain_text("DO 785 [[p.19]]")
    expect(itens.first).to_contain_text("Expediente 204719 [[p.10]]")
    assert not pagina.locator('a[href*="apoio-za/"]').count()
    assert pagina.evaluate(r"""() => {
      const partes = qaPassagensExternas("Art.\n78. Várzeas\ncontinuação.\nArt.79. Brasital\nSeção II\nArtigo 80 - Outro.");
      const permitidas = new Set(['lc-39-2006@5', 'lei-12651-2012@5']);
      const html = QAIA.renderTexto('{lc-39-2006} [[p.5]] {lei-12651-2012} [[p.5]]', {permitidas});
      return partes.length === 4 && partes[0] === 'Art. 78. Várzeas continuação.'
        && html.includes('lc-39-2006-plano-diretor') && html.includes('lei-federal-12651-2012')
        && !QAIA.renderTexto('[[p.5]]', {permitidas}).includes('href');
    }""")
    buscar("drenagem mata comum sudeste desenvolvimento turístico")
    destino = pagina.locator('#qa-resultados a[href$="#drenagem-e-mata-a-sudeste"]')
    expect(destino).to_have_count(1)
    assert not pagina.evaluate("QAIA.montarPrompt(QA.ultimaConsulta).usuario.includes('37,54 ha')")
    destino.click()
    expect(pagina.locator("#drenagem-e-mata-a-sudeste")).to_be_visible()
    assert pagina.locator('img[src$="continuidade-drenagens.svg"]').evaluate("async i => { await i.decode(); return i.naturalWidth === 780 && i.width <= innerWidth }")
    assert not erros, erros


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--largura", type=int, default=390)
    parser.add_argument("--canal")
    args = parser.parse_args()
    fontes = conferir_pack()
    with servir(None) as url, sync_playwright() as pw:
        navegador = pw.chromium.launch(channel=args.canal)
        pagina = navegador.new_page(viewport={"width": args.largura, "height": 840}, has_touch=True)
        verificar(pagina, url, fontes)
        navegador.close()
    print(f"OK · {args.largura}px · {len(CASOS)} buscas, 4 negativas, SNUC, Lei Orgânica, PDFs e citações da IA.")
