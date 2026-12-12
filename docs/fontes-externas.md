# Fontes externas — inventário, procedência e regras de uso

Versão: 1.0 — material trazido do repositório de apoio `pd2`
(`C:/Users/admin/Desktop/pd2`), que sustentava os estudos de revisão do Plano
Diretor (LC 39/2006) e da Lei de Uso e Ocupação do Solo (LC 40/2006) de São
Roque. **Ambos os projetos de alteração (PL-C 03/2026 e PL-C 04/2026) foram
rejeitados pela Câmara em 08/12/2026** — Sessão Ordinária nº 42, 9 contrários ×
5 favoráveis, votação nominal (Relatórios de Votação arquivados aqui,
09/12/2026). Consequência prática para o parque:
**o permissivo vigente segue sendo o de 2006** — a rejeição congela o desenho
jurídico do entorno.

## O que foi trazido (66 arquivos, ~82 MB, manifesto em `MANIFESTO.json`)

### 1. Legislação (`legislacao/`) — 29 PDFs (28 leis/atos + 14 emendas)
| Arquivo | O que é | Situação |
|---|---|---|
| `lc-39-2006-plano-diretor-vigente.pdf` (43 p.) | Plano Diretor de 2006 | **VIGENTE** (alterações citadas no cabeçalho: LC 82/2015, Lei 4.988/2019, Decreto 9.059/2019) |
| `lc-40-2006-uso-ocupacao-solo-vigente.pdf` (75 p.) | Uso, ocupação e parcelamento do solo | **VIGENTE** — é a lei citada 27× pelo acervo (anexo-i, índices do ZUE) |
| `lc-41-2006-codigo-obras-vigente.pdf` | Código de Obras e Edificações | **VIGENTE** — completa o permissivo do entorno |
| `lc-65-2008-modifica-zoneamento-lc-40-vigente.pdf` | modificativa do zoneamento | **VIGENTE** — parte da cadeia da LC 40 |
| `lc-66-2012-cria-zucaer-vigente.pdf` | ZUCAer (Complexo Catarina) | **VIGENTE** |
| `lc-102-2020-altera-art-58-lc-39-vigente.pdf` | altera art. 58 (ZUR Maylasky) | **VIGENTE** — parte da cadeia da LC 39 |
| `lei-5496-2022-desafetacao-quadra-marginal-centro.pdf` | desafetação | **VIGENTE** |
| `lc-125-2022-desafetacao-anulada-tjsp.pdf` | regularização/desafetação | **ANULADA pelo TJSP** — registro, nunca vigente |
| `tjsp-acordao-adi-2048131-35-2024-anula-lc-125-2022.pdf` | acórdão TJSP | evidência da anulação |
| `lei-estadual-11579-2003-criacao-apa-itupararanga.pdf` | APA da Represa de Itupararanga (bacia formadora; altera Lei 10.100/1998) | **VIGENTE** (estadual) — o PNMSR está FORA da APA (teste espacial 09/12/2026) |
| `tabela-historica-indices-lc-40-2006-ate-2020.pdf` | índices históricos da LC 40 | suplemento da cadeia |
| `pl-complementar-03-2026-altera-lc-39-rejeitado.pdf` (52 p.) | Mensagem + texto da proposta de revisão do PDM | **REJEITADO** |
| `pl-complementar-04-2026-altera-lc-40-rejeitado.pdf` (66 p.) | Mensagem + texto da proposta de revisão do uso do solo | **REJEITADO** |
| `emendas/pl-03-2026-emenda-01..09.pdf` e `pl-04-2026-emenda-01..05.pdf` | 14 emendas do processo (03–08/12/2026) | processo morto com a rejeição |
| `pl-complementar-03-2026-rejeitado-relatorio-de-votacao.pdf` (1 p.) | Relatório de Votação — Sessão Ordinária nº 42, 08/12/2026: **Rejeitado, 9 × 5**, nominal | fonte primária da rejeição |
| `pl-complementar-04-2026-rejeitado-relatorio-de-votacao.pdf` (1 p.) | Relatório de Votação — Sessão Ordinária nº 42, 08/12/2026: **Rejeitado, 9 × 5**, nominal | fonte primária da rejeição |

