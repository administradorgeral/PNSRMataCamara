# Gama de conhecimento do plano de manejo — o que existe, o que falta, como se conecta

Versão 1.1 de 2026-12-13. Consultar os desfechos atualizados em [lacunas.yaml](../eixos/lacunas.yaml). Companheiro de `eixos-de-conhecimento.md` (eixos) e
`conhecimento-multidimensional.md` (modelo relacional). Este documento organiza
a **gama completa** de dados que um plano de manejo exige — para que a IA (e
qualquer humano) saiba o que o repositório já tem, o que ainda falta (e em qual
lacuna isso está registrado) e como cada peça se conecta.

## O problema

Um plano de manejo não é um documento: é um julgamento territorial que exige
gama completa — física, biológica, social, jurídica, de gestão e de contexto.
A conversão fiel garante que a IA *leia* o acervo; os eixos garantem que ela
*julgue por dimensões*; o modelo relacional (D14) garante que ela *saiba onde
cada entidade está e como as relações a atravessam*. O que faltava era o mapa
da gama: uma IA pode ter 28 documentos íntegros e ainda não saber que clima,
visitação em série e referenciais oficiais são classes inteiras ausentes — nem
que a ausência é mensurável.

## A gama completa, classe a classe

Cada classe traz: o que o acervo já cobre (com citação), e a lacuna registrada
em `eixos/lacunas.yaml` quando há buraco.

| Classe | O que o acervo já tem | Lacuna |
|---|---|---|
| **Clima** | Köppen Cfb, normal climatológica, pluviometria UGRHI 10 de 2016, período chuvoso out–mar vs estiagem abr–set — [[p.29]]-[[p.33]] | lac-11 parcial. CIIAGRO 112, 5.141 dias observados. Sem tendência local demonstrada. Ver [método](fontes-externas.md) |
| **Hidrografia** | Córrego Boa Vista (curso principal), tributário do Aracaí; microbacia de 209,95 ha (102,05 ha no parque); 16 nascentes a campo; 6,98 km de drenagem; APP de 36,29 ha; já abasteceu a cidade — [[p.37]]-[[p.38]] | fechada — lac-09; subsídio: comparação 6,98 km × 5,37 km do IGC 1978 |
| **Relevo, solo, erosão** | capítulo físico do relatório técnico (morfoestrutura; solos classificados com trincheiras e pontos de coleta [[p.43]]-[[p.45]]) | subsídio: séries de perda de solo; ligar erosão a eventos de chuva (depende de lac-11) |
| **Biótico** | levantamento fitossociológico por parcelas [[p.88]]; inventários de fauna e flora do relatório | monitoramento em série (água, fauna, parcelas) — parte de lac-11/lac-12 em sentido amplo |
| **Social / uso público** | percepção e expectativa de visitantes [[p.134]]-[[p.137]], [[p.178]]-[[p.185]]; avaliação de trilhas [[p.196]]-[[p.203]]; expectativas da população via audiências do PDM (análise social do eixo) | lac-12 — série de fluxo de visitação (contagem de entrada), sem a qual o zoneamento de uso público [[p.178]]-[[p.185]] julga capacidade sem demanda medida |
| **Incêndio** | capítulo de risco [[p.22]], [[p.149]], [[p.178]], [[p.224]], [[p.234]], [[p.238]] | depende de lac-11 (clima em série) para julgar regime de risco atual |
| **Jurídico** | 53 normas no caderno (`eixos/normas.yaml`); LCs 39/40 vigentes com texto integral; PDA 2019; APA (lei + PM oficial + Deliberação CONSEMA); Código Florestal 12.651/2012; Lei 11.428/2006 + mapa IBGE do bioma; CONAMA 303/2002 e 428/2010; Lei 9.866/1997 (APM) | lac-05, 06, 08 e 10 respondidas. Lac-14 parcial. Ver Lei Orgânica, art. 279, Emenda 51/2025 e [balanço](../eixos/lacunas.yaml) |
| **Gestão** | estrutura do plano, administração, cronograma do relatório técnico; referenciais metodológicos arquivados (Roteiro SP 2022, ICMBio 2018, MMA/GIZ UCs municipais) | lac-04 (validar reconstruções PDA/RBCV — agora também contra o PM oficial da APA), lac-07 (comparativo 500 m) |
| **Referenciais oficiais externos** | Roteiro Metodológico SP 2022 (o mais próximo do caso), ICMBio 2018, MMA/GIZ UCs municipais — arquivados em `fontes_externas/referenciais/` | fechada — lac-13; passo seguinte: conferir o sumário do relatorio-tecnico contra o Roteiro SP 2022 |
| **Contexto territorial** | 11 entidades + 12 relações FK (`eixos/entidades.yaml`, `eixos/contexto-territorial.yaml`): microbacia→bacia→UGRHI; parque↔cidade (reciprocidade `significa-para`); posição relativa à captação do Aracaí indeterminada; APA parcialmente sobreposta ao município e fonte de 32% do abastecimento municipal (PM APA p.4/p.7) | manter vivo: toda entidade nova entra com `base`+`evidencia`; toda relação com `confianca` |

