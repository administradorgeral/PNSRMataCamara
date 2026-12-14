# Pergunte ao mapa — estudo de viabilidade e decisão (D15)

Versão: 1.0 — 2026-12-09. Pergunta do usuário: "conseguimos colocar um campo
para fazer perguntas ao mapa, com um modelo que responda de forma embasada, no
nosso repositório/GitHub Pages — modelo, dados e tecnologia harmoniosamente
alinhados para que as pessoas tenham informações corretas para tomar decisões
informadas?"

## Descoberta por dispositivo e página física (D26, 2026-12-13)

A matriz `eixos/instrumentos.yaml` distingue 21 mecanismos. A primeira evidência em cada ficha é o trecho principal. As demais podem apontar a outra página e até a outra lei, como a LC 40 para a transferência do potencial construtivo. A busca associa um trecho ao instrumento somente se localizar a expressão indicada na página física do PDF correto. O SNUC tem fonte HTML sem página. O expediente 204719 e a Emenda 51 são referências externas, sem transcrição dos arquivos de apoio no pacote.

### Como reproduzir

Na raiz, execute no Python do ambiente virtual, nesta ordem, `ferramentas/10_indexar_externas.py`, `04_eixos.py`, `08_citacoes.py` e `09_qa.py` (todos em `ferramentas/`). O primeiro admite `--apenas lc-39-2006 lc-103-2020`, `--force` e `--validar`. O OCR usa WinRT pt-BR no Windows a 150 dpi. Lotes de até dez páginas ficam em cache por edição e versão. A extração verifica a camada original antes de ordenar o texto nativo, para não confundir a autenticação lateral com o corpo da lei. A ficha em imagem no roteiro estadual usa OCR misto. Três páginas em branco foram conferidas visualmente. A conferência de integridade não garante transcrição perfeita de OCR.

O catálogo local tem 19 PDFs e 654 páginas. O pack traz texto de 16 diplomas, 313 páginas físicas, incluída a folha em branco da LC 39. Os três estudos ficam no catálogo externo por metadados. O limite de 3 MB permanece. `externas.py` valida a edição por SHA-256, prefixo do manifesto, cabeçalho, contagem do PDF e ordem exata dos marcadores. Confere o hash do Markdown e as expressões de cada ficha. O conteúdo integral externo exige PDF na seleção jurídica, rastreado e idêntico ao objeto Git. Uma falha na leitura do Git interrompe a geração. Os PDFs desses resultados são copiados para `publico/fontes/referencias/` pelo gerador e abrem em `#page=N`.

### Consulta e limites

O motor cria o índice local uma vez. A busca jurídica usa frequência inversa de termos, expressões da matriz, número da lei, artigo e identificadores como AEIA 9. A página corta qualquer excerto. Dentro dela o início de artigo, seção, capítulo, título ou anexo separa passagens. Quebras de linha são normalizadas apenas para pesquisa e exibição. Quando o artigo passa à folha seguinte, a continuação identificada pela matriz aparece separada, com sua própria página. A consulta geral aos documentos mantém o BM25. As propostas rejeitadas permanecem no histórico. O ponto tocado continua restrito às camadas D16 autorizadas.

O adaptador da IA usa até dois excertos externos já presentes em `QA.ultimoPacote`. Não completa texto com outras páginas, fichas interpretativas ou áreas de simulação. Os blocos exigem `{identificador} [[p.N]]`. O validador confere o par documento e página enviado. Sem identificador, a saída recebe aviso e fica sem link. A validação atesta o destino da citação, sem julgar a interpretação.

`ferramentas/teste_busca.py --largura 320` testa primeiro resultado, citações, destinos, texto contíguo e interface real por clique, toque e Enter. Admite `--canal msedge`. Não chama o Gemini. A conferência abrange as duas páginas da LC 103, discrimina as regras de APP e Reserva Legal e rejeita um artigo inexistente. O estudo de [drenagem a sudeste](alcance-matas.md) permanece fora da classificação automática por ponto.

## O que a auditoria dos dados mostrou (09/12/2026)

