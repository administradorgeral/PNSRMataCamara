# Decisões técnicas — registro de escolhas fechadas

Formato: `Dn [data] decisão — motivo — alternativas descartadas`.
Uma decisão só volta a pauta se o pressuposto dela mudar (registrar Dn+1).

---

- **D1 [2026-12-08] Base de extração: PyMuPDF + pymupdf4llm + pdfplumber.**
  Motivo: 100% local/offline, rápido, texto nativo fiel, renderização de
  páginas sem dependências externas (poppler/ghostscript), TOC e tabelas.
  Descartadas: chamadas a MCPs (ambiente não expõe leitor de PDF),
  serviços em nuvem (sigilo do documento + custo + reprodutibilidade).
- **D2 [2026-12-08] OCR adiado e condicionado.** Motivo: nenhum documento de
  *texto* está digitalizado; os rasters são mapas (ZONEAMENTO) e pranchas de
  fotos (ANEXO II/III/V), onde exportar PNG em alta resolução é mais fiel que
  OCR sem dicionário pt-BR correto (erro silencioso). Se OCR for necessário:
  Tesseract + `por.traineddata`, `método: ocr` no frontmatter.
- **D3 [2026-12-08] Formato-alvo: Markdown + frontmatter YAML + CSV + PNG.**
  Motivo: Markdown é o formato que IAs leem com menos ruído; YAML carrega
  proveniência (sha, origem, método); CSV preserva tabelas célula a célula;
  PNG preserva mapas/pranchas. Marcadores `[[p.N]]` dão citação exata de
  página. Especificação completa: docs/formato-de-conversao.md.
- **D4 [2026-12-08] documentos_iniciais/ é imutável.** Motivo: fonte da
  verdade; qualquer correção de extração deve ser reprocessável com --force.
- **D5 [2026-12-08] Memória de projeto em arquivos texto (estado.json +
  registro.md + decisoes.md sob contrato em AGENTS.md).** Motivo: leve,
  versionável em git, legível por qualquer IA/CLI sem infraestrutura ou MCP
  dedicado. Descartadas: banco de dados, servidor MCP de memória (dependência
  extra para ganho nulo neste porte), memória só na sessão do agente (morre
  com a sessão e não é portável).
- **D6 [2026-12-08] Camada de texto corrompida → imagem, nunca texto.**
  Motivo: páginas com códigos `(cid:...)`/U+FFFD (ex.: ANEXO V) têm camada de
  texto irrecuperável; incluir esse lixo induziria a IA a erro. Regra: páginas
  afetadas ficam só como PNG renderizado + aviso no frontmatter. Validador
  reprova qualquer `(cid:` ou U+FFFD no markdown final.
- **D7 [2026-12-08] Eixos de conhecimento como camada separada e multirrótulo
  (`eixos/eixos.yaml` + `eixos/vinculos.yaml` fontes; `indice.json` derivado).**
  Motivo: o mesmo documento serve a vários eixos (uso do solo = físico +
  jurídico + gestão) e um eixo pode ficar vazio (lacuna detectável); separar
  fonte de derivado mantém `catalogo.json` puro e reprocessável sem perder
  curadoria. Refinamento opcional por seções (intervalos de páginas) para
  documentos-síntese como o Relatório Técnico. Estudo: docs/eixos-de-conhecimento.md.
- **D8 [2026-12-08] Vínculo documento↔eixo é curado e justificado; palavras-
  chave (`sinais`) são só pista de triagem.** Motivo: classificação automática
  por palavras-chave produz vínculo errado com aparência de certeza; a máquina
  valida integridade (04_eixos.py, exit 1 em erro), nunca decide o mérito.
