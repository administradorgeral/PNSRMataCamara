# -*- coding: utf-8 -*-
"""Indexa fontes externas jurídicas e técnicas em Markdown com marcadores [[p.N]].

Saída derivada (regenerável, fora do Git em documentos_processados/externas/):
  - <id>.md: texto página a página com marcadores [[p.N]]
  - catalogo_externo.json: metadados, sha256, método (nativo | ocr_winrt) e páginas

Nunca modifica fontes_externas/. Para PDFs digitalizados com apenas carimbo
textual (caso da LC 103/2020), usa o OCR offline pt-BR nativo do Windows
(Windows.Media.Ocr) sobre renderização 150 dpi, com cache por SHA-256.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf

from externas import (ALVOS, CATALOGO, FONTES, SAIDA, cabecalho, conferir,
                      gravar, ler_catalogo, metadados, sha256, validar_catalogo)

PS_OCR = r"""
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($WinRtTask, $ResultType) {
    $netTask = $asTaskGeneric.MakeGenericMethod($ResultType).Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}
$pt = [Windows.Globalization.Language, Windows.Globalization, ContentType=WindowsRuntime]::new('pt-BR')
$ocr = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($pt)
if ($null -eq $ocr) { throw 'OCR pt-BR indisponivel' }
$dir = $args[0]
$out = $args[1]
$sb = New-Object System.Text.StringBuilder
foreach ($f in (Get-ChildItem "$dir\*.png" | Sort-Object Name)) {
    [void]$sb.AppendLine("=== $($f.BaseName) ===")
    $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
    $stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bmp = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $res = Await ($ocr.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
    foreach ($ln in $res.Lines) { [void]$sb.AppendLine($ln.Text) }
    $bmp.Dispose()
    $stream.Dispose()
}
[System.IO.File]::WriteAllText($out, $sb.ToString(), [System.Text.UTF8Encoding]::new($false))
"""


def texto_util(txt: str) -> str:
    """Remove carimbo repetitivo da Câmara para medir texto útil real."""
    limpo = re.sub(r"Autenticação do documento no site https://citta\.click/[^\n]+", "", txt)
    return re.sub(r"\s+", " ", limpo).strip()


def ocr_pdf_winrt(doc, intervalo) -> list[str]:
    with TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for i in intervalo:
            doc[i - 1].get_pixmap(dpi=150).save(str(tmp_dir / f"p{i:04d}.png"))
        ps1 = tmp_dir / "run_ocr.ps1"
        ps1.write_text(PS_OCR, encoding="utf-8")
        out_txt = tmp_dir / "ocr.txt"
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1), str(tmp_dir), str(out_txt)],
            check=True,
        )
        raw = out_txt.read_text(encoding="utf-8")
    partes = re.split(r"^=== p(\d+) ===$", raw, flags=re.M)
    if list(map(int, partes[1::2])) != list(intervalo):
        raise ValueError("OCR devolveu sequência de páginas incorreta")
    return [t.strip() for t in partes[2::2]]


def extrair(meta, force):
    with pymupdf.open(FONTES / meta["arquivo"]) as doc:
        # sort=True fragmenta o carimbo vertical da Câmara em palavras invertidas.
        # Medir a camada original antes de ordenar as linhas da saída.
        vazias = sum(len(texto_util(p.get_text("text"))) < 30 for p in doc)
        if vazias <= len(doc) * 0.6:
            textos = [p.get_text("text", sort=True).strip() for p in doc]
            # Ex.: a ficha catalográfica do Roteiro SP é uma imagem isolada.
            imagens = [p.number + 1 for p in doc if not textos[p.number] and p.get_images()]
            for i in imagens:
                textos[i - 1], = ocr_pdf_winrt(doc, [i])
            if imagens:
                meta["paginas_ocr"] = imagens
                return "misto", textos
            return "nativo_pymupdf", textos
        cache = SAIDA / "ocr" / f"v{meta['versao']}-{meta['sha256']}"
        cache.mkdir(parents=True, exist_ok=True)
        textos = []
        for inicio in range(1, len(doc) + 1, 10):
            intervalo = range(inicio, min(inicio + 10, len(doc) + 1))
            lote = cache / f"{inicio}.json"
            if force or not lote.is_file():
                print(f"OCR pt-BR {meta['id']} pp. {inicio}–{intervalo[-1]}", flush=True)
                dados = ocr_pdf_winrt(doc, intervalo)
                gravar(lote, json.dumps(dados, ensure_ascii=False))
            dados = json.loads(lote.read_text("utf-8"))
            if len(dados) != len(intervalo) or not all(isinstance(t, str) for t in dados):
                raise ValueError(f"Lote inválido em {lote}. Repetir com --force --apenas {meta['id']}")
            textos.extend(dados)
        return "ocr_winrt_ptbr", textos


def processar(force, apenas):
    SAIDA.mkdir(parents=True, exist_ok=True)
    try:
        catalogo = ler_catalogo()
    except (FileNotFoundError, ValueError, KeyError):
        catalogo = {}
    for alvo in ALVOS:
        slug = alvo[0]
        if apenas and slug not in apenas:
            continue
        meta = metadados(alvo)
        if not force:
            try:
                conferir(meta, catalogo.get(slug, {}))
                print(f"Cache íntegro {slug}")
                continue
            except (OSError, ValueError) as erro:
                print(f"Reindexando {slug} ({erro})")
        meta["metodo"], textos = extrair(meta, force)
        if len(textos) != meta["paginas"]:
            raise ValueError(f"{slug}: número de páginas divergente")
        md = SAIDA / f"{slug}.md"
        corpo = "\n".join(f"[[p.{i}]]\n{t}\n" for i, t in enumerate(textos, 1))
        gravar(md, cabecalho(meta) + corpo)
        meta["sha256_md"] = sha256(md)
        conferir(meta, meta)
        catalogo[slug] = meta
        ordenado = {s: catalogo[s] for s, _, _ in ALVOS if s in catalogo}
        gravar(CATALOGO, json.dumps({"documentos": ordenado}, ensure_ascii=False, indent=2) + "\n")
        print(f"OK {slug} ({len(textos)} pp., {meta['metodo']})", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apenas", nargs="+", choices=[a[0] for a in ALVOS])
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--force", action="store_true")
    modo.add_argument("--validar", action="store_true", help="Somente conferir o catálogo completo")
    args = parser.parse_args()
    if not args.validar:
        processar(args.force, args.apenas)
    if not args.apenas or args.validar:
        _, textos = validar_catalogo()
        print(f"Validados {len(textos)} documentos e {sum(map(len, textos.values()))} páginas.")
