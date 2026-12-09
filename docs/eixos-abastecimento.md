# Abastecimento dos eixos — estudo e especificação

Versão: 1.0 — implementado em `eixos/normas.yaml` + validação em
`ferramentas/04_eixos.py` + vocabulário de relações em `eixos/analises/_MODELO.md`.

## O problema

`docs/eixos-de-conhecimento.md` definiu os eixos como lentes de julgamento e
`vinculos.yaml` como acervo multirrotulado. Faltava responder: **de onde cada
eixo bebe**. A resposta não é igual para todos — e é isso que torna o sistema
multidimensional em vez de uma leitura plana com etiquetas:

| Eixo | Abastecimento dominante | Evidência (caderno atual) |
|---|---|---|
| jurídico-territorial | **normas** (leis, decretos, zoneamento) | 11 normas apontam para ele |
| físico | **dados de campo** (mapas, análises) | 0 normas — nenhum dado físico vem de lei |
| ambiental | **inventários + normas de listas** (espécies ameaçadas) | 4 normas |
| social | **instrumentos e registros** (questionários, oficinas) | 1 norma (educação ambiental) |
| gestão | **normas + documentos-síntese** (SNUC, zoneamento) | 7 normas |

Perguntar "qual norma se aplica a este fato?" é impossível sem um caderno de
normas rastreável; perguntar "este eixo conflita com aquele?" é impossível sem
vocabulário comparável. As duas peças foram implementadas juntas.

## Corrente 1 — o acervo (já existente)

PDF → `02_converter.py` → `catalogo.json` + `markdown/` com `[[p.N]]` →
vínculos curados em `vinculos.yaml`. Nada muda aqui.

## Corrente 2 — o caderno de normas (`eixos/normas.yaml`)

Toda norma **citada pelo acervo**, com três propriedades não negociáveis:

1. **Citação rastreável**: cada norma registra `slug` + página (formato
   `[[p.N]]`) de onde o acervo a menciona. Nada entra sem citação.
2. **Eixos declarados**: quais eixos a norma abastece (o mesmo multirrótulo
   dos documentos, agora para normas).
3. **`base` obrigatória**: por que ela interessa a este acervo.

O `status` registra apenas o que o acervo atesta (`citada`); **vigência real
só é verificável fora do acervo** — o caderno nunca afirma vigência. Imprecisões
do próprio acervo viram `observacoes` falsificáveis, que são também a lista de
trabalho da corrente 3:

- o acervo cita "MMA, 2014" sem número (norma provável: Portaria MMA nº
  445/2014 — confirmar em fonte externa);
- a bibliografia convive com o Decreto 60.133/2014 enquanto o diagnóstico usa
  o Decreto 63.853/2018 — a relação não é esclarecida no acervo;
- a entrada do PDM 2005 está associada à Lei 2.499/1999 (confusão
  bibliográfica a esclarecer).

**Estado atual**: 16 normas (federal 5, estadual 3, municipal 8). Achado
estrutural: o acervo **não cita** o Código Florestal nem resoluções CONAMA
(verificação por varredura textual) — lacuna registrada, não suposição.

## Corrente 3 — fontes externas (mesma disciplina)

Normas reais que o acervo **não cita** (Código Florestal, CONAMA, a lei atual
do PDM) entram pelo mesmo rigor, sem citação inventada:

1. Obter o texto (URL ou arquivo guardado em `fontes_externas/`).
2. Registrar a norma no caderno com `fonte_externa: <referência>` em vez de
   `citacoes` — o validador aceita um ou outro, nunca nenhum dos dois.
3. Em análises, a norma externa é citada pelo id do caderno, nunca com
   `[[p.N]]` de documento do acervo.

Assim a IA distingue, em qualquer julgamento, o que vem do acervo (verificável
página a página) do que vem de fora (verificável na fonte externa).

## Relações entre eixos — vocabulário fechado

`_MODELO.md` passa a exigir a seção **Relações entre eixos** com quatro termos
(fechar o vocabulário é o que torna as relações comparáveis entre análises):

| Termo | Definição | Exemplo real (primeiro julgamento) |
|---|---|---|
| **harmonia** | eixos convergem e se reforçam | índices do ZUE (permeabilidade 70%, lote 1.000 m²) limitam impermeabilização justamente na borda mais pressionada |
| **complementaridade** | um eixo acrescenta fato/critério que o outro não tem | uso do solo (físico) + zoneamento (jurídico) = confronto ocupação real × permissivo |
| **tensão** | coexistem sem contradição formal, com custo de gestão | participação social pede normas de ZA; a LC 40/2006 vigente não as contém |
| **conflito** | divergência sobre o mesmo fato que exige decisão | permissivo residencial no ZUE × expansão residencial como principal pressão sobre a UC |

O validador (`04_eixos.py`) exige a seção e recusa item sem termo do
vocabulário — mérito continua sendo da IA; a máquina mantém a comparabilidade.

## O primeiro julgamento cruzado

`eixos/analises/juridico-territorial/entorno-ocupacao-e-conservacao.md`:
pergunta — *a ocupação do entorno direto é compatível com o permissivo
urbanístico e com a proteção da UC?* Resposta honesta: **sim com o permissivo
e, simultaneamente, principal pressão registrada** — as duas leituras só
coexistem quando os eixos são lidos em conjunto. 40 citações `[[p.N]]`
verificadas por ferramenta (linha a linha, contra `catalogo.json`).

## Procedimentos

**Norma nova citada no acervo**: varredura por padrões legais (`Lei`,
`Decreto`, `Portaria`, `CONAMA`, `Resolução` + os nomes próprios já citados,
como "SNUC") → curadoria → entrada no caderno com citação e eixos →
`04_eixos.py`. O padrão pega a maioria; norma citada sem o termo legal depende
de leitura — o grep é ponto de partida, não rede completa.

**Fonte externa**: obter texto → `fontes_externas/` → entrada com
`fonte_externa` → `04_eixos.py`.

**Análise nova**: copiar `_MODELO.md` → preencher com citações →
`04_eixos.py` (valida seções, vocabulário e integridade). Cheque de citações
linha a linha contra o catálogo (o usado no primeiro julgamento) será
ferramenta (`07_citacoes.py`) quando houver mais análises.

## Por que não abastecimento automático

Mesma razão da D8: atribuição automática produz vínculo errado com aparência
de certeza. A varredura **sugere**; o caderno registra; a máquina valida
integridade; o julgamento fica na IA, revisável por diff.

## Custos e limites declarados

- O caderno não atesta vigência, não substitui consulta a fonte oficial.
- `sinais`/padrões são pista de triagem; revisão humana fecha.
- Corrente 3 sem texto obtido ainda não sustenta citação de conteúdo — só a
  existência da lacuna.