### 1a. Plano Diretor Ambiental (`pda-2019/`) — 3 PDFs (novo, 09/12/2026)
| Arquivo | O que é | Uso |
|---|---|---|
| `pda-2019-texto-integral.pdf` (144 p.) | Relatório Final do PDA (Contrato FEHIDRO 255/2014, jun. 2019) — o estudo que fundamentou a LC 103/2020 | fonte da identificação do PDA como lei; **o texto da lei segue em lac-10** |
| `mapa-anexo-8-3-1-1-zoneamento-2019.pdf` | mapa OFICIAL do Anexo 8.3.1-1 (zoneamento do PDA) | fecha a lacuna do anexo; valida a reconstrução vetorial (lac-04) |
| `mapa-rbcv-2019-oficial.pdf` | mapa oficial da RBCV 2019 | valida a camada RBCV do portal (lac-04) |

### 2. Estudos oficiais da consulta pública (`estudos-pdm-2026/`) — 19 PDFs
Os dois mais distilados, trazidos integralmente:
- `estudos-preliminares.pdf` (17 MB) — base técnico-territorial da revisão.
- `consolidacao-da-proposta.pdf` (17 MB) — a proposta final consolidada
  (aquilo que foi rejeitado).
- `exame-da-legislacao-vigente.pdf` (5 MB) — exame de compatibilidade com a
  legislação em vigor.
Demais documentos (plano de trabalho, critérios, relatório de demandas,
sugestões comentadas, atas de audiências de Canguera, Carmo, Centro, Saboó e
Quilombo, atas do núcleo gestor, oficina ambiental) — pequenos, trazidos
integrais: matéria-prima do **eixo social** sobre demandas territoriais da
cidade.

### 3. Geodados (`geodados/`) — 3 KMZ originais + 11 GeoJSON
- KMZ **originais oficiais** (com sha256 no manifesto):
  zoneamento vigente (PMD2006), zoneamentos da proposta rejeitada, setores
  censitários IBGE CD2022.
- GeoJSON: `zoneamento-pmd2006-vigente` (31 zonas, PEC Classe A),
  `zoneamento-ambiental-pda2019`
  (9 subzonas — **reconstrução digital** do Anexo 8.3.1-1), `rbcv-cinturao-verde`
  (limite + zona-núcleo UNESCO), `apa-itupararanga-sao-roque` (novo,
  09/12/2026 — polígono da APA no município; **exibido no portal**), vegetação arbórea municipal (origem: PDA 2019
  Anexo 5.3.2.1-1), hidrografia, distritos, setores censitários, território
  municipal, minuta 2006. O `zoneamentos-pl-2026-rejeitado.geojson` (33 zonas)
  permanece arquivado como **registro do processo rejeitado** — foi REMOVIDO
  do portal em 09/12/2026 (a discussão vigente é o parque, não o zoneamento
  da cidade; exibi-lo confundia).

**Procedência**: KMZs oficiais têm hash próprio; os GeoJSON do hub `pd2` são
integrações/reconstruções documentadas nas propriedades de cada feição
(`documento_origem`, `base_legal`, `fonte_oficial`). O hub mantém registro
auditável (`sao-roque-gis-hub/dados_oficiais/REGISTRO_FONTES.json`, v1.2.0) —
homologa o zoneamento PMD2006, a minuta e os setores IBGE; **PDA 2019 e RBCV
não estão homologados lá** e aqui são tratados como reconstrução a validar.

## O que NÃO foi trazido (referenciado em `pd2` local)

Arquivos grandes (>17 MB) ou derivados de análise própria do pd2:
- `diagnostico_fisico_territorial` (59 MB), `plano_de_diretrizes` (45 MB),
  `etapa_3_anexos` (57 MB), `etapa_4_audiencias_completo` (69 MB),
  `etapa_5_anexos` (49 MB), `etapa_3_completa` (6,8 MB), audiências completas
  Maylasky/SJN (13 MB).
- `declividade_sao_roque` (85 MB / web 8,2 MB), `fragilidade_potencial` (14 MB),
  `mdt`, `logradouros` (OpenStreetMap).
- Camadas derivadas da análise do pd2 (`geoprocessamento/R7XX`: interseções,
  AEIAs, MATA_CAMARA, transições) — **derivados de terceiros**: só entram aqui
  se rederivados e justificados; o catálogo `123_CATALOGO_CAMADAS_R7U.json`
  indexa o que existe.
- ZIPs consolidados (258/257 MB) e banco `eprocleg` (50 MB).

## Abastecimento de 09/12/2026 (tarde) — referenciais, normas ambientais e PM da APA

Baixados de fontes oficiais e arquivados com hash (MANIFESTO: 77 arquivos,
120,4 MB):

