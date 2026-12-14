# Eixos de conhecimento — estudo e especificação

Versão: 1.1 — 2026-12-09: modelo relacional (D14) — `entidades.yaml` como tabela
canônica de entidades territoriais (chaves primárias) e
`contexto-territorial.yaml` v2 com sujeito/objeto como chaves estrangeiras
validadas por `04_eixos.py`; predicado `significa-para` (reciprocidade
territorial). Implementado em `eixos/` com validação em `ferramentas/04_eixos.py`.

## O problema

A conversão fiel (ver `formato-de-conversao.md`) garante que a IA *leia sem
erro*; não garante que ela *julgue com rigor*. Julgar exige enxergar o mesmo
fato por dimensões independentes — o mesmo mapa de uso do solo é, ao mesmo
tempo, um dado físico (cobertura), jurídico (restrições) e de gestão
(zoneamento). Sem eixos explícitos, a IA mistura as dimensões em uma leitura
única e plana, perde conflitos entre elas e não sabe quando o acervo **não**
cobre uma dimensão.

## Conceito

Um **eixo** é uma lente de análise ortogonal às demais, com escopo declarado e
perguntas de julgamento padronizadas. O acervo fica **multirrotulado**: um
documento pode pertencer a vários eixos; um eixo pode ter zero documentos
(vazio = lacuna detectável, não erro). Refinamento opcional por **seções**
(intervalos de páginas), para documentos-síntese que atravessam todos os eixos
(como o Relatório Técnico).

Propriedades exigidas (e como o desenho as cumpre):

| Requisito | Mecanismo |
|---|---|
| Leveza | 2 arquivos YAML pequenos + 1 JSON gerado; sem banco, sem serviço |
| Precisão | vínculo sempre com `base` (justificativa) e, quando couber, `secoes` por página |
| Simplicidade | qualquer IA/humano edita YAML à mão; um comando valida tudo |
| Robustez | integridade referencial validada (slug inexistente, eixo órfão, página fora do range); nada silencioso |
| Evolução | eixos e vínculos são acrescentados/removidos por procedimento documentado, nunca por edição implícita |

## Arquivos

```
eixos/
  eixos.yaml                 FONTE — definição dos eixos (id, escopo, perguntas, sinais)
  vinculos.yaml              FONTE — documento(s) ↔ eixo(s), com justificativa e seções
  normas.yaml                FONTE — caderno de normas (citação no acervo ou fonte_externa; D11)
  entidades.yaml             FONTE — tabela canônica de entidades territoriais, chave primária id, tipo fechado (D14)
  contexto-territorial.yaml  FONTE — relações de contexto além do mapa, predicados fechados, FKs para entidades.yaml (D13/D14)
  lacunas.yaml               FONTE — registro de lacunas, com ciclo aberta→fechada evidenciado (D13)
  indice.json                GERADO — visão mesclada: por eixo → docs/seções/normas/lacunas; entidades; contexto; pendentes
  analises/                  julgamentos escritos pela IA (1 md por eixo×escopo), a partir de _MODELO.md
```

Separação estrita entre **fonte** (YAML, editado por pessoas/IA com critério) e
**derivado** (`indice.json`, sempre regenerável — igual a `catalogo.json`). O
`catalogo.json` permanece puro (fatos de extração); eixos são camada separada,
mescladas só no `indice.json`. Decisão D7. Contexto e lacunas: D13 (estudo em
`docs/conhecimento-multidimensional.md`).

## Como a IA julga

1. Escolher o eixo (ou eixos) pertinentes à pergunta.
2. Ler em `eixos.yaml` as `perguntas_de_julgamento` do eixo.
3. Percorrer os documentos do eixo (via `indice.json`, abrindo o `markdown/`
   do documento e as seções indicadas).
4. Produzir `eixos/analises/<eixo>/<escopo>.md` com o modelo `_MODELO.md`:
   achados **com citação `[[p.N]]`** (acervo) ou `arquivo.pdf, p.N` (fonte
   externa — os colchetes são reservados ao acervo; o `08_citacoes.py` checa
   ambos), lacunas (o que o acervo não responde), relações entre eixos com o
   vocabulário fechado e qualidade da evidência.