| Item | Medida | Consequência |
|---|---|---|
| Texto integral do acervo (28/28 docs validados) | **0,6 MB** (455 páginas) | **o acervo inteiro cabe no navegador** — não é preciso servidor nem RAG remoto |
| POC de chunking + BM25 em Node puro (sem dependências) | **1.062 chunks** de ~700 chars; vocabulário 7.886 termos; índice DF **0,12 MB**; indexação em **54 ms** | busca lexical client-side é viável e leve |
| Qualidade da busca (4 perguntas de teste) | trilhas→p.196 ✓, córrego/nascentes→p.37 ✓, zona de amortecimento→p.235-236 ✓, clima→p.29-31 ✓ | BM25 basta para achar a evidência certa com citação `[[p.N]]` |
| Vetores no portal (zoneamento LC40, PDA, APA, RBCV) | 1,4 MB, já lazy | point-in-polygon no cliente (toque no mapa) é viável |
| Dossiê por ponto | existe como ferramenta local (`06_ponto.py`: camadas, cor amostrada, contexto por eixo, lacunas) | a lógica do dossiê já está desenhada — falta portá-la ao cliente |
| `documentos_processados/` | fora do repo (regenerável) | o pack de QA precisa ser **derivado** por `09_qa.py` → `publico/dados/qa/` (padrão fonte→derivado) |
| `publico/fontes/markdown/` | só 72 KB hoje (parcial) | copiar os markdowns completos (~0,6 MB) para que toda citação tenha link clicável |

## Restrições duras da plataforma

1. **GitHub Pages é estático**: sem backend, sem segredos no repo (chave
   embutida seria raspada), e **sem cabeçalhos COOP/COEP** — o que inviabiliza
   WASM multithread (wllama). WebGPU não exige COI, mas…
2. **Mobile-first é requisito**: RAM de telefones comuns (2-4 GB) não sustenta
   modelos ≥1B com folga — benchmarks in-browser relatam crash de aba em
   iPhone com modelos 1B via WebGPU. Qualquer modelo é **opt-in**, nunca por
   padrão.
3. **Correção é requisito ético, não preferência**: portal público que orienta
   decisões sobre um plano de manejo — alucinação é o pior tipo de erro (D8:
   a máquina valida, nunca julga; lacuna explícita, não invenção).

## Opções comparadas

| Opção | Correção da resposta | Custo/peso | Mobile | Veredito |
|---|---|---|---|---|
| **Dossiê determinístico** (toque no mapa + chips: zoneamento, água, normas, contexto) | total — só fatos de camadas e do índice curado, com citação | ~0 | perfeito | **ADOTAR (fase 1)** |
| **Busca BM25 no acervo** (campo de texto → trechos com `[[p.N]]` + link) | total — o trecho é o próprio acervo, verbatim | pack <1 MB (0,3 MB transferido com gzip) | perfeito | **ADOTAR (fase 2)** |
| **LLM no navegador** — transformers.js (ONNX; WebGPU + fallback WASM; zoo com Qwen3) / WebLLM (WebGPU-only; 163 builds; API OpenAI-shaped) / wllama (GGUF em CPU; sem threads no Pages) | risco de alucinação — só aceitável em RAG RESTRITO ao pack, com citação e disclaimer | Qwen3-0.6B Q4 ≈ 400-500 MB (download opt-in); 1.7B ≈ 1,1-1,3 GB | 0.6B plausível em telefones recentes; ≥1.7B só desktop | **OPT-IN (fase 3)**, desligado por padrão |
| **BYOK** (chave do usuário: Mistral API free tier, ou GitHub Models com PAT `models:read`, 8K in/4K out, ToS de prototipagem) | melhor qualidade de síntese, mesmo risco — RAG restrito | ~0 | bom | opcional (fase 4) |
| Backend próprio (Vercel/CF Workers etc.) | alto | custo+operação | — | **descartado** (o usuário definiu GitHub Pages) |

Modelos avaliados para a fase 3: **Qwen3-0.6B/1.7B-Instruct** (Apache-2.0,
multilíngue forte — 0.6B supera Gemma-3-1B em benchmarks multilíngues),
Gemma 3 (licença Gemma, mais restritiva), Llama 3.2 1B (licença Llama). Escolha
indicada: **Qwen3-0.6B (mobile) / 1.7B (desktop)** via **transformers.js**
(WebGPU quando houver, fallback WASM single-thread), com **wllama** como
runtime alternativo se o ONNX falhar em algum aparelho.

