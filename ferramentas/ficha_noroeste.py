"""Mapa offline e ficha de campo. Sem envio de dados ou automação de formulário."""
from io import BytesIO
import json
from pathlib import Path

import pymupdf
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

PASTA = Path(__file__).resolve().parents[1] / "publico/dados/entorno"
URL = ("https://administradorgeral.github.io/PNSRMataCamara/estudos/"
       "zona-de-amortecimento-e-revisao-rejeitada.html#onde-conferir-as-passagens")
L, H = A4
M = 36
W = L-2*M
VERDE, CINZA, PAPEL = "#104334", "#405a51", "#eef5ed"


def texto(c, x, y, s, tamanho=11, cor=VERDE, forte=False):
    fonte = "Helvetica-Bold" if forte else "Helvetica"
    if c.stringWidth(s, fonte, tamanho) > L-M-x+1:
        raise ValueError(f"Rever texto {s}")
    c.setFillColor(HexColor(cor))
    c.setFont(fonte, tamanho)
    c.drawString(x, H-y, s)


def linhas(c, x, y, s, largura, tamanho=11):
    for trecho in simpleSplit(s, "Helvetica", tamanho, largura):
        texto(c, x, y, trecho, tamanho, CINZA)
        y += tamanho+3
    return y


def cabecalho(c, pagina, titulo, frase):
    texto(c, M, 39, "MATA DA CÂMARA    /    SÃO ROQUE    /    NOROESTE", 10, forte=True)
    texto(c, L-64, 39, f"{pagina} / 2", 10, forte=True)
    texto(c, M, 75, titulo, 25, forte=True)
    if linhas(c, M, 97, frase, W) > 131:
        raise ValueError("Rever subtítulo")
    c.setStrokeColor(HexColor("#9cb4a4"))
    c.line(M, 49, L-M, 49)
    texto(c, M, 815, "Estudo independente   /   13 dez 2026   /   Sem efeito cadastral ou legal", 9, CINZA)
    texto(c, L-176, 815, "Abrir estudo e imagens  >", 10, forte=True)
    c.linkURL(URL, (L-182, 19, L-M, 42), relative=0)


