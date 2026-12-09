# Conhecimento multidimensional — estudo de tecnologia e modelo

Versão: 1.0 (2026-12-09). Decisão registrada: **D13** em `memoria/decisoes.md`.

## A pergunta

O caderno de normas cresceu (29 normas), os eixos recebem material de
correntes separadas e a pergunta do turno foi: **vale adotar outra tecnologia**
para que a IA faça comparações entre eixos, garanta entendimento e componha
conhecimento multi-eixo, multifacetado e multidimensional — mantendo a
particularidade de poder acrescentar/remover dados dos eixos?

O disparo concreto do caso real: **saber que o PNMSR está fora da APA
Itupararanga não basta** — o parque participa de sistemas que nenhum mapa
dele mostra (reserva da biosfera UNESCO, bioma Mata Atlântica, papel de
amortecimento atribuído pelo PDM, demanda social por estrutura verde). A
contenção espacial (`dentro/fora`) é um operador; o território pede mais.

## O modelo que já existia (e o que faltava)

| Camada | Arquivo | Status |
|---|---|---|
| Eixos de conhecimento | `eixos/eixos.yaml` + `vinculos.yaml` | D7/D8 — multi-rótulo, vínculo curado |
| Caderno de normas | `eixos/normas.yaml` | D11 — citação ou fonte_externa, status |
| Relações entre eixos | vocabulário fechado nas análises | D11 — harmonia/complementaridade/tensão/conflito |
| **Contexto territorial** | `eixos/contexto-territorial.yaml` | **NOVO** — relações tipadas além do mapa |
| **Lacunas do repositório** | `eixos/lacunas.yaml` | **NOVO** — o ciclo de abastecimento vira registro |
| Checagem de citações | `ferramentas/08_citacoes.py` | **NOVO** — formaliza o que era manual |

O que faltava não era um banco: era **um lugar para o contexto e para a
lacuna** — dois tipos de conhecimento que viviam soltos nas análises e na
memória. Agora são fontes curadas, validadas por `04_eixos.py` e mescladas no
`indice.json` (a mesma disciplina fonte→derivado do catálogo).

## Alternativas de tecnologia avaliadas

Critérios do projeto (D5/D7): leveza, precisão, simplicidade, robustez,
evolução — e o porte real: 28 documentos do acervo, 29 normas, 6 relações de
contexto, 10 lacunas.

| Alternativa | O que ganharia | Por que não (agora) |
|---|---|---|
| **Banco de grafos** (Neo4j/Property Graph) | travessia de relações em escala | infraestrutura nova para ~45 arestas; o "grafo" inteiro cabe num YAML legível; migração derruba a simplicidade (qualquer IA/CSV/YAML hoje) |
| **Banco vetorial + RAG** (embeddings dos documentos) | busca semântica difusa | recuperação por similaridade NÃO é julgamento: devolve trecho provável sem página confiável, o pior tipo de erro (D8); útil um dia como *sugestão* revisável, nunca como fonte |
| **SQLite local** | consultas SQL cruzadas | já suportado como **índice derivado** quando o porte pedir (ver gatilhos abaixo); como FONTE é passo atrás — perde o diff de git e a legibilidade humana |
| **Ontologia RDF/OWL** | inferência formal | custo de modelagem alto, vocabulário fechado simples já dá comparabilidade sem inferenciador; ninguém aqui edita Turtle à mão com segurança |
| **Agente + MCPs dinâmicos** | automação da curadoria | o vínculo curado é a garantia de precisão (D8); automação entra como sugestão em lote com justificativa, revisada por diff — a arquitetura já prevê isso |

## Decisão (D13)

**Manter a arquitetura de arquivos; o que muda é o modelo de conhecimento, não
a tecnologia.** Concretamente:

1. **Contexto territorial como fonte curada** (`contexto-territorial.yaml`):
   relações `sujeito → predicado → objeto` com **predicados em vocabulário
   fechado** (`contido-em, fora-de, adjacente-a, sobreposto-a, montante-de,
   jusante-de, integra-sistema, exerce-papel-de`), sempre com `base`,
   `evidencia` e `confianca` (alta/média/baixa). Fechado é o que torna
   comparável — o mesmo princípio das relações entre eixos (D11).
2. **Lacunas como fonte curada** (`lacunas.yaml`): cada lacuna com `origem`,
   `status` (aberta/fechada) e, no fechamento, a **evidência que a fechou**.
   Lacuna fechada nunca é apagada — o ciclo de abastecimento fica auditável.
3. **Checagem formal de citações** (`08_citacoes.py`): acervo com `[[p.N]]`
   verificado contra o markdown convertido; fontes externas com
   `arquivo.pdf, p.N` verificadas contra o PDF (página existe). Convencionado
   no `_MODELO.md`: colchetes só para o acervo.
4. **Tudo entra no `indice.json`**: por eixo → documentos + seções + normas +
   lacunas abertas; contexto global. É o "mapa de navegação" que uma IA lê
   primeiro.

### Gatilhos para revisitar a tecnologia (a decisão não é eterna, é condicional)

Reabrir D13 com D13b quando **qualquer** destes for verdade:
- acervo > 200 documentos ou normas > 150;
- relações curadas (eixos + contexto) > 500 manuais — sugestão assistida por IA em lote vira obrigação;
- consulta espacial interativa em produção (dossiê por ponto em escala) — aí entra **SQLite derivado** (`spatialite`), regenerável por ferramenta, nunca fonte da verdade;
- corpo textual tal que busca semântica com página citável compensar — aí embeddings como **triagem sugerida com justificativa**, revisada por diff (D8).

## Como a IA usa (procedimento de julgamento, atualizado)

1. Ler `indice.json`: eixos pertinentes → documentos/seções, normas,
   **lacunas abertas** do eixo, **relações de contexto**.
2. Antes de qualquer conclusão territorial: verificar o contexto —
   `dentro/fora` do mapa é só um operador; os demais (`integra-sistema`,
   `exerce-papel-de`…) previnem o erro de contenção (o caso APA).
3. Julgar com o `_MODELO.md`, citando acervo com `[[p.N]]` e externos com
   `arquivo.pdf, p.N`; registrar relações com o vocabulário fechado.
4. Fechar o ciclo: lacuna nova → `lacunas.yaml`; contexto novo →
   `contexto-territorial.yaml`; passo dado → `memoria/registro.md`.

## Evidência do caso que motivou o modelo

O teste espacial (09/12/2026, malha ~5 m, reprodutível) deu: **0 de 6.542
pontos** do perímetro do parque dentro da APA — e as seis relações de contexto
mostram que o parque não está "só" fora da APA: integra a RBCV (UNESCO), o
bioma Mata Atlântica (regime federal por bioma), recebe papel de amortecimento
do planejamento municipal (resposta oficial do PDM, `consolidacao-da-proposta.pdf, p.48`) e é âncora da estrutura verde demandada pela população
(`relatorio-de-demandas.pdf, p.2`; `ata-audiencia-centro.pdf, p.4`). Uma leitura
apenas geométrica devolveria "não está na APA" e pararia aí — a leitura
multidimensional devolve o território.
