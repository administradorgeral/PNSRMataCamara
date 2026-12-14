# AGENTS.md — contrato de trabalho do projeto

Projeto: **Diagnóstico Ambiental e Plano de Manejo do PNMSR** — Parque Natural
Municipal de São Roque "Mata da Câmara". Objetivo atual: tornar o acervo de
PDFs (`documentos_iniciais/`) 100% compreensível por IAs, sem erro de leitura,
via conversão fiel + memória de projeto obrigatória.

## LEIA PRIMEIRO — memória de projeto (obrigatória)

Qualquer IA (ou pessoa) que trabalhe aqui **deve** seguir o protocolo:

1. **Ao iniciar** uma sessão: leia `memoria/estado.json` (ponto exato de
   retomada) e, se faltar contexto, `memoria/registro.md` (histórico) e
   `memoria/decisoes.md` (decisões já fechadas — não reabra).
2. **Durante** o trabalho: ao concluir cada passo relevante, acrescente uma
   entrada (1–3 linhas) em `memoria/registro.md`. Histórico é *append-only*:
   nunca apagar ou reescrever entradas antigas.
3. **Ao pausar ou encerrar** o turno: atualize `memoria/estado.json` de forma
   que uma IA nova, lendo só esse arquivo, saiba o que fazer em seguida
   (`proxima_acao`) e quais `bloqueios` existem.
4. **Para voltar atrás**: use `registro.md` para reconstruir o contexto e
   `decisoes.md` para não refazer escolhas já encerradas. Atualize
   `estado.json` para o ponto de retomada.

Regras de higiene: `estado.json` é sempre JSON válido, curto (sem histórico —
histórico mora no `registro.md`); datas em ISO-8601; textos em pt-BR.

## Mapa do repositório

| Caminho | O que é | Regra |
|---|---|---|
| `documentos_iniciais/` | PDFs de origem (28 arquivos) | **Imutável** — nunca editar/apagar |
| `documentos_processados/` | Saída gerada: `markdown/`, `tabelas/`, `mapas/`, `placas/`, `catalogo.json`, `triagem.json` | Só regenerar via ferramentas; conteúdo verbatim |
| `ferramentas/` | `01_triagem.py` a `04_eixos.py` (acervo/eixos), `05_gis.py` (portal), `06_ponto.py` (dossiê por ponto), `07_fontes_externas.py` (manifesto + KMZ→GeoJSON), `08_citacoes.py` (checa citações das análises), `09_qa.py` (gera o pack D16 do portal), `10_indexar_externas.py` (Markdown/OCR por página das normas externas), `derivados_cartas.py` (renderiza os mapas norte-up publicados a partir dos PDFs derivados e confere origem/hash/metadata), `escudos_territoriais.py` (teste espacial exploratório, não normativo) | Editável; rodar com o `.venv` do projeto |
| `eixos/` | Eixos de conhecimento: `eixos.yaml` + `vinculos.yaml` + `normas.yaml` + `instrumentos.yaml` (mecanismos de proteção com FKs e dispositivo/página da fonte) + `entidades.yaml` + `contexto-territorial.yaml` + `lacunas.yaml`, `indice.json` (gerado), `analises/` | Fontes curadas; norma externa declara fonte; instrumentos têm FKs e dispositivo; contexto usa predicados fechados/FKs; lacunas com ciclo aberta→fechada; `indice.json` só via `04_eixos.py` |
| `publico/` | Portal de estudos e mapa. Entrada e `estudos/*.html` gerados pelo editorial estático. `mapa.html`, `app.js`, `qa.js`, `qa-ia.js`, `fontes/ver.html`, `navegacao.js` e estilos são manuais. | `05_gis.py` gera a cartografia; `09_qa.py` publica o pacote D16 e chama `portal_estudos.py`. Editar as análises em `eixos/analises/`, a apresentação em `eixos/portal.yaml` e os modelos em `ferramentas/modelos-portal/`. Versionar CSS/JS com `?v=`; carregar `qa-ia.js` depois de `qa.js`. Ver D20 e `docs/portal-gis.md`. |
| `.github/workflows/` | Deploy automático de `publico/` ao GitHub Pages | Não editar sem necessidade |
| `docs/` | Estudos e especificações (`formato-de-conversao.md`, `memoria-de-projeto.md`, `eixos-de-conhecimento.md`, `conhecimento-multidimensional.md`, `gama-conhecimento.md`, `pergunte-ao-mapa.md`, `fontes-externas.md`) | Manter atualizado ao mudar regras; D15 define a arquitetura do "Pergunte ao mapa" (determinístico + BM25 primeiro, LLM só opt-in via pack derivado `09_qa.py`) |
| `fontes_externas/` | Material externo trazido com procedência: legislação (LCs 39/40/41/65/66/102 de 2006-2020 vigentes; LC 125/2022 ANULADA com acórdão; Lei Estadual 11.579/2003 APA Itupararanga; PLs 03/04-2026 REJEITADOS + emendas + relatórios de votação; Código Florestal; Lei 11.428/2006 + mapa IBGE; CONAMA 303/428; Lei 9.866/1997 APM; Deliberação CONSEMA 16/2010), `pda-2019/` (estudo integral + mapas oficiais), `referenciais/` (Roteiros Metodológicos de plano de manejo SP 2022 e ICMBio 2018, MMA/GIZ UCs municipais, PM oficial da APA Itupararanga), estudos do PDM 2026, geodados (KMZ originais + GeoJSON, incl. APA Itupararanga) | **Nunca editar o conteúdo**; qualquer arquivo novo exige regenerar `MANIFESTO.json` (`07_fontes_externas.py`); normas externas citam-se pelo id em `eixos/normas.yaml`, leis rejeitadas/anuladas nunca são norma vigente; referenciais entram no caderno com tipo `referencial` |
| `memoria/` | `estado.json`, `registro.md`, `decisoes.md` | Protocolo acima é obrigatório |
| `.venv/` | Python 3.12 — pymupdf, pymupdf4llm, pdfplumber, pyyaml, pillow | Recriável: `python -m venv .venv` + `pip install ...` |