## Decisão (D15): arquitetura em camadas sobre UM pack de conhecimento

**Um único derivado alimenta todas as camadas** — `publico/dados/qa/pack.json`,
gerado por `ferramentas/09_qa.py` a partir das fontes (markdowns + `indice.json`
+ `normas.yaml` + `entidades.yaml` + `contexto-territorial.yaml` +
`lacunas.yaml` + `eixos/analises/`), regenerável, nunca editado à mão:

```
pack.json = {
  gerado_em, nota,
  documentos: {slug: {titulo, paginas}},
  chunks:   [{s, p, t}...]   // texto integral em fatias citáveis (~0,55 MB)
  analises: [{s, t}...]      // julgamentos curados (eixos/analises), s = "analise:<eixo>/<escopo>"
  normas, contexto, entidades, lacunas  // camadas curadas
}
```

1. **Fase 1 — dossiê determinístico**: toque no mapa → interseção com os 4
   vetores → zona LC40, subzona PDA, APA (dentro/fora + distância), RBCV,
   bioma, hidrografia (microbacia do Boa Vista), normas aplicáveis (caderno por
   eixo), contexto que toca as entidades encontradas, questões abertas, parciais ou com limite de evidência do tema.
   Chips de pergunta prontos; zero modelo; zero risco.
2. **Fase 2 — campo "Pergunte ao acervo"**: BM25 client-side sobre os chunks;
   responde com os 3-5 trechos mais relevantes, cada um com `[[p.N]]` e link
   para `publico/fontes/markdown/<slug>.md`. Se nada encontrado → resposta é a
   lacuna, com link para `eixos/lacunas.yaml` (a lacuna é resposta legítima).
3. **Fase 3 — IA local opt-in** (experimental, desligada por padrão): botão
   "ativar IA local" → download do Qwen3-0.6B → o modelo recebe APENAS o
   dossiê/chunks recuperados com a instrução fechada: "responda somente com o
   texto fornecido, cite `[[p.N]]`, se não houver evidência declare lacuna".
   Disclaimer permanente: "IA local pode errar; a fonte citada prevalece".
4. **Fase 4 — BYOK opcional**: chave do usuário (Mistral free tier ou PAT
   GitHub Models) em `localStorage`, nunca no repo, mesmo RAG restrito.

Nenhum LLM por padrão; nenhum texto gerado entra no repositório; toda resposta
mostra de onde veio. As fases 1-2 respondem a maioria real das perguntas com
correção total e ~0 peso — a IA é incremento, não fundação.

## Adequação dos dados por classe de pergunta

| Pergunta típica | Estado dos dados | Resposta |
|---|---|---|
| "Que zoneamento/incidente legal vale neste ponto?" | vetores + caderno (38 normas) | determinística, com citação |
| "Este ponto está na APA/RBCV? qual bioma?" | vetores + entidades + contexto (12 relações FK) | determinística |
| "Onde nasce a água daqui? para onde vai?" | acervo [[p.37]]-[[p.38]] + contexto (Boa Vista→Aracaí, posição da captação incerta) | busca + dossiê |
| "O que a população espera do parque?" | atas PDM + análise social curada | busca + análise |
| "O que o plano diz sobre X?" (qualquer tema) | acervo integral 0,6 MB | busca com `[[p.N]]` |
| "Como deveria ser o plano?" | 3 análises curadas + referenciais (Roteiro SP 2022) | busca aponta o julgamento existente |
| "Qual o clima/visitação em série?" | **lac-11 / lac-12** | estação CIIAGRO 112 com interrupções e ausência de série de visitação |
| "Comparar vigente × proposto por zona" | **lac-07** (comparativo não feito) | idem |

**Veredito de adequação: os dados SÃO adequados** para a maioria real das
perguntas, com uma condição de arquitetura: o pack precisa ser derivado dos
markdowns + eixos (ferramenta nova `09_qa.py`) e as lacunas devem ser
respostas de primeira classe — dizer "não há dado" com citação do registro de
lacuna é exatamente o padrão de rigor do repositório.

