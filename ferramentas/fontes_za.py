"""Verifica, recupera por assinatura e pesquisa PDFs de apoio sem publicar suas cópias."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.parse import urlencode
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


def obter(p, item, http_catalogado=False):
    if item.get("acesso"):
        raise ValueError(item["acesso"] + " " + item["origem"])
    origem = urlsplit(item["origem"])
    if origem.scheme != "https" and not (http_catalogado and origem.scheme == "http"):
        raise ValueError("Origem sem HTTPS. Conferir o catálogo antes de usar --http-catalogado")
    p.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=p.parent) as temp:
        tmp = Path(temp) / p.name
        pedido = Request(item["origem"], data=urlencode(item["post"]).encode() if "post" in item else None,
                         headers={"User-Agent": "Mozilla/5.0 (compatible; AcervoPNMSR/1.0)"})
        with urlopen(pedido, timeout=60) as resp:
            if resp.status != 200 or (urlsplit(resp.url).scheme != "https" and resp.url != item["origem"]):
                raise ValueError(f"Resposta ou redirecionamento inesperado (HTTP {resp.status})")
            tmp.write_bytes(resp.read(item["bytes"] + 1))
        validar(tmp, item)
        # Criação exclusiva. Jamais substituir uma edição local.
        p.hardlink_to(tmp)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--catalogo", choices=("za", "lacunas", "camara", "aguas", "d25"), default="za")
    cli.add_argument("--obter", action="store_true", help="Baixar apenas os ausentes com URL catalogada e SHA conferido")
    cli.add_argument("--http-catalogado", action="store_true",
                     help="Aceitar também endereços de origem HTTP com assinatura já registrada")
    cli.add_argument("--ref", nargs="+", type=int, help="Números da bibliografia, inclusive fontes derivadas")
    cli.add_argument("--buscar", help="Texto literal, sem distinguir maiúsculas. Retorna somente identificadores de páginas.")
    args = cli.parse_args()
    dados = json.loads((RAIZ / f"territorio/fontes-{args.catalogo}.json").read_text("utf8"))
    total = {"za": 122, "lacunas": 147}.get(args.catalogo)
    if total and [r["n"] for r in dados["referencias"]] != list(range(1, total + 1)):
        raise ValueError("Bibliografia incompleta")
    ids = {a["id"] for a in dados["arquivos"]}
    if args.catalogo in ("aguas", "d25"):
        if args.ref:
            cli.error(f"Para o catálogo {args.catalogo}, consulte o índice composto no JSON ou use --buscar.")
        previstos = {f"{d['id']}-{n:03}" for d in dados["indices"] for n in range(1,d["entradas"]+1)}
        refs = [n for r in dados["referencias"] for n in r["indice"]]
        sits = ("coletada", "anterior") if args.catalogo == "aguas" else ("coletada",)
        if (len(refs) != len(previstos) or set(refs) != previstos
                or any(r["id"] not in ids for r in dados["referencias"] if r["situacao"] in sits)):
            raise ValueError("Conferir referências cruzadas dos três índices")
    if (len(ids) != len(dados["arquivos"])
            or (args.catalogo not in ("aguas", "d25") and any(a["ref"] < 1 or (total and a["ref"] > total) for a in dados["arquivos"]))):
        raise ValueError("Verificar identificadores das fontes")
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
                obter(p, item, args.http_catalogado)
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