- **D9 [2026-12-09] Georreferência do portal vem dos metadados GeoPDF (GPTS)
  dos próprios PDFs; rejeição explícita do que é inconsistente.** Motivo: GPTS
  dá os cantos exatos do quadro em lat/long sem interpolação; GPTS inválido
  (ZONEAMENTOS, ~150 km) é rejeitado com motivo registrado — nunca aplicar
  georref errada "por aproximação". Portal 100% estático e autossuficiente
  (fontes citadas copiadas para publico/fontes) para funcionar no GitHub
  Pages e em qualquer espelho; Leaflet vendido (sem CDN); WebP ≤2048px para
  leveza em celular. Estudo: docs/portal-gis.md.
- **D10 [2026-12-09] Georreferência pelos rótulos da grade UTM impressa; GPTS
  rebaixado a registro.** Motivo: a checagem cruzada mostrou que o /GPTS destas
  exportações é carimbo do gabarito da página (cartas diferentes, GPTS idêntico;
  quadro impresso diverge dos cantos declarados) — o portal sobrepunha com
  distorção de até ~40% N–S. A grade impressa (leste/norte exatos no texto da
  página, ajuste por consenso, resíduo ≤ 0,5 m, pyproj UTM 23S SIRGAS2000) é
  evidência primária da própria carta. Zoneamentos e mapa de parcelas não têm
  grade legível: sem georref confiável, com `confianca` explícita. Corolário:
  consulta espacial exata possível (`06_ponto.py`, dossiê por ponto; estudo em
  docs/consulta-ponto.md). Corrige na prática a D9 (GPTS só quando não houver
  grade e sempre com confianca: baixa).
- **D11 [2026-12-09] Eixos são abastecidos por correntes separadas; caderno de
  normas é fonte (não derivado); relações entre eixos usam vocabulário fechado.**
  Motivo: perguntar "qual norma se aplica a este fato?" exige caderno rastreável
  (toda norma com citação [[p.N]] do acervo, ou `fonte_externa` declarada —
  nunca citação inventada); o caderno não atesta vigência, só o que o acervo
  mostra. Imprecisões do próprio acervo ficam em `observacoes` e guiam a
  corrente externa (Código Florestal e CONAMA ausentes do acervo = lacuna
  registrada). As relações entre eixos — o produto da leitura multidimensional —
  são registradas com 4 termos fechados (harmonia/complementaridade/tensão/
  conflito): fechado é o que torna comparável; o validador exige a seção e os
  termos, nunca julga o mérito (D8 se aplica). Estudo: docs/eixos-abastecimento.md.
- **D12 [2026-12-09] Fontes externas entram com procedência auditável e status
  legislativo explícito; material rejeitado é preservado como registro, nunca
  como norma.** Motivo: o acervo do PNMSR não contém o direito urbanístico
  municipal — o entorno do parque é regulado pelas LCs 39/40 de 2006 (hoje
  com texto integral em `fontes_externas/legislacao/`), e a revisão de 2026
  (PL-C 03/04) foi REJEITADA pela Câmara em 08/12/2026: os PLs ficam
  registrados com `tipo: projeto-de-lei` no caderno de normas — a rejeição
  CONGELA o permissivo de 2006. Cada arquivo externo tem hash no
  `MANIFESTO.json` (regenerável por `07_fontes_externas.py`); GeoJSON de
  terceiros entra marcado como integração/reconstrução quando não homologado
  (PDA 2019, RBCV); camadas derivadas de análise alheia (R7XX) não entram sem
  rederivação. O portal ganhou 4 camadas vetoriais de contexto municipal
  (carregadas sob demanda, painel sob as cartas raster) geradas por
  `05_gis.py` a partir das fontes externas — mesma disciplina fonte→derivado.
  Estudo: docs/fontes-externas.md.