def mapa(c, medidas):
    cabecalho(c, 1, "Onde verificar a ligação entre as matas",
              "Compare os trechos A e B, que cruzam a faixa simulada, com C, D e E, do lado do parque. "
              "Inclua o espaço entre A e B. As letras indicam hipóteses para vistoria.")
    caminhos = json.loads((PASTA/"desenhos-no.json").read_text("utf8"))
    s = W/900
    y0 = H-129-700*s
    c.drawImage(str(PASTA/"noroeste-cbers.png"), M, y0, W, 700*s)
    c.saveState()
    c.translate(M, y0)
    c.scale(s, s)
    clip = c.beginPath()
    clip.rect(0, 0, 900, 700)
    c.clipPath(clip, stroke=0)
    c.setLineJoin(1)
    for k, fundo, linha in (("parque", "#ffffff", "#102c20"), ("faixa", "#462800", "#ffbb4d")):
        path = c.beginPath()
        for item in caminhos[k].split("M")[1:]:
            for i, par in enumerate(item.split()):
                x, y = map(float, par.split(","))
                (path.lineTo if i else path.moveTo)(x, 700-y)
        for t, cor in [(7, fundo), (4, linha)]:
            c.setLineWidth(t)
            c.setStrokeColor(HexColor(cor))
            c.drawPath(path)
    for q in medidas["grade"]["positivas"]:
        x, y, _, _ = q["utm"]
        x, y = (x-282600)/2, (y-7396200)/2
        for t, cor in [(6, VERDE), (3, "#ffffff")]:
            c.setLineWidth(t)
            c.setStrokeColor(HexColor(cor))
            c.rect(x, y, 100, 100)
        c.setFillColor(HexColor(VERDE))
        c.circle(x-21, y+76, 18, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Helvetica-Bold", 22)
        c.drawCentredString(x-21, y+68, q["id"])
    c.setFillColor(white)
    c.rect(20, 19, 140, 58, stroke=0, fill=1)
    c.setStrokeColor(HexColor(VERDE))
    c.setLineWidth(4)
    c.line(40, 36, 140, 36)
    c.setFillColor(HexColor(VERDE))
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(90, 47, "200 m")
    c.restoreState()
    texto(c, M, 555, "Norte para cima    /    Quadrados de 200 m de lado    /    Linha laranja de 500 m    /    Parque em verde", 10, forte=True)
    for y, letra, nota in [
            (585, "A", "Conferir a passagem estreita, a presença de vegetação baixa e as margens da drenagem."),
            (620, "B", "Confrontar os limites diferentes dos dois mapas. Observar clareiras, estradas e cercas."),
            (655, "C–E", "Procurar rotas alternativas e barreiras na faixa interna. E cruza o parque cadastrado.")]:
        texto(c, M, y, letra, 12, forte=True)
        linhas(c, M+40, y, nota, W-40, 10.5)
    linhas(c, M, 695, "Não há cinco corredores confirmados. A linha de 500 m foi simulada a partir do CNUC de agosto "
           "de 2025. As posições são aproximadas. Use apenas acessos públicos ou autorizados.", W)
    linhas(c, M, 748, "Imagem do INPE, CBERS-4A WPM, 08/07/2026, 203/143, L4, banda 0, 2 m. Recorte e contraste do projeto, "
           "CC BY 4.0. Vetores do CNUC, PDA municipal e Inventário Florestal de São Paulo. Método e coordenadas no estudo.", W, 9)
    c.linkURL("https://data.inpe.br/bdc/stac/v1/collections/CB4A-WPM-L4-DN-1/items/CBERS_4A_WPM_20260708_203_143_L4",
              (M, 61, L-M, 109))
    c.showPage()


def ficha(c):
    cabecalho(c, 2, "Registro de uma observação",
              "Preencha uma cópia por trecho. Descreva o que viu e indique quando algo for relato ou hipótese. "
              "Se não conseguiu verificar, registre o motivo. O arquivo não envia as respostas.")
    def campo(nome, titulo, x, y, w, h, caracteres):
        texto(c, x, y, titulo, 11, forte=True)
        c.acroForm.textfield(name=nome, tooltip=titulo, x=x, y=H-y-8-h, width=w, height=h,
                            borderColor=HexColor("#93ad9f"), fillColor=HexColor(PAPEL), borderWidth=.6,
                            textColor=HexColor(VERDE), fontSize=11, maxlen=caracteres,
                            fieldFlags="multiline" if h > 36 else "", forceBorder=True)
    campo("trecho", "Trecho ou intervalo", M, 148, 148, 29, 20)
    campo("quando", "Data e horário", M+160, 148, 156, 29, 21)
    campo("tempo", "Tempo e chuva recente", M+328, 148, W-328, 29, 27)
    for y, nome, titulo in [
            (211, "referencia", "Referência pública e direção do olhar. Evite nomes e dados pessoais."),
            (300, "vegetacao", "Onde a mata continua ou se interrompe? Há árvores, arbustos ou só vegetação baixa?"),
            (389, "agua", "Há água, erosão ou sinal de enxurrada? Foi possível observar o sentido do fluxo?"),
            (478, "barreiras", "Que barreiras ou sinais de travessia de fauna observou? Por quanto tempo?"),
            (567, "usos", "Quais usos locais seriam afetados? Que benefício e custo teria a medida sugerida?"),
            (656, "confirmar", "O que precisa de nova vistoria ou confirmação técnica? Anote referências de fotos.")]:
        campo(nome, titulo, M, y, W, 56, 210)
    linhas(c, M, 752, "Não observar um animal não demonstra ausência. A imagem não determina propriedade nem permissão "
           "de acesso. Salve sua cópia e confira os campos antes de compartilhar.", W, 10)
    c.showPage()


def gerar():
    medidas = json.loads((PASTA/"passagens.json").read_text("utf8"))
    if medidas["janela"] != [282600,7396200,284400,7397600] or medidas["lado_m"] != 200:
        raise ValueError("Rever enquadramento da ficha")
    buf = BytesIO()
    c = Canvas(buf, pagesize=A4, invariant=1)
    c.setAuthor("Estudo da Mata da Câmara")
    c.setTitle("Mapa e ficha de vistoria do noroeste")
    mapa(c, medidas)
    ficha(c)
    c.save()
    with pymupdf.open("pdf", buf.getvalue()) as doc:
        if len(doc) != 2 or len({f.field_name for f in doc[1].widgets()}) != 9:
            raise ValueError("Rever campos")
    (PASTA/"ficha-noroeste.pdf").write_bytes(buf.getvalue())


if __name__ == "__main__":
    gerar()
