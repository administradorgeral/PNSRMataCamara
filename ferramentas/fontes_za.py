"""Verifica, recupera por assinatura e pesquisa PDFs de apoio sem publicar suas cópias."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from tempfile import TemporaryDirectory

import pymupdf

RAIZ = Path(__file__).resolve().parents[1]
FONTES = RAIZ / "fontes_externas"


def validar(p, item):
    if p.stat().st_size != item["bytes"]:
        raise ValueError(f"Tamanho divergente em {item['id']}")
    with p.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != item["sha256"]:
            raise ValueError(f"Assinatura divergente em {item['id']}")


def obter(p, item):
    if urlsplit(item["origem"]).scheme != "https":
        raise ValueError("Verificar origem HTTPS")
    p.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=p.parent) as temp:
        tmp = Path(temp) / p.name
        pedido = Request(item["origem"], headers={"User-Agent": "Mozilla/5.0 (compatible; AcervoPNMSR/1.0)"})
        with urlopen(pedido, timeout=60) as resp:
            if resp.status != 200 or urlsplit(resp.url).scheme != "https":
                raise ValueError(f"Não foi fornecida a cópia esperada por HTTPS (HTTP {resp.status})")
            tmp.write_bytes(resp.read(item["bytes"] + 1))
        validar(tmp, item)
        # Criação exclusiva. Jamais substituir uma edição local.
        p.hardlink_to(tmp)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--obter", action="store_true", help="Baixar apenas os ausentes com URL catalogada e SHA conferido")
    cli.add_argument("--ref", nargs="+", type=int, help="Números da bibliografia, inclusive fontes derivadas")
    cli.add_argument("--buscar", help="Texto literal, sem distinguir maiúsculas. Retorna somente identificadores de páginas.")
    args = cli.parse_args()
    dados = json.loads((RAIZ / "territorio/fontes-za.json").read_text("utf8"))
    assert [r["n"] for r in dados["referencias"]] == list(range(1, 123))
    soma = paginas = 0
    erros = []
    for item in dados["arquivos"]:
        if args.ref and item["ref"] not in args.ref:
            continue
        p = (FONTES / item["arquivo"]).resolve()
        if not p.is_relative_to(FONTES.resolve()):
            raise ValueError("Caminho fora do acervo")
        try:
            if not p.exists() and args.obter:
                obter(p, item)
            validar(p, item)
            if p.suffix == ".pdf":
                with pymupdf.open(p) as doc:
                    if doc.page_count != item["paginas"] or doc.needs_pass:
                        raise ValueError("Edição inválida")
                    paginas += len(doc)
                    if args.buscar:
                        onde = [x.number + 1 for x in doc
                                if args.buscar.casefold() in re.sub(r"\s+", " ", x.get_text()).casefold()]
                        if onde:
                            print(item["id"], p.name, "páginas", *onde)
            soma += 1
        except (OSError, ValueError, RuntimeError) as erro:
            erros.append((item["id"], str(erro)))
    print(f"{soma} arquivos verificados, {paginas} páginas de PDF. {len(erros)} pendências.")
    for chave, mensagem in erros:
        print(chave, mensagem)
    if erros or not soma:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
