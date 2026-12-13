"""Confere os recortes nativos e gera imagens para a consulta. --consultar compara com os servidores."""
import argparse
from hashlib import sha256
from io import RawIOBase
import json
from pathlib import Path
from urllib.request import Request, urlopen
import zlib

import numpy as np
from PIL import Image
import rasterio
from rasterio.transform import from_origin

RAIZ = Path(__file__).resolve().parents[1]
CAT = json.loads((RAIZ / "territorio/cenas-noroeste.json").read_text("utf8"))
PASTA = RAIZ / "publico/dados/entorno"
JANELA = tuple(CAT["limites"])


class FaixasHTTP(RawIOBase):
    """Leitura parcial do TIFF em tiras do INPE. Conferir posição de cada resposta."""
    def __init__(self, url):
        self.url = url
        self.pos = 0
        self.inicio = 0
        self.tamanho = None
        self.carregar(0, 512)

    def carregar(self, inicio, n):
        fim = inicio + n - 1
        req = Request(self.url, headers={"Range": f"bytes={inicio}-{fim}"})
        with urlopen(req, timeout=90) as r:
            local, _, tamanho = r.headers["Content-Range"].partition("/")
            if (r.status != 206 or local != f"bytes {inicio}-{fim}"
                    or self.tamanho not in (None, int(tamanho))):
                raise ValueError("Faixa HTTP inconsistente")
            self.tamanho = int(tamanho)
            self.dados = r.read(n+1)
            if len(self.dados) != n:
                raise ValueError("Faixa HTTP incompleta")
            self.inicio = inicio

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.tamanho)[whence] + offset
        return self.pos

    def read(self, n=-1):
        if n < 0 or n > 16_000_000:
            raise ValueError("Rever tamanho das tiras")
        n = min(n, self.tamanho-self.pos)
        if not n:
            return b""
        if not self.inicio <= self.pos <= self.inicio+len(self.dados)-n:
            self.carregar(self.pos, min(max(n, 512000), self.tamanho-self.pos))
        i = self.pos-self.inicio
        self.pos += n
        return self.dados[i:i+n]


def ler_inpe(url):
    # O TIFF original tem mais de 2 GB. Ler só o diretório e as linhas que cruzam a janela.
    import tifffile
    with FaixasHTTP(url) as fp, tifffile.TiffFile(fp) as tif:
        pg = tif.pages[0]
        t = pg.geotiff_tags
        if (int(t["ProjectedCSTypeGeoKey"]) != 32723 or tuple(t["ModelPixelScale"][:2]) != (2, 2)
                or tuple(t["ModelTiepoint"][:3]) != (0, 0, 0) or int(t["GTRasterTypeGeoKey"]) != 1
                or pg.rowsperstrip != 1 or pg.compression != 8 or pg.predictor != 1
                or pg.dtype != np.dtype("int16") or tif.byteorder != "<"):
            raise ValueError("Mudança de grade ou codificação CBERS")
        x, y = t["ModelTiepoint"][3:5]
        oeste, sul, leste, norte = JANELA
        col, lin = (oeste-x)/2, (y-norte)/2
        if not col.is_integer() or not lin.is_integer():
            raise ValueError("Recorte desalinhado")
        i, j = int(col), int(lin)
        fim = j + (norte-sul)//2
        offsets, tamanhos = pg.dataoffsets, pg.databytecounts
        linhas = []
        for a in range(j, fim, 100):
            b = min(a+100, fim)
            fp.carregar(offsets[a], offsets[b-1]+tamanhos[b-1]-offsets[a])
            for k in range(a, b):
                fp.seek(offsets[k])
                linha = np.frombuffer(zlib.decompress(fp.read(tamanhos[k])), dtype="<i2")
                if linha.size != pg.imagewidth:
                    raise ValueError("Tira incompleta")
                linhas.append(linha[i:i+(leste-oeste)//2].copy())
        return np.stack(linhas)[None, :, :]


def ler_sentinel(url, passo):
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_TIMEOUT="45"):
        with rasterio.open(url) as src:
            w = src.window(*JANELA)
            if (src.crs.to_epsg() != 32723 or src.window_transform(w) != grade(passo)
                    or w.round_offsets().round_lengths() != w):
                raise ValueError("Rever grade da cena Sentinel")
            return src.read(window=w)


def grade(passo):
    return from_origin(JANELA[0], JANELA[3], passo, passo)


def ler(nome, consultar=False):
    item = CAT["camadas"][nome]
    caminho = RAIZ / "fontes_externas" / item["arquivo"]
    passo = item["resolucao_m"]
    if sha256(caminho.read_bytes()).hexdigest() != item["sha256"]:
        raise ValueError(f"Assinatura divergente em {caminho}")
    with rasterio.open(caminho) as src:
        if (src.crs.to_epsg() != 32723 or tuple(src.bounds) != JANELA or src.transform != grade(passo)
                or src.tags()["SOURCE"] != item["produto"] or src.tags()["ASSET"] != item["banda"]):
            raise ValueError(f"Georreferência ou origem divergente em {caminho}")
        dados = src.read()
    if sha256(dados.tobytes()).hexdigest() != item["sha256_amostras"]:
        raise ValueError("Assinatura dos pixels divergente")
    if consultar:
        if nome == "cbers":
            original = ler_inpe(item["url"])
        else:
            original = ler_sentinel(item["url"], passo)
        if dados.dtype != original.dtype or not np.array_equal(dados, original):
            raise ValueError(f"A cena remota difere do recorte {nome}")
    return dados


def gerar(consultar=False):
    PASTA.mkdir(exist_ok=True, parents=True)
    for nome in ("sentinel", "classificacao", "cbers"):
        dados = ler(nome, consultar)
        print(nome, dados.shape, "conferido" + (" também na origem" if consultar else ""), flush=True)
        if nome == "classificacao":
            continue
        if nome == "cbers":
            baixo, alto = np.percentile(dados[dados > 0], [1, 99])
            pixels = np.clip(255*(dados[0].astype(float)-baixo)/(alto-baixo), 0, 255).astype("uint8")
        else:
            pixels = dados.transpose(1, 2, 0)
        Image.fromarray(pixels).save(PASTA / f"noroeste-{nome}.png")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--consultar", action="store_true")
    gerar(cli.parse_args().consultar)