5. Verificar o **contexto territorial** antes de conclusões sobre o território:
   contenção (`dentro/fora`) é só um operador — ver
   `contexto-territorial.yaml` (o caso APA Itupararanga mostra por quê).
6. Fechar o ciclo: lacuna nova/fechada → `lacunas.yaml`; contexto novo →
   `contexto-territorial.yaml`; passo dado → `memoria/registro.md`.

Os conflitos entre eixos são o produto mais valioso do sistema: são eles que
uma leitura plana não enxerga (ex.: uso do solo consolidado no entorno vs.
APP legal vs. zona de amortecimento).

## Procedimentos de evolução

**Criar eixo**: acrescentar bloco em `eixos.yaml` → rodar `04_eixos.py`
(reportará `ok` com o eixo vazio) → vincular documentos relevantes em
`vinculos.yaml` com justificativa → rodar `04_eixos.py` de novo.

**Remover eixo**: apagar o bloco em `eixos.yaml` → rodar `04_eixos.py`
(reportará vínculos órfãos) → remover os vínculos em `vinculos.yaml` → mover
análises do eixo para `eixos/analises/_arquivados/` (nada é apagado) → rodar
`04_eixos.py` até `ok`.

**Vincular/desvincular documento**: editar `vinculos.yaml` (sempre com
`base`) → rodar `04_eixos.py`.

**Novo documento no acervo**: soltar o PDF em `documentos_iniciais/` → rodar
`02_converter.py` → `03_validar.py` → `04_eixos.py` listará o slug como
**pendente** (sem vínculo) → curar vínculo(s) → rodar `04_eixos.py`.

## Por que não classificação automática

Palavras-chave (`sinais`) existem apenas como *pista de triagem* para a IA,
não como classificador: atribuição automática por palavras-chave produz
vínculo errado com aparência de certeza — o pior tipo de erro. O vínculo é
curado e **justificado**; a máquina valida integridade, nunca decidirá o
mérito. Se o acervo crescer a centenas de documentos, o caminho é IA
sugerindo vínculo em lote com justificativa, sempre revisável por dif em git —
a arquitetura já suporta isso sem mudança de formato.

### Direito de participação

O caderno de normas aceita o tipo `constituicao` para a Constituição de 1988. Ao registrar um instrumento de participação, apontar a regra de competência, a fonte e o alcance da medida. Conferir nomeações e recomendações separadamente da lei que criou o conselho.

## Encerramento das questões

A versão 2 de `eixos/lacunas.yaml` mantém o ciclo aberta → fechada e separa o encerramento do trabalho do grau de resposta. Para fechar, registrar data, evidência, `sintese` e `desfecho`. Usar `respondida` para uma conclusão na pergunta registrada, `parcial` quando parte da pergunta ficou sem resposta, `limite` quando as fontes não permitem estimar e `excluida` para uma comparação retirada do escopo, sempre justificando. Em eventual reavaliação preservar o encerramento anterior no histórico. Os critérios anteriores e diligências históricas não são tarefas atuais. O índice lista os quatro grupos e o balanço público é gerado da mesma fonte. A consulta continua apresentando as limitações mesmo com zero tarefas abertas.

## D26 · Instrumentos de proteção

`instrumentos.yaml` versão 2 liga mecanismos a normas, eixos, entidades de interesse e termos de pesquisa. `entidades_alcancadas` orienta a pesquisa e não declara incidência por ponto. `aplicabilidade_imediata` descreve condições gerais, inclusive eventual dependência de ato, lei de perímetro ou regulamento. Cada evidência requer `pagina_pdf` física e `trecho` localizável. A página de continuação pode declarar `continuacao_artigo`, conferida contra o último início de artigo da folha anterior. Uma referência complementar pode indicar outra `fonte_externa`. A URL sem paginação conserva artigos e uma lista vazia de evidências. Fontes de apoio do art. 279 são conferidas por assinatura e página e apenas referenciadas no portal. O índice agrupa os instrumentos por eixo e preserva a matriz para consulta por entidade, mecanismo ou dispositivo. Executar o índice externo antes de 04. Ver [consulta e testes](pergunte-ao-mapa.md).