- **D13 [2026-12-09] Conhecimento multidimensional: manter a arquitetura de
  arquivos; o que muda é o modelo de conhecimento, não a tecnologia.**
  Motivo: o caso APA Itupararanga mostrou que contenção espacial não basta —
  o parque participa de sistemas fora do mapa (RBCV, bioma Mata Atlântica,
  papel de amortecimento atribuído pelo PDM, estrutura verde demandada).
  Concretiza-se em DUAS NOVAS FONTES curadas — `eixos/contexto-territorial.yaml`
  (relações `sujeito→predicado→objeto` com predicados fechados: contido-em,
  fora-de, adjacente-a, sobreposto-a, montante-de, jusante-de,
  integra-sistema, exerce-papel-de; sempre com base/evidência/confiança) e
  `eixos/lacunas.yaml` (ciclo aberta→fechada com evidência de fechamento;
  fechada nunca é apagada) — validadas por `04_eixos.py`, mescladas no
  `indice.json`, mais `08_citacoes.py` (checagem formal: acervo `[[p.N]]` vs
  markdown; externo `arquivo.pdf, p.N` vs PDF). Descartadas COM GATILHOS
  CONDICIONAIS (reabrir como D13b): banco de grafos, banco vetorial/RAG
  (triagem sugerida, nunca fonte — D8), SQLite como fonte (ok como ÍNDICE
  DERIVADO acima de ~200 docs/500 relações), ontologia RDF/OWL. Estudo:
  docs/conhecimento-multidimensional.md.
- **D14 [2026-12-09] Modelo relacional de arquivos: entidades como tabela de
  dimensão, contexto como tabela de fatos com chaves estrangeiras.** Motivo:
  nas relações de contexto (D13), sujeito e objeto viviam como strings soltas
  — relação sem registro de entidade é linha órfã (o parque "significa-para"
  algo que nenhuma tabela define). Concretiza-se em `eixos/entidades.yaml`
  (tabela canônica: id = chave primária estável; tipo em vocabulário fechado;
  toda entidade com base+evidencia) e `eixos/contexto-territorial.yaml` v2
  (sujeito/objeto referenciam ids de entidades; exceção única:
  `exerce-papel-de` recebe `papel:<texto>`, pois papel é função, não entidade;
  novo predicado `significa-para` para reciprocidade territorial). O validador
  (`04_eixos.py`) checa FK: id inexistente em entidades.yaml é ERRO, não aviso;
  `indice.json` ganhou a tabela de entidades (view materializada). Gama de
  conhecimento mapeada em `docs/gama-conhecimento.md` (classe a classe: o que
  o acervo cobre, o que falta, qual lacuna cobre o buraco) — clima, visitação
  em série e referenciais metodológicos oficiais entraram como lacunas novas
  (lac-11/12/13); lac-09 (hidrografia) FECHADA por evidência do acervo
  (Córrego Boa Vista → Aracaí, [[p.37]]-[[p.38]]). Por que NÃO SQLite/grafo
  agora: 28 documentos e 10 relações não justificam migração; YAML validado é
  auditável por diff e legível por qualquer IA; gatilhos condicionais da D13
  permanecem (~200 docs / ~500 relações). Estudo: docs/gama-conhecimento.md.
- **D15 [2026-12-09] Pergunte ao mapa: determinístico e BM25 primeiro; LLM só
  opt-in, restrito ao RAG, sobre UM pack derivado.** Motivo: o portal orienta
  decisões públicas sobre um plano de manejo — alucinação é o pior erro (D8);
  e o GitHub Pages é estático (sem backend, sem segredos, sem COOP/COEP →
  WASM multithread inviável), com RAM móvel que não sustenta modelos ≥1B com
  folga. A auditoria mediu o acervo: texto integral de 455 páginas = 0,6 MB —
  cabe no navegador inteiro; POC BM25 (Node puro) indexou 1.062 chunks em
  54 ms com índice de 0,12 MB e acertou as páginas-chave nas 4 buscas de
  teste. Arquitetura em camadas sobre UM pack derivado
  (`09_qa.py` → `publico/dados/qa/pack.json`: chunks citáveis + df BM25 +
  normas/contexto/entidades/lacunas/análises): (1) dossiê determinístico por
  toque no mapa + chips; (2) campo "Pergunte ao acervo" com resposta verbatim
  e `[[p.N]]` linkado; (3) IA local OPT-IN (Qwen3-0.6B mobile / 1.7B desktop,
  Apache-2.0, via transformers.js com fallback WASM; wllama como alternativa)
  recebendo SOMENTE os trechos recuperados, com instrução fechada de citar e
  declarar lacuna; (4) BYOK opcional (Mistral free tier / GitHub Models PAT)
  em localStorage, nunca no repo. Descartados: backend próprio (fora do
  escopo), modelo por padrão, chave embutida. Lacunas (clima/visitação em
  série) são respostas de primeira classe — dizer "não há dado" com citação
  do registro é o padrão do repositório. Estudo e especificação do pack:
  docs/pergunte-ao-mapa.md.