## Riscos e salvaguardas

- **Alucinação**: fases 1-2 não geram texto; fase 3 é RAG restrito, com
  citação obrigatória e disclaimer; nada de histórico de respostas como fonte.
- **RAM móvel**: fase 3 desligada por padrão; detecção de WebGPU/memória e
  mensagem honesta de fallback; pack <1 MB não afeta quem não usa o painel.
- **Licenças**: Qwen3 Apache-2.0 (uso livre, inclusive comercial);
  transformers.js Apache-2.0; BM25 é algoritmo público.
- **Credenciais**: BYOK apenas em `localStorage`, com aviso; o repo nunca
  contém chave.
- **Dados pessoais**: o pack contém só o acervo público e camadas curadas —
  `documentos_iniciais/` segue fora do repo.

## Status da implementação (2026-12-09 — fases 1 e 2 NO AR)

| Peça | Arquivo | Estado |
|---|---|---|
| Gerador do pack | `ferramentas/09_qa.py` | pronto — `publico/dados/qa/pack.json` (0,66 MB; 1.064 chunks + 3 análises; 38 normas; 12 contexto; 11 entidades; 14 lacunas) |
| Markdowns completos publicados | `publico/fontes/markdown/` (28) | pronto — toda citação `[[p.N]]` abre o trecho real |
| Visualizador de fonte | `publico/fontes/ver.html?doc=<slug>&p=<N>` | pronto — âncora por página, citação clicável |
| Painel "Pergunte ao mapa" | `publico/qa.js` + `#painel-qa` | pronto — botão "Perguntar" na barra; BM25 client-side (índice ~35 ms); dossiê por toque (ray-casting + distância ponto-segmento); chips; Esc e scrim fecham |
| Teste de fumaça DOM | jsdom + stub de Leaflet (fora do repo, `/tmp`) | 13/13 asserções — inclui regressão do fecho do painel (`btn-fechar`) |
| Fases 3-4 (IA opt-in / BYOK) | — | pendente — ciclo seguinte |

Notas de implementação (diferem do esboço, por causa dos dados reais):

- O BM25 é montado no cliente a partir dos próprios chunks (sem campo `df` no
  pack) — uma passada, ~35 ms para 1.064 trechos.
- Os vetores contêm `GeometryCollection` (PDA 2019, RBCV), `LineString` e
  `MultiLineString`: o teste espacial desdobra geometrias (`qaPoligonosDe`) e a
  distância é ponto→segmento (`qaDistAGeometriaMetros`), não por vértices.
- A RBCV é camada de **linha** — "dentro/fora" não se aplica; o painel informa
  a distância ao limite e a relação curada (integra-sistema, [[p.11]]).
- Citações de análise linkam para o GitHub; citações de documento linkam para
  `ver.html` com a página. Cache-busting `?v=` em CSS/JS evita portal velho
  no celular.

## D16 — motor de julgamento (fase 2.5, implementada em 2026-12-09)

Diagnóstico aceito: as fases 1-2 eram um **índice** — localizavam fatos e
trechos, mas não *julgavam*. A inteligência territorial já existia no acervo
curado (análises com achados evidenciados, relações entre eixos com vocabulário
fechado, normas com base, contexto com FKs) e estava inerte no pack (texto
corrido). A refatoração dá ao portal um **motor de resposta embasada sem LLM**:

1. **Pack v2** (`09_qa.py`): `analises_estruturadas` (frontmatter + Achados com
   `{texto, evidencias:[{slug, paginas}], qualidade}` + Relações entre eixos
   `{fato, a, b, termo, detalhe}` + lacunas + conclusão), `eixos` (nome,
   perguntas de julgamento, sinais), `vinculos` (doc→eixos, incl. seções) e
   `normas.citacoes`. Tolerante: linha fora do padrão preserva o texto.
2. **Interpretar** (`qaInterpretar`): intenção da pergunta (permissão, conflito,
   lacuna, lugar tocado) + roteio por eixos (sinais de `eixos.yaml` + gatilhos
   de intenção → eixo).
3. **Montar** (`qaPacote`): busca BM25 **sob a lente** (só docs vinculados aos
   eixos acionados), achados das análises ranqueados contra a pergunta,
   relações entre eixos pertinentes, normas do eixo (com citação), relações de
   contexto por entidade citada, questões abertas, parciais ou com limite de evidência pertinentes.