Reciprocidade parque↔cidade (exemplo concreto do modelo relacional):
`ctx-pnmsr-significa-para-sao-roque` (maior área verde conservada [[p.11]],
água que já abasteceu a cidade [[p.37]], qualidade da água [[p.38]]) e
`ctx-sao-roque-significa-para-pnmsr` (fonte de visitantes, pressão de borda
[[p.161]]-[[p.162]], ex-usuário do recurso hídrico). Uma leitura plana vê
"parque dentro do município"; o modelo relacional vê as duas direções com
evidências distintas.

## O aprendizado relacional (D14)

O que mudou nesta refatoração, em linguagem de bancos de dados — **sem banco**:

| Conceito relacional | Implementação em arquivo | Garantia |
|---|---|---|
| Tabela de dimensão | `eixos/entidades.yaml` — 11 entidades com chave primária (`id`) | validador: id único, tipo fechado, `base`+`evidencia` |
| Tabela de fatos (FKs) | `eixos/contexto-territorial.yaml` — `sujeito→predicado→objeto` referenciam ids de entidades | validador: FK inexistente é erro; `exerce-papel-de` recebe `papel:<texto>` (papel não é entidade) |
| View materializada | `eixos/indice.json` — entidades + relações + normas + lacunas mescladas | regenerada sempre por `04_eixos.py`; nunca editada à mão |
| Integridade referencial | checagens do `04_eixos.py` (exit 1 em erro) | nada silencioso |

Por que não SQLite/grafo agora (gatilhos condicionais da D13 seguem de pé): o
acervo tem 28 documentos e 10 relações — YAML com validação estrita é mais
leve, auditável por diff e legível por qualquer IA. Os gatilhos de migração
(~200 documentos / ~500 relações) estão registrados em D13.

## Roteiro das etapas desta refatoração (2026-12-09)

1. **Investigação do acervo** — extração com verificação página a página
   (quirk: `[[p.N]]` do relatório aparece no índice E no corpo; extrair pela
   ÚLTIMA ocorrência). Confirmadas as classes clima, hidrografia, bioma,
   visitação, incêndio e a reciprocidade parque↔cidade.
2. **`eixos/entidades.yaml`** — tabela canônica de 11 entidades (chave
   primária, tipo fechado, base+evidencia): pnmsr-mata-da-camara,
   sao-roque-municipio, microbacia-corrego-boa-vista, bacia-corrego-aracai,
   sistema-produtor-aracai, ugrhi-10, apa-itupararanga, rbcv-unesco,
   bioma-mata-atlantica, macrozona-urbanizacao-especifica,
   estrutura-verde-municipal-proposta.
3. **`eixos/contexto-territorial.yaml` v2** — reescrita com FKs para entidades;
   predicado `significa-para` acrescentado ao vocabulário fechado
   (reciprocidade); 10 relações, incluindo a hidrografia do Boa Vista→Aracaí
   (fecha lac-09). Na revisão D24, `ctx-pnmsr-contido-ugrhi-10` substitui a inferência de montante da captação. A interseção com a microbacia é parcial.
4. **`eixos/lacunas.yaml`** — lac-09 FECHADA (evidência [[p.37]]-[[p.38]]);
   lacunas novas lac-11 (clima em série), lac-12 (visitação em série),
   lac-13 (referenciais metodológicos oficiais).
5. **`ferramentas/04_eixos.py`** — validação de entidades (id/tipo/base) e
   FK-check do contexto; `significa-para` no vocabulário; entidades no
   `indice.json`; relatório final imprime FKs.
6. **Documentação e memória** — este documento, tabela de arquivos em
   `eixos-de-conhecimento.md`, AGENTS.md, D14 em `memoria/decisoes.md`,
   registro append-only e `estado.json`.

## Como a gama se abastece (ciclo permanente)

documento novo → `02_converter.py` → `03_validar.py` → vínculos em
`eixos/vinculos.yaml` → se fizer parte do contexto, entidade/relação em
`entidades.yaml`/`contexto-territorial.yaml` → se revelar buraco, lacuna em
`lacunas.yaml` (com origem) → `04_eixos.py` (exit 1 = parar) → `08_citacoes.py`
→ análise por eixo com `_MODELO.md` → registro em `memoria/registro.md`.
Lacuna aberta é pedido de material, não fracasso: é ela que direciona o
próximo abastecimento (arquivar fonte externa com hash, registrar citação).