## D16 — Motor de julgamento do "Pergunte ao mapa" (2026-12-09)

**Contexto.** Usuário apontou com razão que as fases 1-2 do D15 eram um índice:
localizavam fatos (dossiê) e trechos (BM25), mas não julgavam. A inteligência
territorial já estava curada (análises com achados evidenciados e relações
entre eixos em vocabulário fechado, normas com base, contexto com FKs, lacunas)
e inerte no pack — texto corrido que nenhuma camada do portal conseguia usar.

**Decisão.** Dá-se ao portal um motor de resposta embasada SEM LLM, em três
etapas sobre o pack v2: (1) interpretar a pergunta (intenções: permissão,
conflito, lacuna, lugar; roteio por eixos via sinais de eixos.yaml + gatilhos
de intenção); (2) montar o pacote de raciocínio (BM25 sob a lente dos eixos
acionados via vinculos.yaml, achados das análises ranqueados, relações entre
eixos pertinentes, normas do eixo com citação, contexto por entidade, lacunas
abertas); (3) compor um cartão de resposta com cadeia de evidência — cada
frase com citação [[p.N]], análise ou PDF externo. A síntese é template +
fatos curados: a máquina compõe e valida, nunca inventa (D8). Rejeitado:
gerar texto livre no cliente sem modelo (alucinação) e deixar o julgamento
para a fase 3 (a fase 3 virá EM CIMA disto: o pacote montado é o RAG que o
LLM opt-in receberá com instrução fechada).

**Implementação.** 09_qa.py v2 (analises_estruturadas, eixos, vinculos,
normas.citacoes; parser tolerante do _MODELO.md); qa.js v2 (qaInterpretar,
qaPacote, compositor em seções; chips com intenção; lugar tocado alimenta a
resposta). Testes: 13 regressão + 9 do motor (jsdom), todos passando.
Especificação: docs/pergunte-ao-mapa.md, seção D16.

## D17 [2026-12-10] Citação gráfica por documento, edição e página

O leitor identifica o Anexo III pelo slug e associa cada página ao PNG catalogado e ao WebP correspondente. A curadoria de legendas fica em `territorio/anexo-iii.yaml`, vinculada à edição do PDF. Símbolos vêm do recorte da própria página. O texto em tamanho de leitura preserva rótulos truncados com indicação do corte. A consulta por imóvel requer ato aplicável e base posicional validada. Detalhes e teste reproduzível em `docs/portal-gis.md`.

Nos textos, só o marcador isolado cria o destino de página. Outras ocorrências, inclusive no sumário, apontam para ele. Pedido inexistente, ausência de trecho e falha ao carregar a imagem recebem mensagens próprias.

## D18 [2026-12-11] Uso documental da revisão urbana rejeitada

Conservar as pranchas integrais e a votação. Nas p.8–9 do Anexo III, a consulta pública identifica a rejeição antes da imagem e já no seletor. Cartas ou vetores da revisão rejeitada só servem à investigação histórica. O mapa de consulta e a interseção por ponto usam a seleção de camadas documentada em `05_gis.py`. No pacote D16, projetos, atos revogados ou anulados e referências metodológicas recebem identificação própria, inclusive nos blocos da IA. A investigação sobre a escolha de 500 m exige evidência por setor, conforme lac-15.