4. **Compor** (`qaRenderResultados`): cartão com Lente → No lugar tocado (se
   houver ponto) → O que o julgamento curado diz (achados + citações + análise
   de origem) → Base normativa → Contexto territorial → Relações entre eixos
   (termo colorido do vocabulário fechado) → Lacunas → Evidências verbatim
   (o BM25 original, rebaixado a evidência).

Guardas de honestidade: o motor **só compõe com citação** — cada frase do
cartão linka `[[p.N]]`, análise ou PDF externo; sem rota, responde que não
encontrou e aponta as lacunas; a síntese é template + fatos curados (a máquina
valida, nunca inventa — D8). É também o **pacote de RAG pronto** para a fase 3:
o LLM opt-in receberá exatamente este pacote com instrução fechada.

## D15 fase 3 — IA local opt-in (implementada em 2026-12-09)

A fase 3 está no ar como **experimento opt-in**, alimentado exatamente pelo
pacote do motor D16 (`QA.ultimoPacote`) — nenhum dado novo, nenhum índice
paralelo:

| Peça | Comportamento |
|---|---|
| `publico/qa-ia.js` (novo) | desligada por padrão; primeira ativação exige consentimento explícito (`localStorage["pnmsr-ia-consent"]`), com texto honesto sobre os ~500 MB do download |
| Modelo | `onnx-community/Qwen3-0.6B-ONNX` (Apache-2.0) via transformers.js **3.7.5 pinned** (CDN jsDelivr); tentativas em ordem: WebGPU `q4f16` → WASM `q4` → WASM `q4f16`; progresso de download visível; falha limpa o cache de carregamento (permite retry) |
| Prompt fechado | sistema: "responda SOMENTE com os blocos, cite [[p.N]] como aparecem, comece com LACUNA: se não houver evidência, sem conhecimento externo, ≤120 palavras"; usuário: `PERGUNTA` + ≤9 blocos de evidência (julgamento curado com citação → normas com citação → trechos verbatim ≤400 chars, pulando análises duplicadas → contexto territorial → lacunas abertas) |
| Validação determinística (D8) | `QAIA.validar`: resposta sem citação (e sem LACUNA) é avisada como "sem citação verificável"; citação `[[p.N]]` fora do conjunto permitido do pacote é avisada como "não verificada" — o aviso fica junto à resposta |
| Streaming | `TextStreamer` (`skip_prompt`) mostra os tokens enquanto geram; saída final limpa blocos `<think>` e tokens especiais |
| Citações clicáveis | `[[p.N]]` da resposta viram link para `fontes/ver.html?doc=<slug>&p=<N>` via mapa página→slug montado na própria montagem do prompt |
| Reset por pergunta | `qaRenderResultados` grava `QA.ultimaConsulta`/`QA.ultimoPacote` e chama `QAIA.reset()` — a resposta da IA anterior nunca é reapresentada para outra pergunta |
| Guardas | sem consulta prévia → guarda honesta; pacote sem evidências → "a resposta honesta é a lacuna"; gerando → botão desabilitado; falha de CDN/modelo → mensagem sem crash e busca com citação segue disponível |

Testes: `/tmp/qa-test/teste-ia.cjs` — 27 asserções (consentimento, falha de CDN
sem crash, instrução fechada, blocos ≤9, conjunto de páginas permitidas,
validador, strip de `<think>`, reset, atualização do pacote por busca) + regressão
13/13 (UI) e 9/9 (D16) = **49 asserções verdes**.

Por que 0.6B e não 1.7B no primeiro ciclo: mobile-first — 1.7B (~1,1-1,3 GB)
fica para desktop; o backend de evidências (D16) já faz o trabalho pesado de
julgamento, o modelo só redige. BYOK (fase 4) permanece como próxima camada
opcional, com o mesmo pacote e as mesmas validações.

## D15 fase 3 REVISTA — IA local substituída por Gemini BYOK (decisão do usuário, 2026-12-09)