| Arquivo | Conteúdo | Fonte da cópia |
|---|---|---|
| `referenciais/roteiro-metodologico-sp-2022-planos-de-manejo-ucs.pdf` | Roteiro Metodológico para Planos de Manejo das UC do Estado de SP (94 p.) — o mais próximo do caso (UC municipal paulista) | smastr20.blob.core.windows.net (SMA-SP) |
| `referenciais/roteiro-metodologico-icmbio-2018-planos-de-manejo-ucs-federais.pdf` | Roteiro Metodológico ICMBio (212 p.) — corrente federal | gov.br/icmbio |
| `referenciais/roteiro-mma-giz-criacao-ucs-municipais.pdf` | Roteiro para Criação de UCs Municipais, MMA/GIZ 2ª ed. (88 p.) | imasul.ms.gov.br (espelho MMA/GIZ) |
| `referenciais/plano-de-manejo-oficial-apa-itupararanga-fundacao-florestal.pdf` | PM OFICIAL da APA Itupararanga (103 p.) — perímetro e zoneamento oficiais; APA compreende 8 municípios incl. São Roque (p.4); 32% do consumo municipal capturado na bacia (p.7) | smastr16.blob.core.windows.net (SMA-SP/Fundação Florestal) |
| `legislacao/lei-federal-12651-2012-codigo-florestal.pdf` | Código Florestal, texto compilado do Planalto (30 p.) | adema.se.gov.br |
| `legislacao/lei-federal-11428-2006-mata-atlantica.pdf` | Lei da Mata Atlântica (11 p.) | licenciamento.cetesb.sp.gov.br |
| `legislacao/mapa-ibge-area-lei-11428-mata-atlantica.pdf` | Mapa oficial da área de aplicação da Lei 11.428 (1 p.) | geoftp.ibge.gov.br |
| `legislacao/resolucao-conama-303-2002.pdf` | CONAMA 303 — definições/limites de APP (3 p.) | conama.mma.gov.br |
| `legislacao/resolucao-conama-428-2010.pdf` | CONAMA 428 — autorização do órgão da UC no licenciamento (9 p.) | siam.mg.gov.br |
| `legislacao/lei-estadual-9866-1997-apm-mananciais.pdf` | Lei das APM (10 p.) | licenciamento.cetesb.sp.gov.br |
| `legislacao/deliberacao-consema-apa-itupararanga.pdf` | Deliberação CONSEMA 16/2010 — aprova o PM da APA (18 p.) | smastr16.blob.core.windows.net (SMA-SP) |

Todas registradas no caderno (`eixos/normas.yaml`), tipos novos `referencial`
e `deliberacao` acrescentados ao vocabulário fechado do validador. Efeitos
diretos: **lac-13 fechada** (referenciais), **lac-08 fechada** (PM oficial +
CONSEMA + Lei 9.866), **lac-06 reduzida** (resta ADPF 747 — portal STF bloqueia
fetch automatizado), **lac-05 com caminho anotado** (siscam/legislacaodigital
exigem sessão interativa). Novas relações de contexto: APA parcialmente
sobreposta a São Roque e APA como fonte de 32% do abastecimento municipal
(`ctx-apa-sobreposta-sao-roque`, `ctx-apa-significa-para-sao-roque`).

Tentativa documentada: série climática INMET (apitempo.inmet.gov.br) — rotas
`/estacao/mensal|diaria|dados` respondem 404/500 (API mudou/exige token);
lac-11 segue aberta com os caminhos restantes anotados (CDA/CETESB, BDMEP
manual, IAG-USP).

## Resposta oficial SEMIL à ALESP — FEHIDRO 166/2019 (12/12/2026)