## D19 [2026-12-11] Tabelas em imagem e alcance das áreas calculadas

Transcrever tabelas raster conferidas por página e por hash, com original gráfico e CSV acessíveis na citação. A interpretação conserva os números divergentes no relatório. Os 430,32 ha são o denominador das tabelas e os 165,03 ha são a área indicada no texto da p.154. A carta temática permite testar a compatibilidade desses números com a superfície desenhada. A incidência por imóvel continua dependente de ato, memorial e cartografia. Ver `docs/formato-de-conversao.md`, lac-15 e `ferramentas/conferir_area_entorno.py`.

## D20 [2026-12-11] Estudos, fontes e cartografia no mesmo portal

Publicar os julgamentos canônicos em HTML estático. O vínculo entre leitura e mapa usa a identificação de uma camada do catálogo do parque. Do CIM foi adaptada a navegação por capítulo e vista. A revisão urbana rejeitada conserva seu lugar de fonte histórica. A consulta livre, o leitor por página e o motor D16 continuam com endereços próprios no mesmo site. Conferir eixos/portal.yaml, docs/portal-gis.md e ferramentas/teste_estudos.py.

## D21 [2026-12-12] Originais auxiliares e medição exploratória do entorno

A bibliografia do Word funciona como índice de descoberta. Manter URLs, identificadores e hashes em territorio/fontes-za.json, ligado ao manifesto. Conservar os PDFs de terceiros com dados pessoais em cópias locais recuperáveis. Expor os links aos originais e julgar por página. A resposta WFS estadual é fonte geográfica versionada. O cálculo das faixas fica em comparar_matas.py e a simulação tem legenda própria, fora da consulta por imóvel e das citações da IA. A definição municipal depende de ato, justificativa e cartografia verificados. Ver docs/fontes-externas.md e docs/portal-gis.md.

## D22 [2026-12-13] Verificação por mapas e proteção da paisagem

Por orientação do usuário, a análise usa cartografia do acervo, que pode receber bases complementares identificadas, como as faces do IBGE. A conclusão não depende de vistoria, audiência ou contato com moradores. Preservar a ficha e o pedido como histórico. Distinguir área de medição e alcance da busca por caminhos. Comparar o papel da paisagem nas leis com a leitura do território sem converter classes turísticas, entorno de tombamento, faces censitárias ou projetos rejeitados em limites da ZA. Ver docs/alcance-matas.md.

## D23 [2026-12-13] Encerramento do estudo por mapas

A conclusão do trabalho e a suficiência da evidência são campos distintos. Aplicar os quatro desfechos documentados em docs/eixos-de-conhecimento.md. A lac-15 tem resposta parcial. Não calcular delta com a revisão rejeitada. Não atribuir limites por endereço, classificação de preservação à APTA, metragem obrigatória à ZA ou distância cadastral à reconstrução da RBCV. Uma nova edição requer evidência identificada ou mudança de escopo.

## D24 [2026-12-13] Lei Orgânica e proteção da água

Aplicar o art. 279 com a Emenda 51/2025. Manter separados o interesse ambiental municipal, a garantia do patrimônio de pesquisa e o perímetro da ZA. As vias são referências. As matrículas não têm geometria neste acervo. Usar o SIAP por identificador para a APA e o CNUC para o parque. Distinguir a microbacia, as unidades hidrográficas e os regimes de proteção dos mananciais. Excluir meses sem dados ou com todos os campos zerados sem dias subjacentes. Desfechos 11 e 14 passam a parciais. A visitação continua sem série. Ver docs/fontes-externas.md e docs/patrimonio-e-mata.md.

## D25 [2026-12-13] Licenciamento 2025–2026, Morro do Saboó e imagens ao nível do solo