## Regras de fidelidade documental

1. `documentos_iniciais/` é a fonte da verdade; nada a modifica.
2. Conversão é **verbatim**: proibido resumir, corrigir, reordenar ou omitir
   conteúdo. Interpretação é tarefa da IA leitora, nunca do conversor.
3. Toda informação convertida conserva a página de origem via marcador
   `[[p.N]]` (ver `docs/formato-de-conversao.md`).
4. Mudanças no formato de saída passam por `docs/` (atualizar a especificação)
   e por uma entrada em `memoria/decisoes.md`.

## Comandos (Git Bash / Windows, a partir da raiz)

```bash
# triagem técnica dos PDFs
./.venv/Scripts/python.exe ferramentas/01_triagem.py

# conversão (ignora já convertidos; --force regenera; --apenas SUBSTR filtra)
./.venv/Scripts/python.exe ferramentas/02_converter.py [--force] [--apenas ...]

# validação de fidelidade
./.venv/Scripts/python.exe ferramentas/03_validar.py

# eixos de conhecimento: valida vínculos e regenera eixos/indice.json
./.venv/Scripts/python.exe ferramentas/04_eixos.py

# portal GIS: regenera publico/ (webp, georef GeoPDF, legendas, fontes)
./.venv/Scripts/python.exe ferramentas/05_gis.py

# renderiza as Cartas I, III, IV e VIII norte-up (após gerar PDFs derivados locais)
./.venv/Scripts/python.exe ferramentas/derivados_cartas.py

# indexação textual/OCR das normas externas para pesquisa por artigo/página (saída regenerável)
./.venv/Scripts/python.exe ferramentas/10_indexar_externas.py

# teste exploratório de escudos e percolação territorial
./.venv/Scripts/python.exe ferramentas/escudos_territoriais.py --testar

# pack do "Pergunte ao mapa" — rodar após 02/03/04/10 quando o acervo, eixos ou fontes externas mudarem
./.venv/Scripts/python.exe ferramentas/09_qa.py
```

## Julgamento por eixos de conhecimento

Para analisar/julgar conteúdo sob uma dimensão (jurídico-territorial, físico,
ambiental, social, gestão): leia `docs/eixos-de-conhecimento.md`, use as
`perguntas_de_julgamento` de `eixos/eixos.yaml` e o modelo
`eixos/analises/_MODELO.md`. Toda afirmação cita `[[p.N]]`; lacunas e conflitos
entre eixos são registrados explicitamente. Vínculos documento↔eixo mudam
somente editando `eixos/vinculos.yaml` (com justificativa) e validando com
`04_eixos.py`.

## IA no portal (D15, revista) — regras duras

1. **Nenhuma chave de API em arquivo algum do repositório** — o site é
   estático e público (GitHub Pages); chave embutida seria raspada. A chave
   é BYOK: o visitante cola a sua no portal e ela fica só em
   `localStorage["pnmsr-gemini-key"]` do aparelho dele. Commit é auditado
   com grep anti-vazamento.
2. A IA (`qa-ia.js`, `gemini-4-carbon` com fallback automático para `gemini-3.6-flash`, via `generateContent` com `thinkingBudget: 0` — bancada em `docs/pergunte-ao-mapa.md`) recebe
   SOMENTE o pacote do motor D16 (`QA.ultimoPacote`) com instrução fechada
   (responder só com os blocos, citar `[[p.N]]`, declarar `LACUNA:` sem
   evidência). Nunca ampliar a fonte sem rever a validação.
3. A saída é validada deterministicamente (`QAIA.validar`): resposta sem
   citação e citação fora do pacote ganham aviso visível. A validação é da
   máquina; a fonte citada prevalece. Erros da API (400/403/429, bloqueio)
   são avisos honestos, nunca crash.