O PDF integral do Requerimento de Informação ALESP nº 246/2025 e resposta da SEMIL foi arquivado em `fehidro/ri-246-2025-resposta-semil-contrato-166-2019.pdf` (230 páginas; 19,6 MB), obtido do [Sistema Sem Papel da ALESP](https://sempapel.al.sp.gov.br/Arquivo/Documents/RI/RI2462025/624781-202506181503511222476YVKYD.pdf?identificador=3200300038003900390037003A00540052004100). A resposta trata do Processo SEI 001.00006578/2025-16 e incorpora pareceres de liberação de parcelas, o relatório municipal da 2ª etapa e parecer consolidado FEHIDRO.

Achados relevantes para lac-15, com data de referência explicitada (parecer consolidado de 03/06/2025):
- a Fundação Florestal acompanhou o contrato até agosto de 2024; depois, o Agente Técnico passou ao Consórcio LBR-COBRAPE-MMP;
- três parcelas FEHIDRO, total de R$ 268.200, foram pagas; a prestação de contas da terceira (R$ 40.660, recebida em 2022) permanecia pendente e condicionava a quarta parcela;
- o contrato da FEPAF foi interrompido sem produto final. O parecer registra falta de comprovação de uso de ao menos 80% da terceira parcela e indeferimento de pedido de dispensa para nova contratação;
- o parecer FEHIDRO de 2022 já apontava insuficiência da justificativa técnica dos 500 m. A avaliação de 2025 repete a pendência junto com correções do relatório e incorporação de anexos;
- o Relatório da 2ª Etapa anexado informa, nas páginas impressas 158–164 (pp. 160–166 do PDF completo), uso do solo com base em ortofotos de 2011 e 2021, total de 430,32 ha, descrição de quatro fragmentos e problemas ambientais. Não traz a geometria por setor da alternativa assimétrica, matriz de fragilidade e devolutiva da oficina, nem reconcilia o texto “165,03 ha”.

A [convocação municipal de 08/12/2026](https://www.saoroque.sp.gov.br/noticias/planejamento-e-meio-ambiente/sao-roque-realiza-audiencias-publicas-para-discutir-plano-de-manejo-da-mata-da-camara) informa os dias 9 e 16 de dezembro, às 18h, na Sala Ponto MIS, Centro Cultural Brasital. Em 2026-12-12, o primeiro registro de participação ainda precisa de conferência e a segunda data é futura. A análise canônica está em `eixos/analises/juridico-territorial/zona-de-amortecimento-e-revisao-rejeitada.md`. A lac-15 permanece aberta.

## Lacunas que este material COBRE

1. **Texto integral da LC 40/2006** — a norma mais citada pelo acervo agora
   tem texto no repositório (antes: só os índices transcritos no anexo-i).
2. **LC 39/2006 (PDM)** — não era citada pelo acervo; agora registrada no
   caderno com `fonte_externa`.
3. **Zoneamento municipal vetorial** — o portal exibe "Zoneamento vigente
   (LC 40/2006)", "Zoneamento ambiental (PDA 2019)", "RBCV" e, desde
   09/12/2026, "APA Itupararanga (estadual)" — com o teste espacial que mostra
   o parque FORA da APA. A camada "Zoneamento proposto (rejeitado)" foi
   removida do portal (registro em `geodados/`, não em exibição).
4. **Contexto social municipal** — atas e demandas da consulta pública do PDM
   (base da análise do eixo social de 09/12/2026).
5. **Cadeia de alterações da LC 39/40** — LC 41/2006, LC 65/2008, LC 66/2012,
   LC 102/2020, Lei 5.496/2022 e LC 125/2022 (anulada, com acórdão).
6. **PDA 2019** — texto integral do estudo e mapas oficiais (Anexo 8.3.1-1 e
   RBCV); identificação da lei como LC 103/2020.

## Lacunas que este material ABRE (registro formal em `eixos/lacunas.yaml`)

1. **ADPF 747/749 (STF, 2021)** — único item restante da lac-06 (inteiro teor
   do mérito; portal STF bloqueia fetch; download manual).
2. **APM e São Roque** (Lei Estadual 9.866/1997 arquivada; abrangência por
   verificar + eventual decreto específico da APA) — lac-14.
3. **Validação das reconstruções** PDA/RBCV — agora com o PM oficial da APA
   como fonte (lac-04).
4. **LC 82/2015, Lei 4.988/2019, Decreto 9.059/2019** — textos localizados em
   siscam/legislacaodigital (exigem sessão; baixar manualmente) (lac-05).
5. **Texto da LC 103/2020**. O texto promulgado foi conferido na publicação digital da lei. A cópia oficial local com procedência verificável continua em lac-10. [Lei que instituiu o Plano Diretor Ambiental](https://www.legislacaodigital.com.br/SaoRoque-SP/LeisComplementares/103-2020?Export=Pdf)
6. **Comparativo espacial vigente × proposto no entorno de 500 m** (lac-07).
7. **Clima em série** — INMET API inacessível por rotas atuais; CDA/BDMEP
   manual (lac-11).
8. **Visitação em série** — protocolo de contagem (lac-12).

## Regras de uso (D11/D12)

- Norma externa cita-se pelo **id do caderno** (`eixos/normas.yaml`), nunca
  com `[[p.N]]` de documento do acervo.
- Leis rejeitadas ficam com `tipo: projeto-de-lei` e situação explícita —
  **nunca são tratadas como norma vigente**.
- Qualquer arquivo novo em `fontes_externas/` exige regenerar
  `MANIFESTO.json` (`07_fontes_externas.py`) — nada entra sem hash.


## Cartas ambientais municipais conferidas em 2026-12-12

Há 29 PDFs em `lakehouse/bronze/temas_ambientais_pda2019` no repositório local Plano Diretor. Por SHA-256, 19 têm cópia com o nome de origem em `fontes_externas/pda-2019/`. Três desses 19 também existiam sob nomes canônicos (texto integral, zoneamento e RBCV). São 22 arquivos e 19 conteúdos distintos na pasta do projeto. Os outros dez do bronze ficaram fora da seleção. O manifesto de distribuição é gerado com `07_fontes_externas.py --manifesto --versionados` após incluir as fontes no índice do Git. Sem esse parâmetro o inventário inclui também os arquivos locais. O campo `sha256` guarda a assinatura inteira e `sha256_12` permite as buscas anteriores.

### Fragilidade potencial, Anexo 7.3.1-1

Executar `ferramentas/conferir_fragilidade_pda.py` no ambiente do projeto. A folha única de `Mapa Fragilidade Potencial.pdf` tem escala 1:50.000 e cita uma base do IGC a 1:10.000. O enquadramento principal contém WKT de SIRGAS 2000 UTM 23S (EPSG 31983). O segundo enquadramento localiza o município no estado. O ajuste linear das seis linhas de leste e cinco de norte e o confronto com os cantos do primeiro enquadramento deram diferença máxima interna de 2,74 m. Isso testa a coerência do documento, sem atestar precisão no terreno.

O quadro da carta e o relatório do PDA, PDF p.112 (impressa 107), trazem os mesmos valores. A coluna recalculada divide as áreas publicadas por 30.709,52 ha. A última coluna conta os pixels que têm exatamente as cores da legenda a 288 dpi, sobre o total das cinco cores.

| Classe | ha publicados | % impresso | % recalculado | % pela cor |
|---|---:|---:|---:|---:|
| Muito fraca | 3.292,23 | 10,72 | 10,72 | 10,72 |
| Fraca | 3,57 | 0,02 | 0,01 | 19,08 |
| Média | 5.862,86 | 19,10 | 19,09 | 54,57 |
| Forte | 16.754,37 | 54,55 | 54,56 | 15,62 |
| Muito forte | 4.796,49 | 15,61 | 15,62 | 0,01 |

Os percentuais impressos somam 100,00%. O teste desliga a suavização, amostra os cinco símbolos na mesma renderização e exclui as margens e o mapa de localização. Os pixels reconhecidos equivalem a aproximadamente 30.485, 30.596 e 30.651 ha a 72, 144 e 288 dpi. Traços e grade encobrem parte da pintura. A cor de média responde por 54,57% a 54,61% do total identificado. A discrepância com o quadro persiste nas três resoluções. A hipótese de associação incorreta entre rótulos e valores exige conferir o projeto GIS, os códigos de classe, a tabela de atributos, a simbologia e a tabulação de origem. Até lá, não inverter rótulos, atribuir restrições, extrapolar por setor ou usar esta carta como matriz da oficina.

Ainda na página 112, a associação de declives acima de 45% a APP de encosta requer ressalva. O [art. 4º, V, da Lei 12.651/2012](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2012/lei/l12651.htm) estabelece declividade superior a 45 graus (100% na linha de maior declive). A conversão de 45% é arctan(0,45) ≈ 24,2 graus. Verificar os demais critérios de APP de modo independente.

### Parque e entorno de 500 m

As duas distribuições do MMA em `fontes_externas/cnuc/` têm licença de atribuição e originais identificados no manifesto. Reproduzir em `ferramentas/conferir_cnuc.py`. O [SHP de agosto de 2025](https://dados.mma.gov.br/pt_BR/dataset/unidadesdeconservacao/resource/6ba9a557-87e8-4882-acb7-b3e0f0ea192d) traz o registro 5060.35.3845, WDPA 555682157. É polígono da unidade, qualificado no cadastro como correspondente ao memorial descritivo. O campo ha_ato indica 127,89 ha e ha_total indica 120 ha. O [CSV de julho de 2026](https://dados.mma.gov.br/dataset/unidadesdeconservacao/resource/72dd3d2d-3cca-4b97-b382-a1c90531e379) tem 128 ha no campo do ato e 120 ha na soma dos biomas, fonte SHP. Apenas o arquivo de 2025 forneceu coordenadas nesta conferência. O [link da geometria de julho de 2026](https://dados.mma.gov.br/dataset/unidadesdeconservacao/resource/36b75f55-1c9d-43df-97eb-cbbc9bf3dddb) retornou HTTP 403 no destino. Confrontar com a versão mais recente, a Lei municipal 2.499/1999, o memorial e a base de trabalho da equipe.

O arquivo PRJ define SIRGAS 2000 geográfico (EPSG 4674). A transformação para UTM 23S (EPSG 31983) preserva a validade do polígono. A área plana mede 120,04635 ha e o perímetro 8.601,06 m. A faixa externa de 500 m resulta da expansão com junções circulares e subtração do parque. O refinamento de 32 a 1.024 segmentos por quadrante evita depender da aproximação padrão. Os três últimos ensaios deram 430,32198, 430,32282 e 430,32303 ha, todos 430,32 ha na precisão da tabela 6.3-2.

A grade da carta 5.4.3-1 de 2021 foi ajustada pelos centros de sete rótulos de leste e nove de norte, com resíduo máximo de 0,17 m nos próprios rótulos. As regiões impressas foram recuperadas das 140 tiras por `conferir_area_entorno.py`. Com duas origens em cada passo (8, 4 e 2 pixels, cerca de 2,85, 1,43 e 0,71 m), a razão entre interseção e união ficou em 99,38–99,39% para o parque e 99,68% para a faixa. Não houve ajuste do parque ao desenho ou ao total da tabela. A proximidade geométrica não identifica autoria, arquivo efetivamente usado, acurácia cadastral ou eficácia ambiental. Permanecem as pendências da lac-15, inclusive a explicação dos 165,03 ha.

### Conferência das versões de 2021 e 2026

O processo SEI 001.00006578/2025-16 inclui o relatório parcial de agosto de 2021 (capa na p.15 da resposta). O histórico da p.170 menciona 127,89 ha para a época da estação ecológica. A p.26 trabalha com 120,05 ha. Na versão em consulta, o Anexo VI p.10 traz os 127,89 ha no texto de divulgação e o relatório técnico pp.11 e 28 usa 120,05 ha. A p.26 deste último mostra o cabeçalho e a ementa da Lei 2.499/1999. Confrontar o inteiro teor, o memorial e os levantamentos antes de atribuir a diferença a mudança física ou jurídica.

A resposta à ALESP, pp.160 e 163–165, mostra que a divergência de 430,32 e 165,03 ha já estava no relatório parcial de 2021. A função `conferir_versao_2021` em `conferir_area_entorno.py` compara o corpo das tabelas das pp.164 e 165, inclusive os totais, com os CSV das pp.155 e 156 do relatório técnico. Ignora a disposição dos cabeçalhos, normaliza espaços e recompõe a quebra de linha em “sub-bosque”. A checagem permitiu corrigir uma transcrição do projeto na p.156. Na linha “Solo exposto” a última coluna imprime −1% em ambas as versões. O PDF e o formato de conversão permanecem intactos.

### Uso das cartas do PDA no estudo do entorno

Em 2026-12-12, os 18 mapas avulsos do bronze e o relatório de 144 páginas foram novamente confrontados por SHA-256 com o manifesto. Os documentos auxiliares da pasta de origem (cartilhas, boletins, inventário estadual e atos) não são cartas municipais avulsas do PDA. O portal oferece os 18 originais em PDF e seis temas também no mapa. O ano do plano não é a data de todos os levantamentos.

| Anexo do PDA | Pergunta de triagem | Escala | Maior diferença interna nos cantos |
|---|---|---|---:|
| 5.3.2.1-1 | Quais fragmentos podem manter ligações com a mata? | 1:35.000 | 4,76 m |
| 4.3.7-1 | Onde é preciso verificar o sentido da drenagem? | 1:50.000 | 5,46 m |
| 4.2.5.1-1 | Quais áreas sensíveis coincidem com usos intensivos? | 1:35.000 | 4,19 m |
| 5.3.1-2 | Onde mudaram os contatos entre mata, pasto e ocupação? | 1:35.000 | 5,31 m |
| 5.3.2.1-2 | Que margens merecem vistoria? | 1:35.000 | 4,34 m |
| 4.3.3-1 | Em quais encostas verificar erosão e transporte de sedimentos? | 1:50.000 | 6,61 m |

Os valores são a distância máxima entre as coordenadas da grade ajustada e as do GeoPDF nos quatro cantos. A posição real precisa de verificação independente. As cartas de vegetação, áreas hidrologicamente sensíveis e uso do solo citam uma ortoimagem SPOT de 15/02/2016. A hidrográfica registra levantamentos em 2017. Antes de inferir mudança desde então, conferir o método, as datas, a escala, a cobertura recente e o campo. A carta de APP é uma representação temática daquela época. A unidade do cinturão verde e a zona do parque municipal têm delimitações distintas. A fragilidade segue documental devido à divergência das classes. A comparação de alternativas por setor continua na lac-15.

### Bases para propor a ampliação da zona em 2026-12-12

O DOCX auxiliar foi usado para localizar documentos. As conclusões do estudo remetem às fontes primárias. O material privado ficou fora da publicação. A revisão se concentrou em delimitação, participação e licenciamento.

- A [Lei municipal 5.053/2019, arts. 1º e 2º](https://saoroque.siscam.com.br/arquivo?Id=204719#page=13) está reproduzida no expediente da Câmara, pp. 13–16. O número 5.059 é o do autógrafo. A lei cria o Conselho consultivo e permite que ele proponha medidas para o entorno e encaminhe recomendações registradas em ata. Conferir a nomeação em exercício, o regimento e as atas. A composição em 2026 não se presume da lei de criação.
- O [SNUC](https://www.planalto.gov.br/ccivil_03/leis/l9985.htm) distingue delimitação e regras (art. 25), abrangência do plano (art. 27), conselho (art. 29) e conversão urbana (art. 49). O [Decreto 4.340/2002](https://www.planalto.gov.br/ccivil_03/decreto/2002/d4340.htm) disciplina aprovação do plano e participação. Verificar no Município eventual ato anterior e a competência para formalizar ou alterar a zona.
- A [Lei da Mata Atlântica, art. 11, I, b a d](https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2006/lei/l11428.htm) exige verificar vegetação e função ecológica. Na LC 39/2006, os arts. 11 e 12 tratam das áreas especiais em geral. A identificação e a descrição da AEIA 4 estão nos arts. 69, IV e 73, pp. 14 e 15. Confrontar a Carta VIII com o [mapa de zonas ambientais do PDA](https://saoroque.siscam.com.br/arquivo?Id=126213#page=1) e com os usos reais. A expressão do art. 6º, II, não define a zona do SNUC.
- A [Resolução CONAMA 428, art. 5º, I a III e § 1º](https://conama.mma.gov.br/?id=622&option=com_sisconama&task=arquivo.download) distingue impacto direto, localização na zona e a hipótese dos 2 km sem zona estabelecida. Evitar a inferência de que formalizar uma faixa de 500 m extinguiria toda proteção além dela. Avaliar a incidência da legislação de licenciamento em cada caso.

### Bibliografia auxiliar e fontes recuperadas em 2026-12-12

A [triagem de 122 referências](../territorio/fontes-za.json) identifica a lista de origem pelo SHA-256. A cópia privada do Word permanece intacta e fora do repositório. Os rótulos do índice são pistas. A conclusão de um estudo deve apontar a obra e a página verificadas. Quatro referências têm uma fonte relacionada ou alternativa indicada sem equivalência presumida, 43 são pistas, 16 foram excluídas do recorte e 16 têm problemas de acesso. Há ao menos um arquivo para cada uma das outras 43 referências. A aquisição inclui obras apontadas pelo catálogo da ref. 73, o contrato e a autorização do PNCP, o artigo de Leite e Rodrigues no SciELO e o inventário nas edições longa e sintética.

São **63 arquivos distintos**, 62 PDFs com 5.963 páginas e a planilha sobre unidades municipais. A ref. 88 já estava versionada com igual SHA-256. Outras 62 cópias estão em `fontes_externas/apoio-za/`, preservadas localmente, sem republicar em bloco material de terceiros com contatos pessoais. O manifesto aponta o catálogo pelo hash. Copiar as edições a partir dos editores em outra máquina com `ferramentas/fontes_za.py --obter` no Python do projeto. O programa valida os bytes antes de criar cada arquivo. Resposta vazia, versão diferente ou falta de acesso devem ser investigadas, sem sobrescrever uma cópia. Com `--ref 74 76 --buscar riacho` retorna páginas candidatas para leitura. O resultado de busca textual não substitui a imagem, sobretudo em digitalizações como a ata 52. O verificador sem argumentos confere disponibilidade, tamanho, assinatura e abertura de cada arquivo. Nenhuma das contagens implica leitura crítica de todas as páginas.

Priorizar as referências 1/28 (lei de criação), 3, 37 a 39 e 43 (SigRH, HTTP 503), 4, 5 e 11 (expediente municipal, TLS), 6, 47 e 58 (lei do Conselho, composição e PDA, portal legislativo com restrição de acesso). Não desabilitar a validação do certificado. A Lei 5.053/2019 foi conferida no expediente da Câmara, embora a cópia não tenha sido recuperada nesta coleta. A referência 53 é minuta de 2019. A 45 trata de educação ambiental. A 57 trata de campi universitários. A 60 aborda o Paranapanema e tem espelho da USP confirmado. A 86 é uma Carta VIII cuja versão deve ser confrontada com a publicação legal. A 117 traz no cabeçalho a Resolução SMA 7/2017. Os materiais da revisão urbanística rejeitada ficam apenas no grupo histórico.

### Ensaio de vegetação e drenagem

[DataGEO, ficha do Inventário Florestal 2020](https://datageo.ambiente.sp.gov.br/geoportal/catalog/search/resource/details.page?uuid=%7B9A45FE3D-C444-4E8D-AE3B-8037D38EF4B3%7D). Imagens 2017–2019, 1:10.000, unidade mínima de 0,1 ha. A resposta original do WFS 1.0.0 foi arquivada em `fontes_externas/inventario-sp/inventario-florestal-2020-entorno.geojson`. O manifesto inclui a consulta completa. Foram entregues 407 feições na janela em EPSG:4326. Usar apenas a classe D, excluindo formação pioneira com influência fluvial. O livro, ref. 115, p. 128, tabela 82, soma 14.296 ha de todas as formações em São Roque, 46,6% do município. A classe D, a janela e a faixa de medição são recortes diferentes.

O cruzamento usa o CNUC de agosto de 2025, vegetação e hidrografia do acervo municipal e limite municipal para garantir cobertura. O vetor de vegetação refere a carta 5.3.2.1-1 e imagem de 2016. Suas duas coleções reúnem 1.101 polígonos e cinco linhas. Somente os polígonos participam da área. Na grade UTM, os totais geométricos por coleção são 15.148,82 e 466,27 ha. Os atributos informam 15.145,72 e 467,33 ha. Essas diferenças e a procedência secundária exigem conferir os vetores originais. Não assumir o estágio legal da vegetação pelo atributo. Para drenagem, usar só as linhas unificadas, sem somar lagos ou inferir APP. O cadastro indica IGC 1978, SABESP 2017 e PDA 2019.

Rodar `ferramentas/comparar_matas.py` no ambiente virtual. O script confere assinaturas, contagem e identificadores do WFS, cobertura territorial, validade, somas e interseções. Projeção EPSG:31983, faixas externas de 0–500, 500–1.000, 1.000–2.000 e 2.000–3.000 m, com 512 segmentos por quadrante de arco. Medidas antes da simplificação visual. Para cada raio externo, a interseção dos vetores é recortada até esse raio. Contam-se separadamente as áreas das partes poligonais que também intersectam o parque em área positiva. Por isso uma ligação pode depender de trecho estreito ou do raio usado para o recorte. Os quadrantes repartem os resultados do anel adicional, sem exigir que a conexão inteira caiba no mesmo quadrante.

O ensaio de sensibilidade erode a interseção já limitada a 1 km. Recuam todas as bordas, inclusive a do recorte. A redução observada combina retração de superfície e eventual separação de partes. Os parâmetros de 5, 10 e 20 m não exprimem erro medido, corredor mínimo ou distância regulatória. A concordância espacial de mapas de datas e legendas diferentes não prova persistência até hoje. O teste da proposta verdadeira requer os traçados por trecho. Conferir alteração de cobertura, conectividade funcional, esforço amostral, sentido do fluxo, atividades dos moradores, medidas já obrigatórias e o benefício incremental de cada regra.

A leitura científica está no [estudo](../eixos/analises/juridico-territorial/zona-de-amortecimento-e-revisao-rejeitada.md). As refs. 74 e 76 e o guia 73_14 são associados ao mesmo tema. A divergência de famílias da ref. 74, p. 5, impede tratar o total como conciliado. A tabela do plano das pp. 124–126 foi conferida visualmente. Em nenhuma dessas fontes a riqueza observada no parque mede a distância de amortecimento.

O limite municipal preexistente tem 12.712 finais de linha CRLF no original local e LF no Git. A igualdade foi verificada byte a byte após normalização desses finais de linha em memória. O cálculo aceita apenas as duas assinaturas exatas. A reconstrução com os arquivos do Git produz a mesma tabela, geometria e figura.