Os três novos documentos Word entram exclusivamente como índice de descoberta em `territorio/fontes-d25.json`; fontes primárias LGPD-limpas ficam versionadas em `fontes_externas/d25/` e peças com dados pessoais ou grande porte em `fontes_externas/apoio-za/d25/` (D21). Adota-se a tese de ZA assimétrica por vetores com subzoneamento gradual sob o art. 28 do SNUC (frente à Lei nº 15.190/2025, à Resolução CETESB nº 017/2026/P e à caducidade dos 3 km da CONAMA nº 428/473), com distinção explícita entre fauna registrada na campanha do plano (`[[p.127]]`) e registros de 2015 não reobservados (`[[p.142]]`). O Morro do Saboó entra como entidade territorial própria (`morro-do-saboo`, tipo `area-especial-ambiental`), polo setentrional a 7,33 km sem conexão florestal contínua com o parque. O portal não armazena, imprime nem treina IA com capturas do Google Street View (§ 3.2.3); uso probatório e coleta aberta seguem LDA (arts. 46, VII, e 48), CPC/CPP e LGPD (art. 12). Ver `docs/d25-juridico-saboo-streetview.md` e `ferramentas/entorno_d25.py`.

## D28 [2026-12-14] Publicação de derivados cartográficos de leitura

Derivados norte-up das Cartas I, III, IV e VIII podem ser publicados junto à análise e documentação cidadã, desde que identificados como derivados regeneráveis, vinculados ao original por procedência e hash/manifesto, com geometria e legenda preservadas, advertência de que não substituem a fonte e sem emprego para incidência por imóvel. Uma ferramenta de renderização valida o manifesto, hash original, metadado de origem e orientação antes de gerar os PNGs. A orientação serve à compreensão e à comparação entre pranchas, não altera o mapa normativo nem fecha a confirmação da edição promulgada. Para a Carta VIII, a imagem pública deve ser o derivado da prancha integral `cartaVIII.pdf` (acervo PMD 2006), nunca renomeada como a cópia “Emenda 09”; as cópias municipais e lakehouse permanecem acessíveis como fontes distintas. Os originais externos são imutáveis; imagem pública derivada pode ser regenerada a partir do PDF de origem.


## D29 [2026-12-14] Ícone explícito para o portal em subcaminho

Declarar favicon vetorial local e relativo à raiz do portal nos documentos gerados. Isso evita o pedido implícito do navegador a `/favicon.ico` na raiz do domínio — fora do prefixo do GitHub Pages deste projeto — e elimina o 404 confirmado sem criar dependência externa. O SVG é identidade visual simples do parque, servido localmente; documentar em `docs/portal-gis.md`.


## D30 [2026-12-14] Valor probatório da rotulagem municipal de cartas

A presença de uma prancha na página municipal “Consulta Pública — Revisão do Plano Diretor” ou no grupo “Mapas Vigentes” confirma publicação/custódia municipal, não por si só promulgação ou incorporação como anexo legal. Mesmo SHA-256 entre o PDF hoje servido e uma cópia arquivada só prova identidade dos bytes. Manter a carta como cópia de conferência e distinguir da prancha integral usada no derivado até localizar o ato promulgado/anexo autenticado ou confirmação formal da Câmara/Prefeitura. Não inferir que a inconsistência de edição altera a lei, sem evidência.


## D31 [2026-12-14] Derivados públicos de Cartas I, III, IV e VIII

Consolidar as renderizações norte-up em `publico/dados/cartas/`, regeneráveis de PDFs de leitura locais em `documentos_processados/mapas/`, com exceção do caminho histórico da Carta VIII preservado por compatibilidade com o estudo. A Carta VIII tem miniatura no corpo do estudo e arquivo integral de 3246×2856, alvo do link da miniatura, para leitura ampliada em telefone. O gerador `ferramentas/derivados_cartas.py` confere horizontalidade, metadados de derivação/origem, presença da fonte no manifesto e SHA-256 da cópia original antes de exportar PNGs. `docs/fontes-externas.md` incorpora as imagens, link para os originais e ressalva D30; a análise pública só afirma leitura contextual. D31 não autentica a edição promulgada nem muda D30.
