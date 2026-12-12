"""Gramática comum às referências externas da publicação e da conferência."""
import re


def padrao_pdf(nomes):
    # Os nomes podem conter acentos, parênteses, espaços e até espaço antes de .pdf.
    # Priorizar o nome completo evita que a referência consuma palavras da frase.
    arquivos = sorted((n for n in nomes if n.endswith(".pdf")), key=len, reverse=True)
    conhecidos = "|".join(map(re.escape, arquivos))
    return (
        r"(?<![\w-])(?:fontes_externas/[\w/-]+/)?"
        rf"(?P<pdf>{conhecidos}|[\w-]+\.pdf)"
        r"(?:,?[ \t]+pp?\.[ \t]*(?P<inicio>\d+)(?:[ \t]*[-–][ \t]*(?P<fim>\d+))?)?"
        r"(?=$|[\s,;).])"
    )


def validar_intervalo(m, total):
    primeira = int(m["inicio"] or 1)
    if not 1 <= primeira <= int(m["fim"] or primeira) <= total:
        raise ValueError(f"Página externa inválida: {m[0]}")
    return primeira


def pagina_do_link(destino, total):
    """Valida o fragmento do link Markdown de uma cópia local do PDF."""
    _, separador, fragmento = destino.partition("#")
    if not separador:
        return 1
    pagina = re.fullmatch(r"page=([0-9]+)", fragmento)
    if not pagina or not 1 <= int(pagina[1]) <= total:
        raise ValueError(f"Página externa inválida: {destino} ({total} p.)")
    return int(pagina[1])