O usuário forneceu chave própria e pediu a substituição da IA local (download
de ~500 MB) pela API do Gemini, modelo **`gemini-3.6-flash`** (id fixado após
sondagem da lista de modelos do projeto; existem 3.7/3.8 no catálogo — a
escolha respeita o pedido). O que mudou em `publico/qa-ia.js`:

| Aspecto | Antes (fase 3 local) | Agora (BYOK Gemini) |
|---|---|---|
| Motor | Qwen3-0.6B no aparelho (transformers.js 3.7.5, ~500 MB de download) | `gemini-3.6-flash` via REST `generateContent` (resposta em segundos, sem download) |
| Chave | não havia | **BYOK**: o visitante cola a própria chave gratuita (AI Studio) no portal; fica só em `localStorage["pnmsr-gemini-key"]` do aparelho; botão "remover chave" |
| A CHAVE NUNCA está no repositório | — | o site é estático e público (GitHub Pages): chave embutida seria raspada; o commit é auditado com grep anti-vazamento |
| Pacote de evidências | `QA.ultimoPacote` (motor D16) | idêntico — mesmo pacote, mesma instrução fechada, mesmo validador |
| Fluxo de dados | nada saía do aparelho | a pergunta e trechos do acervo PÚBLICO vão à API do Google; não há servidor nosso; aviso permanente junto à resposta |
| Validação | `QAIA.validar` | idêntica (sem citação → aviso; citação fora do pacote → aviso "não verificada") |
| Citações | link `ver.html?doc=<slug>&p=<N>` | idêntico — mapa página→slug agora montado dos dados ESTRUTURADOS do pack (`achados[].evidencias[].slug/paginas`, `normas[].citacoes[].slug/p`, `trechos[].s/p`), não do texto do rótulo (defeito encontrado pelo teste: título com acento/traço não casava com slug) |
| Erros da API | falha de CDN/modelo | 400/401/403 → "chave recusada — confira no AI Studio" com detalhe da API; 429 → cota gratuita; bloqueio de conteúdo → aviso; sempre sem crash, busca com citação segue disponível |

Partes `thought` (raciocínio do modelo, se houver) são filtradas da resposta;
`temperature: 0` para reprodutibilidade; `maxOutputTokens: 2048` com folga.

**Bloqueio externo conhecido (não é do código)**: com a chave do usuário, a
listagem de modelos responde 200 mas qualquer `generateContent` retorna 403
"Your billing account has a payment or verification issue" — em TODOS os
modelos. É estado da conta Google do dono da chave; resolver em
https://aistudio.google.com/billing . Com a conta regularizada, a chave passa
a funcionar no portal sem nova publicação (a chave mora no aparelho do
usuário). O aviso de 403 no portal mostra essa mesma mensagem da API.

Testes: `teste-ia.cjs` reescrito para o caminho API com `fetch` mockado —
29 asserções (diálogo BYOK, gravação/remoção da chave, chamada com
modelo/cabeçalho/corpo corretos, chave no header e NUNCA na URL, filtragem de
`thought`, citações linkadas, validador, 429/400 sem crash, reset por busca) +
regressão 13/13 + 9/9 = **51 asserções verdes**.

## D15 fase 3 v2 — modelos Gemini 4 testados, bancada e correções do fluxo da chave (2026-12-09)

Com o bloqueio de billing resolvido pelo usuário, a chave passou a funcionar
em `generateContent`. O usuário ofereceu como candidatos os modelos Gemini 4
(`gemini-4-carbon`, `gemini-4-neon`, `gemini-4-hydrogen` — o catálogo do
projeto tem também `gemini-4-argon`). Bancada com o prompt REAL do portal
(pacote D16 da pergunta "Posso construir no entorno do parque?", 8 páginas
permitidas, temperature 0, maxOutputTokens 2048):

| Modelo | Padrão | Com `thinkingConfig.thinkingBudget: 0` |
|---|---|---|
| gemini-4-carbon | 52,9 s — pensa 1.191 tokens, boa resposta (103 palavras) | **5,5 s**, 103 palavras, citações [[p.159]]/[[p.236]] no pacote, STOP |
| gemini-4-neon | 14,3 s — 2.048 tokens TODOS em raciocínio, **texto vazio** | 6,9 s, 93 palavras, citações no pacote |
| gemini-4-hydrogen | 8,2 s — 2.048 em raciocínio, **texto vazio** | 5,3 s, 97 palavras, citações no pacote |
| gemini-3.6-flash | 6,6 s, 1.060 de pensamento, boa resposta | 1,8 s, 96 palavras, citações no pacote |

