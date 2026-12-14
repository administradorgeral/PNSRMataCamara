"""Gera PNGs públicos das cartas norte-up, sem alterar documentos-fontes.

Os PDFs derivados de leitura ficam em documentos_processados/mapas/ e podem ser
regenerados por seus scripts de perícia. O verificador confere hash SHA-256,
origem registrada no manifesto e metadado de procedência do derivado.
"""
import hashlib
import json
from pathlib import Path

import pymupdf as fitz

RAIZ = Path(__file__).resolve().parents[1]
MAPAS = RAIZ / "documentos_processados/mapas"
SAIDA = RAIZ / "publico/dados/cartas"
MANIFESTO = RAIZ / "fontes_externas/MANIFESTO.json"
CARTAS = {
    "carta-I-macrozoneamento-ambiental-norte-up": {
        "titulo": "Carta I — Macrozoneamento Ambiental",
        "origem": "fontes_externas/cartas_vigente_2006/carta I.pdf",
    },
    "carta-III-macrozonas-uso-ocupacao-norte-up": {
        "titulo": "Carta III — Macrozonas de uso e ocupação",
        "origem": "fontes_externas/cartas_vigente_2006/Carta III (P_Macrozonas).dwg alterado-Layout1.pdf",
    },
    "carta-IV-zonas-urbanas-perimetro-sede-norte-up": {
        "titulo": "Carta IV — Zonas urbanas, Perímetro São Roque",
        "origem": "fontes_externas/cartas_vigente_2006/Carta IV (P_Macrozonas Sede) mod-Layout1.pdf",
    },
    "carta-VIII-aeias-interesse-ambiental-norte-up": {
        "titulo": "Carta VIII — Áreas de Especial Interesse",
        "origem": "fontes_externas/cartas_vigente_2006/cartaVIII.pdf",
        "saida": "../entorno/carta-viii-pmd2006-norte-up.png",
        "escala": 0.72,
        "saida_integral": "carta-VIII-aeias-interesse-ambiental-norte-up.png",
        "escala_integral": 1.5,
    },
}


def renderizar():
    manifesto = json.loads(MANIFESTO.read_text(encoding="utf-8"))
    fontes = {item["arquivo"]: item for item in manifesto["arquivos"]}
    SAIDA.mkdir(parents=True, exist_ok=True)
    for base, item in CARTAS.items():
        pdf = MAPAS / f"{base}.pdf"
        if not pdf.is_file():
            raise FileNotFoundError(f"Derivado não encontrado; regenere-o: {pdf}")
        doc = fitz.open(pdf)
        if doc.page_count != 1:
            raise ValueError(f"Esperada uma página em {pdf}, encontradas {doc.page_count}")
        page = doc[0]
        if page.rect.width <= page.rect.height:
            raise ValueError(f"Derivado não está em orientação norte-up horizontal: {pdf} {page.rect}")
        origem = doc.metadata.get("subject", "")
        origem_rel = item["origem"].removeprefix("fontes_externas/")
        fonte = fontes.get(origem_rel)
        if fonte is None:
            raise ValueError(f"Fonte não registrada no manifesto: {origem_rel}")
        original = RAIZ / "fontes_externas" / origem_rel
        if not original.is_file():
            raise FileNotFoundError(f"PDF original ausente: {original}")
        sha = hashlib.sha256(original.read_bytes()).hexdigest()
        sha_esperado = fonte.get("sha256")
        if sha_esperado and sha != sha_esperado:
            raise ValueError(f"Hash do PDF original diverge do manifesto: {origem_rel}")
        # Os scripts de perícia registram caminhos relativos à raiz do projeto
        # ou à pasta fontes_externas; exigir origem declarada e 'derivado'.
        nomes_origem = {item["origem"], origem_rel}
        if not any(nome in origem for nome in nomes_origem) or "derivado" not in origem.casefold():
            raise ValueError(f"Metadados sem procedência/derivação em {pdf}; fonte {origem_rel}, sha {sha}")
        scale = item.get("escala", min(0.72, 1800 / page.rect.width))
        pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False, annots=True)
        destino = (SAIDA / item["saida"]).resolve() if item.get("saida") else SAIDA / f"{base}.png"
        destino.parent.mkdir(parents=True, exist_ok=True)
        pix.save(destino, output="png")
        print(f"{item['titulo']}: {pix.width}×{pix.height}, {destino.stat().st_size:,} bytes")
        if item.get("saida_integral"):
            escala_integral = item["escala_integral"]
            integral = page.get_pixmap(matrix=fitz.Matrix(escala_integral, escala_integral), alpha=False, annots=True)
            destino_integral = SAIDA / item["saida_integral"]
            integral.save(destino_integral, output="png")
            print(f"  integral: {integral.width}×{integral.height}, {destino_integral.stat().st_size:,} bytes")


if __name__ == "__main__":
    renderizar()
