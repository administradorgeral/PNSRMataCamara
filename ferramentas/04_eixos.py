# -*- coding: utf-8 -*-
"""Valida eixos e vínculos e gera eixos/indice.json (visão mesclada).

Fontes: eixos/eixos.yaml + eixos/vinculos.yaml + eixos/normas.yaml +
documentos_processados/catalogo.json
Checagens:
  - ids de eixo únicos e não vazios
  - todo slug em vínculos existe no catálogo
  - todo eixo citado em vínculos está definido
  - seções: de<=ate, dentro do nº de páginas do documento, eixo definido
  - nenhum slug vinculado duas vezes ao mesmo eixo
  - normas: id único, tipo/esfera válidos, assunto e base obrigatórios, eixo
    definido, citação com slug existente e página dentro do documento
  - entidades: id único, tipo do vocabulário fechado, nome/base/evidência
  - contexto: id único, predicado do vocabulário fechado, sujeito/objeto como
    FKs de entidades.yaml (exceção: `exerce-papel-de` com objeto `papel:`),
    base/evidência e confiança obrigatórias, eixo definido
  - lacunas: id único, eixo definido, status válido; fechada exige data e
    evidência de fechamento
Saída: eixos/indice.json (por eixo -> docs/seções/normas/lacunas; por doc ->
eixos; normas; contexto; lacunas; pendentes)
Exit 1 em erro de integridade.
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

from externas import validar_catalogo, validar_instrumentos
import yaml

RAIZ = Path(__file__).resolve().parent.parent
EIXOS_YAML = RAIZ / "eixos" / "eixos.yaml"
VINCULOS_YAML = RAIZ / "eixos" / "vinculos.yaml"
NORMAS_YAML = RAIZ / "eixos" / "normas.yaml"
ENTIDADES_YAML = RAIZ / "eixos" / "entidades.yaml"
INSTRUMENTOS_YAML = RAIZ / "eixos" / "instrumentos.yaml"
CONTEXTO_YAML = RAIZ / "eixos" / "contexto-territorial.yaml"
LACUNAS_YAML = RAIZ / "eixos" / "lacunas.yaml"
CATALOGO = RAIZ / "documentos_processados" / "catalogo.json"
TIPOS_NORMA = {"constituicao", "lei", "decreto", "portaria", "resolucao", "plano", "lista", "projeto-de-lei", "decisao-judicial", "deliberacao", "referencial", "instrucao-normativa"}
ESFERAS = {"federal", "estadual", "municipal"}
PREDICADOS_CONTEXTO = {"contido-em", "fora-de", "adjacente-a", "sobreposto-a", "montante-de", "jusante-de", "integra-sistema", "exerce-papel-de", "significa-para"}
TIPOS_ENTIDADE = {"unidade-conservacao", "area-protegida-estadual", "area-especial-ambiental", "bacia-hidrografica", "curso-dagua", "sistema-hidrico", "territorio-municipal", "bioma", "reserva-biosfera", "macrozona", "sistema-verde-proposto"}
TIPOS_MECANISMO = {"protecao-direta", "zona-restritiva", "compensacao-area-verde", "licenciamento-previo", "incentivo-economico", "aquisicao-fundiaria"}
APLICABILIDADES = {"vigente-sem-nova-lei", "depende-ato-executivo", "depende-decreto-especifico", "depende-lei-especifica-perimetro", "depende-regulamentacao"}
PREFIJO_PAPEL = "papel:"
CONFIANCAS = {"alta", "media", "baixa"}
STATUS_LACUNA = {"aberta", "fechada"}
DESFECHOS = ("respondida", "parcial", "limite", "excluida")
SECOES_OBRIGATORIAS = [
    "## Achados",
    "## Relações entre eixos",
    "## Lacunas do acervo",
    "## Qualidade da evidência",
    "## Conclusão",
]
TERMOS_RELACAO = {"harmonia", "complementaridade", "tensão", "conflito"}


def validar_analises(erros):
    """Valida as análises em eixos/analises/ contra o modelo (leve: estrutura,
    não mérito). Arquivos iniciados com '_' e pastas '_*' são fora de escopo."""
    raiz = RAIZ / "eixos" / "analises"
    if not raiz.exists():
        return 0
    n = 0
    for md in sorted(raiz.rglob("*.md")):
        partes = md.relative_to(raiz).parts
        if any(p.startswith("_") for p in partes):
            continue
        n += 1
        rel = "/".join(partes)
        texto = md.read_text(encoding="utf-8")
        for secao in SECOES_OBRIGATORIAS:
            if secao not in texto:
                erros.append(f"análise {rel}: seção ausente: {secao}")
        m = re.search(r"## Relações entre eixos\s*\n(.*?)(?=\n## |\Z)", texto, re.S)
        if m:
            itens = [ln for ln in m.group(1).splitlines() if ln.strip().startswith("-")]
            if not itens:
                erros.append(f"análise {rel}: 'Relações entre eixos' sem item (use '- nenhuma identificada' se for o caso)")
            for ln in itens:
                if not any(t in ln for t in TERMOS_RELACAO):
                    erros.append(f"análise {rel}: relação sem termo do vocabulário fechado: {ln.strip()[:70]}")
    return n
INDICE = RAIZ / "eixos" / "indice.json"


def main():
    erros = []
    eixos = yaml.safe_load(EIXOS_YAML.read_text(encoding="utf-8"))
    vinculos = yaml.safe_load(VINCULOS_YAML.read_text(encoding="utf-8"))
    catalogo = json.loads(CATALOGO.read_text(encoding="utf-8"))["documentos"]

    ids_eixos = [e["id"] for e in eixos.get("eixos", [])]
    if len(ids_eixos) != len(set(ids_eixos)):
        erros.append("ids de eixo duplicados em eixos.yaml")
    set_eixos = set(ids_eixos)

    docs_vinculos = vinculos.get("documentos", {}) or {}
    por_eixo = {e: {"documentos": [], "secoes": []} for e in ids_eixos}
    por_doc = {}

    for slug, v in docs_vinculos.items():
        if slug not in catalogo:
            erros.append(f"vínculo de slug inexistente no catálogo: {slug}")
            continue
        paginas = catalogo[slug].get("paginas", 0)
        lista = v.get("eixos") or []
        if len(lista) != len(set(lista)):
            erros.append(f"{slug}: eixo repetido no vínculo")
        if not lista:
            erros.append(f"{slug}: vínculo sem eixos (remova ou preencha)")
        for e in lista:
            if e not in set_eixos:
                erros.append(f"{slug}: eixo não definido em eixos.yaml: {e}")
                continue
            por_eixo[e]["documentos"].append(slug)
        por_doc[slug] = sorted(lista)
        if not str(v.get("base", "")).strip():
            erros.append(f"{slug}: vínculo sem 'base' (justificativa obrigatória)")
        for s in v.get("secoes") or []:
            e = s.get("eixo")
            de, ate = s.get("de"), s.get("ate")
            if e not in set_eixos:
                erros.append(f"{slug}: seção com eixo não definido: {e}")
            elif e not in lista:
                erros.append(f"{slug}: seção de eixo {e} não listado no vínculo do documento")
            if not (isinstance(de, int) and isinstance(ate, int) and 1 <= de <= ate <= paginas):
                erros.append(f"{slug}: seção inválida (de={de}, ate={ate}, paginas={paginas})")
                continue
            por_eixo.setdefault(e, {"documentos": [], "secoes": []})["secoes"].append(
                {"documento": slug, "de": de, "ate": ate, "nota": s.get("nota", "")}
            )

    # normas.yaml — caderno de normas citadas no acervo (abastecimento dos eixos)
    norm_por_eixo = {e: [] for e in ids_eixos}
    normas = []
    if not NORMAS_YAML.exists():
        erros.append("eixos/normas.yaml ausente (o caderno de normas é parte do sistema)")
    else:
        normas_yaml = yaml.safe_load(NORMAS_YAML.read_text(encoding="utf-8"))
        normas = normas_yaml.get("normas", []) or []
        ids_normas = [n.get("id", "") for n in normas]
        if len(ids_normas) != len(set(ids_normas)):
            erros.append("ids de norma duplicados em normas.yaml")
        for n in normas:
            nid = str(n.get("id", "")).strip() or "(sem id)"
            if not str(n.get("id", "")).strip():
                erros.append("norma sem id")
                continue
            if n.get("tipo") not in TIPOS_NORMA:
                erros.append(f"norma {nid}: tipo inválido: {n.get('tipo')}")
            if "uso" in n and n["uso"] not in {"historico", "referencial"}:
                erros.append(f"norma {nid}: uso desconhecido: {n['uso']}")
            if n.get("esfera") not in ESFERAS:
                erros.append(f"norma {nid}: esfera inválida: {n.get('esfera')}")
            if not str(n.get("assunto", "")).strip():
                erros.append(f"norma {nid}: sem assunto")
            if not str(n.get("base", "")).strip():
                erros.append(f"norma {nid}: sem 'base' (justificativa obrigatória)")
            eixos_norma = n.get("eixos") or []
            if not eixos_norma:
                erros.append(f"norma {nid}: sem eixos (remova ou preencha)")
            for e in eixos_norma:
                if e not in set_eixos:
                    erros.append(f"norma {nid}: eixo não definido em eixos.yaml: {e}")
                else:
                    norm_por_eixo[e].append(n.get("id"))
            citacoes = n.get("citacoes") or []
            fonte_externa = str(n.get("fonte_externa", "")).strip()
            if not citacoes and not fonte_externa:
                erros.append(f"norma {nid}: sem citações nem 'fonte_externa' (toda norma vem do acervo citada ou de fonte externa declarada)")
            for c in citacoes:
                slug = c.get("slug")
                p = c.get("p")
                if slug not in catalogo:
                    erros.append(f"norma {nid}: citação com slug inexistente no catálogo: {slug}")
                    continue
                paginas = catalogo[slug].get("paginas", 0)
                if not (isinstance(p, int) and 1 <= p <= paginas):
                    erros.append(f"norma {nid}: página inválida em {slug}: p={p} (paginas={paginas})")

    # entidades.yaml — tabela canônica de entidades territoriais (chaves primárias)
    ids_entidades = set()
    entidades = []
    if not ENTIDADES_YAML.exists():
        erros.append("eixos/entidades.yaml ausente (o contexto-territorial referencia ids desta tabela)")
    else:
        ent_yaml = yaml.safe_load(ENTIDADES_YAML.read_text(encoding="utf-8")) or {}
        entidades = ent_yaml.get("entidades", []) or []
        ids_lista = [e.get("id", "") for e in entidades]
        if len(ids_lista) != len(set(ids_lista)):
            erros.append("ids de entidade duplicados em entidades.yaml")
        ids_entidades = set(ids_lista)
        for e in entidades:
            eid = str(e.get("id", "")).strip() or "(sem id)"
            if not str(e.get("id", "")).strip():
                erros.append("entidade sem id")
                continue
            if e.get("tipo") not in TIPOS_ENTIDADE:
                erros.append(f"entidade {eid}: tipo inválido: {e.get('tipo')} (vocabulário fechado)")
            if not str(e.get("nome", "")).strip():
                erros.append(f"entidade {eid}: sem nome")
            if not str(e.get("base", "")).strip():
                erros.append(f"entidade {eid}: sem 'base' (justificativa obrigatória)")
            if not str(e.get("evidencia", "")).strip():
                erros.append(f"entidade {eid}: sem 'evidencia'")

    # contexto-territorial.yaml — relações de contexto (o que não está no mapa)
    # Modelo relacional: sujeito e objeto são FKs para entidades.yaml; exceção
    # única é `exerce-papel-de` com objeto `papel:<texto>` (papel não é entidade).
    contexto = []
    if CONTEXTO_YAML.exists():
        ctx_yaml = yaml.safe_load(CONTEXTO_YAML.read_text(encoding="utf-8")) or {}
        relacoes = ctx_yaml.get("relacoes", []) or []
        ids_ctx = [r.get("id", "") for r in relacoes]
        if len(ids_ctx) != len(set(ids_ctx)):
            erros.append("ids de relação duplicados em contexto-territorial.yaml")
        for r in relacoes:
            rid = str(r.get("id", "")).strip() or "(sem id)"
            if r.get("predicado") not in PREDICADOS_CONTEXTO:
                erros.append(f"contexto {rid}: predicado inválido: {r.get('predicado')} (vocabulário fechado)")
            if not str(r.get("sujeito", "")).strip() or not str(r.get("objeto", "")).strip():
                erros.append(f"contexto {rid}: sujeito e objeto obrigatórios")
                continue
            if r.get("sujeito") not in ids_entidades:
                erros.append(f"contexto {rid}: sujeito não é id de entidade (entidades.yaml): {r.get('sujeito')}")
            obj = r.get("objeto")
            if r.get("predicado") == "exerce-papel-de":
                if not str(obj).startswith(PREFIJO_PAPEL):
                    erros.append(f"contexto {rid}: 'exerce-papel-de' exige objeto 'papel:<texto>', recebeu: {obj}")
            elif obj not in ids_entidades:
                erros.append(f"contexto {rid}: objeto não é id de entidade (entidades.yaml): {obj}")
            if not str(r.get("base", "")).strip():
                erros.append(f"contexto {rid}: sem 'base' (justificativa obrigatória)")
            if not str(r.get("evidencia", "")).strip():
                erros.append(f"contexto {rid}: sem 'evidencia'")
            if r.get("confianca") not in CONFIANCAS:
                erros.append(f"contexto {rid}: confianca inválida: {r.get('confianca')} (alta|media|baixa)")
            for e in r.get("eixos") or []:
                if e not in set_eixos:
                    erros.append(f"contexto {rid}: eixo não definido: {e}")
        contexto = relacoes

    # lacunas.yaml — registro de lacunas do repositório
    lacunas = []
    if LACUNAS_YAML.exists():
        lac_yaml = yaml.safe_load(LACUNAS_YAML.read_text(encoding="utf-8")) or {}
        lacunas = lac_yaml.get("lacunas", []) or []
        ids_lac = [l.get("id", "") for l in lacunas]
        if len(ids_lac) != len(set(ids_lac)):
            erros.append("ids duplicados em lacunas.yaml")
        for l in lacunas:
            lid = str(l.get("id", "")).strip() or "(sem id)"
            if not str(l.get("descricao", "")).strip():
                erros.append(f"lacuna {lid}: sem descrição")
            if not str(l.get("origem", "")).strip():
                erros.append(f"lacuna {lid}: sem 'origem' (onde foi identificada)")
            if l.get("status") not in STATUS_LACUNA:
                erros.append(f"lacuna {lid}: status inválido: {l.get('status')} (aberta|fechada)")
            if l.get("status") == "fechada" and (l.get("desfecho") not in DESFECHOS or not str(l.get("sintese") or "").strip()):
                erros.append(f"lacuna {lid}: conferir desfecho e síntese")
            if l.get("status") == "aberta" and l.get("desfecho"):
                erros.append(f"lacuna {lid}: aberta com desfecho")
            if l.get("status") == "fechada" and (not l.get("fechada_em") or not str(l.get("fechada_com", "")).strip()):
                erros.append(f"lacuna {lid}: fechada sem 'fechada_em'/'fechada_com' (evidência obrigatória)")
            for e in (l.get("eixo") if isinstance(l.get("eixo"), list) else [l.get("eixo")]):
                if e not in set_eixos:
                    erros.append(f"lacuna {lid}: eixo não definido: {e}")

    # instrumentos.yaml — matriz canônica de instrumentos de proteção (FKs para normas e entidades)
    instrumentos = []
    ids_normas_set = {n.get("id", "") for n in normas}
    if INSTRUMENTOS_YAML.exists():
        inst_yaml = yaml.safe_load(INSTRUMENTOS_YAML.read_text(encoding="utf-8")) or {}
        instrumentos = inst_yaml.get("instrumentos", []) or []
        ids_inst = [it.get("id", "") for it in instrumentos]
        if len(ids_inst) != len(set(ids_inst)):
            erros.append("ids duplicados em instrumentos.yaml")
        for it in instrumentos:
            iid = str(it.get("id", "")).strip() or "(sem id)"
            if not str(it.get("id", "")).strip():
                erros.append("instrumento sem id")
                continue
            if it.get("norma_id") not in ids_normas_set:
                erros.append(f"instrumento {iid}: norma_id inexistente em normas.yaml: {it.get('norma_id')}")
            if it.get("tipo_mecanismo") not in TIPOS_MECANISMO:
                erros.append(f"instrumento {iid}: tipo_mecanismo inválido: {it.get('tipo_mecanismo')}")
            if it.get("aplicabilidade_imediata") not in APLICABILIDADES:
                erros.append(f"instrumento {iid}: aplicabilidade_imediata inválida: {it.get('aplicabilidade_imediata')}")
            if not str(it.get("artigos", "")).strip() or not str(it.get("efeito_pratico", "")).strip():
                erros.append(f"instrumento {iid}: artigos e efeito_pratico são obrigatórios")
            if not str(it.get("fonte_externa", "")).strip():
                erros.append(f"instrumento {iid}: fonte_externa é obrigatória para auditar o dispositivo")
            if not it.get("termos") or not all(isinstance(t, str) and t.strip() for t in it["termos"]):
                erros.append(f"instrumento {iid}: termos de busca obrigatórios")
            if not (it.get("eixos") or []):
                erros.append(f"instrumento {iid}: sem eixos")
            for e in it.get("eixos") or []:
                if e not in set_eixos:
                    erros.append(f"instrumento {iid}: eixo não definido: {e}")
            for ent_id in it.get("entidades_alcancadas") or []:
                if ent_id not in ids_entidades:
                    erros.append(f"instrumento {iid}: entidade inexistente em entidades.yaml: {ent_id}")

    if not instrumentos:
        erros.append("Matriz de instrumentos ausente ou vazia")
    if not erros:
        try:
            _, textos = validar_catalogo()
            validar_instrumentos(instrumentos, normas, textos)
        except (OSError, KeyError, ValueError) as exc:
            erros.append(f"Evidência de instrumento inválida ({exc}). Conferir índice externo com 10_indexar_externas.py")
    n_analises = validar_analises(erros)

    pendentes = sorted(s for s in catalogo if s not in por_doc)
    eixos_vazios = sorted(e for e, d in por_eixo.items() if not d["documentos"])

    if erros:
        print("ERROS de integridade:")
        for e in erros:
            print(f"  - {e}")
        sys.exit(1)

    def eixos_da(l):
        v = l.get("eixo")
        return v if isinstance(v, list) else ([v] if v else [])

    lacunas_abertas = [l for l in lacunas if l.get("status") == "aberta"]
    indice = {
        "gerado_em": date.today().isoformat(),
        "fontes": [
            "eixos/eixos.yaml",
            "eixos/vinculos.yaml",
            "eixos/normas.yaml",
            "eixos/entidades.yaml",
            "eixos/instrumentos.yaml",
            "eixos/contexto-territorial.yaml",
            "eixos/lacunas.yaml",
            "documentos_processados/catalogo.json",
        ],
        "entidades": [
            {"id": e.get("id"), "tipo": e.get("tipo"), "nome": e.get("nome")}
            for e in sorted(entidades, key=lambda x: x.get("id", ""))
        ],
        "eixos": {
            e["id"]: {
                "nome": e["nome"],
                "documentos": sorted(por_eixo[e["id"]]["documentos"]),
                "secoes": por_eixo[e["id"]]["secoes"],
                "normas": norm_por_eixo[e["id"]],
                "instrumentos": sorted(it["id"] for it in instrumentos if e["id"] in it["eixos"]),
                "lacunas_abertas": sorted(
                    l["id"] for l in lacunas_abertas if e["id"] in eixos_da(l)
                ),
            }
            for e in eixos["eixos"]
        },
        "normas": [
            {
                "id": n.get("id"),
                "tipo": n.get("tipo"),
                **({"uso": n["uso"]} if "uso" in n else {}),
                "esfera": n.get("esfera"),
                "data": n.get("data"),
                "assunto": n.get("assunto"),
                "citacoes": n.get("citacoes"),
                "eixos": n.get("eixos"),
            }
            for n in sorted(normas, key=lambda x: x.get("id", ""))
        ],
        "instrumentos": sorted(instrumentos, key=lambda x: x["id"]),
        "documentos": por_doc,
        "contexto": [
            {
                "id": r.get("id"),
                "sujeito": r.get("sujeito"),
                "predicado": r.get("predicado"),
                "objeto": r.get("objeto"),
                "eixos": r.get("eixos"),
                "confianca": r.get("confianca"),
            }
            for r in sorted(contexto, key=lambda x: x.get("id", ""))
        ],
        "lacunas": {
            "abertas": sorted(l["id"] for l in lacunas_abertas),
            "desfechos": {d: sorted(l["id"] for l in lacunas if l.get("desfecho") == d) for d in DESFECHOS},
            "fechadas": sorted(l["id"] for l in lacunas if l.get("status") == "fechada"),
        },
        "pendentes": pendentes,
        "eixos_vazios": eixos_vazios,
    }
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"eixos: {len(ids_eixos)} | documentos vinculados: {len(por_doc)}/{len(catalogo)} | pendentes: {len(pendentes)}")
    por_esfera = {"federal": 0, "estadual": 0, "municipal": 0}
    for n in normas:
        if n.get("esfera") in por_esfera:
            por_esfera[n["esfera"]] += 1
    print(f"normas citadas no acervo: {len(normas)} (federal {por_esfera['federal']}, estadual {por_esfera['estadual']}, municipal {por_esfera['municipal']}) | análises: {n_analises}")
    for e in ids_eixos:
        n_docs = len(por_eixo[e]["documentos"])
        n_sec = len(por_eixo[e]["secoes"])
        n_norm = len(norm_por_eixo[e])
        n_lac = sum(1 for l in lacunas_abertas if e in eixos_da(l))
        print(f"  {e:<22} docs={n_docs:>2} secoes={n_sec:>2} normas={n_norm:>2} lacunas_abertas={n_lac}")
    print(f"contexto territorial: {len(contexto)} relações (FKs em {len(entidades)} entidades) | instrumentos: {len(instrumentos)} | lacunas: {len(lacunas_abertas)} abertas, {len(lacunas) - len(lacunas_abertas)} fechadas")
    if pendentes:
        print("pendentes (sem vínculo):")
        for p in pendentes:
            print(f"  - {p}")
    if eixos_vazios:
        print("eixos sem documentos (lacuna, não erro):", ", ".join(eixos_vazios))
    print(f"índice: {INDICE}")


if __name__ == "__main__":
    main()