Decisão: **primário `gemini-4-carbon`** (primeiro candidato do usuário,
resposta mais rica na bancada) com **fallback automático para
`gemini-3.6-flash`** em 404 (modelo deprecado/indisponível). `thinkingBudget:
0` em ambos — sem ele carbon leva 53 s e neon/hydrogen não entregam texto.
O raciocínio pesado não faz falta: o julgamento já é feito pelo motor D16
(julgamentos curados + vocabulário fechado); o modelo só redige com citação.

Causa provável do 400 "API key not valid" que o usuário viu no portal: a
mesma chave, testada daqui, lista modelos (200) e gera conteúdo (OK) — a
colagem no celular provavelmente trouxe espaço/quebra. Correções no fluxo da
chave (`publico/qa-ia.js`, `index.html`):

1. **Higienização** na gravação E na leitura (`replace(/\s+/g, "")`) — uma
   chave já gravada com espaço é consertada só de reler;
2. **Prévia mascarada** no diálogo ("Chave gravada: AQ.abc…bmrw") para
   conferir qual chave está no aparelho sem expô-la;
3. **Botão permanente "trocar ou remover a chave"** junto ao botão principal
   (antes o diálogo só abria sem chave — uma chave ruim ficava presa);
4. **400/401 reabrem o diálogo** com aviso para recolar a chave; **403** tem
   mensagem distinta (pendência da CONTA — cobrança/verificação —, chave
   gravada está boa); 429 segue como cota.

Testes: `teste-ia.cjs` v2 — 34 asserções (sanitização, máscara, troca,
carbon→flash fallback com 404, classificação 400/403/429, thinkingBudget no
corpo, thought filtrado, validador, reset) + regressão 13 + 9 = **56 verdes**.

## Uso das fontes em consultas territoriais (D18)

Os projetos de lei do caderno entram no histórico. O campo opcional `uso: historico` identifica atos revogados ou anulados e entradas bibliográficas históricas. Estudos de `tipo: referencial` ou `uso: referencial` têm seção própria. O motor transporta essas distinções até os blocos da IA. A validação de páginas usa os documentos correspondentes aos blocos efetivamente enviados. As consultas por coordenada continuam restritas aos vetores selecionados no gerador do portal.

Uma análise que abranja vários eixos pode declarar `eixos_complementares` no cabeçalho. A consulta sobre a área da zona de amortecimento recupera a divergência entre texto e tabelas também pela lente de gestão. O índice de busca usa como delimitador apenas um marcador de página isolado.


## Medidas na busca em 2026-12-12

O índice e as perguntas usam a mesma normalização de distâncias. A consulta “500 m ou 3 km?” preserva as duas medidas, inclusive se o visitante escrever “500m ou 3km” ou “quinhentos metros ou três quilômetros”. Antes, o filtro de palavras curtas descartava o algarismo 3 e a unidade km. A busca continua lexical e local. O teste do leitor confere o primeiro achado, a alternativa da oficina e o aviso de que a fragilidade potencial do bairro depende da classificação original. Os textos verbatim e as evidências disponíveis para a IA permanecem separados da normalização de busca.

### Simulação com dados externos

Os achados classificados exatamente como `simulação do projeto com fontes externas` pelo estudo geram o indicador `simulacao`. O motor determinístico remete ao mapa e ao cálculo. No achado de vegetação, a p. 225 sustenta só a proposta da oficina. O adaptador de IA omite esse achado para evitar que a metragem calculada apareça como citação da página. O teste do leitor verifica a separação. Nenhuma camada de triagem participa da classificação por ponto.

Na versão 2 de `lacunas.yaml`, a seleção do motor e do dossiê inclui também os desfechos `parcial` e `limite`. O texto de resposta usa a síntese atual. A pergunta original e as diligências históricas não são respostas. A IA opcional recebe apenas os limites selecionados pelo mesmo motor no pacote D16.
