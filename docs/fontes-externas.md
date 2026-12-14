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
| `lc-39-2006-plano-diretor-vigente.pdf` (43 p.) | Plano Diretor de 2006 | **VIGENTE** (LC 82/2015 sobre AEIS. Lei 4.988/2019 e Decreto 9.059/2019 são referências orçamentárias) |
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
| `pda-2019-texto-integral.pdf` (144 p.) | Relatório Final do PDA (Contrato FEHIDRO 255/2014, jun. 2019) — o estudo que fundamentou a LC 103/2020 | fonte da identificação do PDA como lei; [lei e índice por página](lc-103-2020.md) |
| `mapa-anexo-8-3-1-1-zoneamento-2019.pdf` | mapa OFICIAL do Anexo 8.3.1-1 (zoneamento do PDA) | fecha a lacuna do anexo; valida a reconstrução vetorial (lac-04) |
| `mapa-rbcv-2019-oficial.pdf` | mapa oficial da RBCV 2019 | permite avaliar a divergência da reconstrução regional (lac-04) |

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
fetch automatizado), **lac-05 encerrada em 13/12/2026** com a verificação dos três atos. Novas relações de contexto: APA parcialmente
sobreposta a São Roque e APA como fonte de 32% do abastecimento municipal
(`ctx-apa-sobreposta-sao-roque`, `ctx-apa-significa-para-sao-roque`).

Tentativa documentada: série climática INMET (apitempo.inmet.gov.br) — rotas
`/estacao/mensal|diaria|dados` respondem 404/500 (API mudou/exige token);
à época, a lac-11 ficou aberta com os caminhos restantes anotados (CDA/CETESB, BDMEP
manual, IAG-USP).

## Resposta oficial SEMIL à ALESP — FEHIDRO 166/2019 (12/12/2026)

O PDF integral do Requerimento de Informação ALESP nº 246/2025 e resposta da SEMIL foi arquivado em `fehidro/ri-246-2025-resposta-semil-contrato-166-2019.pdf` (230 páginas; 19,6 MB), obtido do [Sistema Sem Papel da ALESP](https://sempapel.al.sp.gov.br/Arquivo/Documents/RI/RI2462025/624781-202506181503511222476YVKYD.pdf?identificador=3200300038003900390037003A00540052004100). A resposta trata do Processo SEI 001.00006578/2025-16 e incorpora pareceres de liberação de parcelas, o relatório municipal da 2ª etapa e parecer consolidado FEHIDRO.

Achados relevantes para lac-15, com data de referência explicitada (parecer consolidado de 03/06/2025):
- a Fundação Florestal acompanhou o contrato até agosto de 2024; depois, o Agente Técnico passou ao Consórcio LBR-COBRAPE-MMP;
- três parcelas FEHIDRO, total de R$ 268.200, foram pagas; a prestação de contas da terceira (R$ 40.660, recebida em 2022) permanecia pendente e condicionava a quarta parcela;
- o contrato da FEPAF foi interrompido sem produto final. O parecer registra falta de comprovação de uso de ao menos 80% da terceira parcela e indeferimento de pedido de dispensa para nova contratação;
- o parecer FEHIDRO de 2022 já apontava insuficiência da justificativa técnica dos 500 m. A avaliação de 2025 repete a pendência junto com correções do relatório e incorporação de anexos;
- o Relatório da 2ª Etapa anexado informa, nas páginas impressas 158–164 (pp. 160–166 do PDF completo), uso do solo com base em ortofotos de 2011 e 2021, total de 430,32 ha, descrição de quatro fragmentos e problemas ambientais. Não traz a geometria por setor da alternativa assimétrica, matriz de fragilidade e devolutiva da oficina, nem reconcilia o texto “165,03 ha”.

A [convocação municipal de 08/12/2026](https://www.saoroque.sp.gov.br/noticias/planejamento-e-meio-ambiente/sao-roque-realiza-audiencias-publicas-para-discutir-plano-de-manejo-da-mata-da-camara) informa os dias 9 e 16 de dezembro, às 18h, na Sala Ponto MIS, Centro Cultural Brasital. Em 2026-12-12, o primeiro registro de participação ainda precisa de conferência e a segunda data é futura. A análise canônica está em `eixos/analises/juridico-territorial/zona-de-amortecimento-e-revisao-rejeitada.md`. A lac-15 foi encerrada em 2026-12-13 com resposta parcial.

## Balanço das fontes em 2026-12-13

As notas de etapas anteriores preservam as datas da pesquisa. Para a situação atual, ver [registro com desfechos](../eixos/lacunas.yaml). As duas decisões de mérito do STF estão no acervo. O confronto do PDA e da RBCV quantificou as diferenças de desenho. O estudo não estima fração de proteção de mananciais, evolução climática local ou fluxo de visitantes. A comparação territorial com projetos rejeitados foi excluída.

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

- A [Lei municipal 5.053/2019, arts. 1º e 2º](../fontes_externas/legislacao/lei-5053-2019-conselho-gestor.pdf#page=1) está arquivada em quatro páginas. Também consta do expediente 204719, pp. 13–16. O número 5.059 é o do autógrafo. A lei cria o Conselho consultivo e permite que ele proponha medidas para o entorno e encaminhe recomendações registradas em ata. O Decreto 10.804/2026 traz a composição publicada em novembro. Conferir regimento e atas.
- O [SNUC](https://www.planalto.gov.br/ccivil_03/leis/l9985.htm) distingue delimitação e regras (art. 25), abrangência do plano (art. 27), conselho (art. 29) e conversão urbana (art. 49). O [Decreto 4.340/2002](https://www.planalto.gov.br/ccivil_03/decreto/2002/d4340.htm) disciplina aprovação do plano e participação. Verificar no Município eventual ato anterior e a competência para formalizar ou alterar a zona.
- A [Lei da Mata Atlântica, art. 11, I, b a d](https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2006/lei/l11428.htm) exige verificar vegetação e função ecológica. Na LC 39/2006, os arts. 11 e 12 tratam das áreas especiais em geral. A identificação e a descrição da AEIA 4 estão nos arts. 69, IV e 73, pp. 14 e 15. Confrontar a Carta VIII com o [mapa de zonas ambientais do PDA](../fontes_externas/pda-2019/Mapa_Anexo_8.3.1-1_Zoneamento_2019.pdf#page=1) e com os usos reais. A expressão do art. 6º, II, não define a zona do SNUC.
- A [Resolução CONAMA 428, art. 5º, I a III e § 1º](https://conama.mma.gov.br/?id=622&option=com_sisconama&task=arquivo.download) distingue impacto direto, localização na zona e a hipótese dos 2 km sem zona estabelecida. Evitar a inferência de que formalizar uma faixa de 500 m extinguiria toda proteção além dela. Avaliar a incidência da legislação de licenciamento em cada caso.

### Bibliografia auxiliar e fontes recuperadas em 2026-12-12

A [triagem de 122 referências](../territorio/fontes-za.json) identifica a lista de origem pelo SHA-256. A cópia privada do Word permanece intacta e fora do repositório. Os rótulos do índice são pistas. A conclusão de um estudo deve apontar a obra e a página verificadas. Nove referências seguem com acesso pendente após a recuperação pela Câmara. As referências recuperadas também pelo segundo catálogo têm remissões específicas. A aquisição inclui obras apontadas pelo catálogo da ref. 73, o contrato e a autorização do PNCP, o artigo de Leite e Rodrigues no SciELO e o inventário nas edições longa e sintética.

São **65 arquivos distintos**, 64 PDFs com 5.968 páginas e a planilha sobre unidades municipais. A ref. 88 já estava versionada com igual SHA-256. Outras 64 cópias estão em `fontes_externas/apoio-za/`, preservadas localmente, sem republicar em bloco material de terceiros com contatos pessoais. O manifesto aponta o catálogo pelo hash. Copiar as edições a partir dos editores em outra máquina com `ferramentas/fontes_za.py --obter` no Python do projeto. O programa valida os bytes antes de criar cada arquivo. Resposta vazia, versão diferente ou falta de acesso devem ser investigadas, sem sobrescrever uma cópia. Com `--ref 74 76 --buscar riacho` retorna páginas candidatas para leitura. O resultado de busca textual não substitui a imagem, sobretudo em digitalizações como a ata 52. O verificador sem argumentos confere disponibilidade, tamanho, assinatura e abertura de cada arquivo. Nenhuma das contagens implica leitura crítica de todas as páginas.

Priorizar o anexo cartográfico de 1982, as referências 3, 37 a 39 e 43 (SigRH) e a lei do PDA (58). As cópias das leis do parque e do Conselho foram localizadas no expediente 204719. A composição de novembro está na edição 1003 do Diário. A referência 53 é minuta de 2019. A 45 trata de educação ambiental. A 57 trata de campi universitários. A 60 aborda o Paranapanema e tem espelho da USP confirmado. A 86 é uma Carta VIII cuja versão deve ser confrontada com a publicação legal. A 117 traz no cabeçalho a Resolução SMA 7/2017. Os materiais da revisão urbanística rejeitada ficam apenas no grupo histórico.

### Ensaio de vegetação e drenagem

[DataGEO, ficha do Inventário Florestal 2020](https://datageo.ambiente.sp.gov.br/geoportal/catalog/search/resource/details.page?uuid=%7B9A45FE3D-C444-4E8D-AE3B-8037D38EF4B3%7D). Imagens 2017–2019, 1:10.000, unidade mínima de 0,1 ha. A resposta original do WFS 1.0.0 foi arquivada em `fontes_externas/inventario-sp/inventario-florestal-2020-entorno.geojson`. O manifesto inclui a consulta completa. Foram entregues 407 feições na janela em EPSG:4326. Usar apenas a classe D, excluindo formação pioneira com influência fluvial. O livro, ref. 115, p. 128, tabela 82, soma 14.296 ha de todas as formações em São Roque, 46,6% do município. A classe D, a janela e a faixa de medição são recortes diferentes.

O cruzamento usa o CNUC de agosto de 2025, vegetação e hidrografia do acervo municipal e limite municipal para garantir cobertura. O vetor de vegetação refere a carta 5.3.2.1-1 e imagem de 2016. Suas duas coleções reúnem 1.101 polígonos e cinco linhas. Somente os polígonos participam da área. Na grade UTM, os totais geométricos por coleção são 15.148,82 e 466,27 ha. Os atributos informam 15.145,72 e 467,33 ha. Essas diferenças e a procedência secundária exigem conferir os vetores originais. Não assumir o estágio legal da vegetação pelo atributo. Para drenagem, usar só as linhas unificadas, sem somar lagos ou inferir APP. O cadastro indica IGC 1978, SABESP 2017 e PDA 2019.

Rodar `ferramentas/comparar_matas.py` no ambiente virtual. O script confere assinaturas, contagem e identificadores do WFS, cobertura territorial, validade, somas e interseções. Projeção EPSG:31983, faixas externas de 0–500, 500–1.000, 1.000–2.000 e 2.000–3.000 m, com 512 segmentos por quadrante de arco. Medidas antes da simplificação visual. Para cada raio externo, a interseção dos vetores é recortada até esse raio. Contam-se separadamente as áreas das partes poligonais que também intersectam o parque em área positiva. Por isso uma ligação pode depender de trecho estreito ou do raio usado para o recorte. Os quadrantes repartem os resultados do anel adicional, sem exigir que a conexão inteira caiba no mesmo quadrante.

O ensaio de sensibilidade erode a interseção já limitada a 1 km. Recuam todas as bordas, inclusive a do recorte. A redução observada combina retração de superfície e eventual separação de partes. Os parâmetros de 5, 10 e 20 m não exprimem erro medido, corredor mínimo ou distância regulatória. A concordância espacial de mapas de datas e legendas diferentes não prova persistência até hoje. O teste da proposta verdadeira requer os traçados por trecho. Conferir alteração de cobertura, conectividade funcional, esforço amostral, sentido do fluxo, atividades dos moradores, medidas já obrigatórias e o benefício incremental de cada regra.

A leitura científica está no [estudo](../eixos/analises/juridico-territorial/zona-de-amortecimento-e-revisao-rejeitada.md). As refs. 74 e 76 e o guia 73_14 são associados ao mesmo tema. A divergência de famílias da ref. 74, p. 5, impede tratar o total como conciliado. A tabela do plano das pp. 124–126 foi conferida visualmente. Em nenhuma dessas fontes a riqueza observada no parque mede a distância de amortecimento.

O limite municipal preexistente tem 12.712 finais de linha CRLF no original local e LF no Git. A igualdade foi verificada byte a byte após normalização desses finais de linha em memória. O cálculo aceita apenas as duas assinaturas exatas. A reconstrução com os arquivos do Git produz a mesma tabela, geometria e figura.

### Conferência das lacunas e do entorno em 12/12/2026

O [segundo catálogo](../territorio/fontes-lacunas.json) distingue as 147 referências pelos números da bibliografia e registra a assinatura do Word. O texto auxiliar fica fora do acervo probatório. As 140 entradas de arquivo incluem 58 PDFs com 5.218 páginas, 38 páginas web ou descrições de serviços, dois resumos bibliográficos, dois metadados da SEMIL e 40 respostas WFS. Onze PDFs reaproveitam exemplares existentes. São **47 PDFs adicionais com 2.832 páginas**, incluindo quatro documentos recuperados por pesquisa complementar e um boletim do INMET. Treze respostas vazias têm bytes idênticos e consultas distintas. O manifesto registra as 129 cópias adicionais, com as assinaturas individuais no catálogo. A verificação técnica não implica análise integral de cada página.

A situação de cada referência indica a via encontrada. Após a consulta à Câmara há 13 endereços com acesso pendente, 21 páginas só triadas, seis referências fora do recorte e três com resumo. Ver as notas de cada entrada. Um endereço indisponível pode ter a mesma lei ou publicação em outra fonte. Os documentos relativos à revisão rejeitada ficam como histórico. A minuta municipal de 2019 não comprova a redação da LC 103/2020. Os metadados da Reserva da Biosfera e a carta estadual de mananciais não demonstram incidência no parque. O WFS do espaço datageowms não estava habilitado. Não se transportam para São Roque os limites de um estudo de Guarujá.

Com o Python da .venv, rodar `ferramentas/fontes_za.py --catalogo lacunas` e, para buscar no índice textual de PDFs, acrescentar `--ref 23 118 125 --buscar Conselho`. Nas pp. 6–8 do expediente 204719 é indispensável ler as imagens. Para recuperar ausentes usar `--obter`. Para as fontes somente em HTTP, inclusive a Câmara, conferir a procedência e usar também `--http-catalogado`. O programa exige os bytes e o SHA-256 do exemplar já catalogado. Isso identifica alterações, sem autenticar a primeira coleta HTTP. A rota HTTPS da Câmara retornou falha de certificado nesta sessão. Não desativar TLS. Guardar as cópias locais originais, especialmente serviços dinâmicos. O Git conserva os índices e agregados. Uma nova consulta ao serviço pode devolver outra edição e não substitui o instantâneo analisado.

#### Verificações por documento

- **Área**. O [expediente 204719, pp. 6–8](http://efw.camarasaoroque.sp.gov.br:8081/Sino.Siave/arquivo?Id=204719#page=6) reproduz a Lei 1.300/1982, art. 2º, e a Lei 2.499/1999, art. 1º, parágrafo único. Ambas trazem 1.278.903 m². Dividir por 10.000 resulta em 127,8903 ha. Na segunda lei, 52,85 alqueires. Tomar 53 alqueires de 2,42 ha daria 128,26 ha. A medida em metros quadrados dispensa essa aproximação. Frente aos 120,05 ha do relatório há diferença nominal de cerca de 7,84 ha, sem evidência de perda física. O anexo cartográfico citado em 1982 segue pendente.
- **Participação**. O mesmo expediente, pp. 13–16, traz a Lei 5.053/2019. A [edição 465, pp. 23–24](https://ecrie.com.br/Sistema/Conteudos/DiarioOficial/edicoes/306/404-1630d6428ff67d7e04f80245e92ed17908f8.pdf#page=23) permite identificar a nomeação de 2024. A [edição 1003, pp. 6–7](https://ecrie.com.br/Sistema/Conteudos/DiarioOficial/upload/ASS_u_306_13112026164721.pdf#page=6) contém a nova composição pelo Decreto 10.804 de 11/11/2026, publicado em 13/11. O art. 6º revoga o Decreto 10.329/2024. Não inferir vacância em dezembro nem regularidade de oitiva sem atas. A busca por Conselho Gestor no Diário também devolveu atos sobre fundos municipais nas edições de 06/11 e 04/12. São colegiados diferentes. Averiguar manifestação do COMDEMA nas matérias do art. 2º da Lei 2.499/1999.
- **Contrato**. Confrontar o [instrumento 074/2026 no PNCP, pp. 1–2](https://pncp.gov.br/pncp-api/v1/orgaos/70946009000175/contratos/2026/302/arquivos/1#page=1) e a [Portaria 891/2026, edição 1007, pp. 11–12](https://ecrie.com.br/Sistema/Conteudos/DiarioOficial/upload/ASS_u_306_19112026161410.pdf#page=11), que designa gestor e fiscal e revoga a Portaria 471. A Portaria DA 511/2026 na edição 992, p. 50, é outro expediente. Não confundir seu número com o processo 511/2026. Não localizar em um buscador não prova ausência de contratação, aprovação ou entrega.
- **Chuva**. A [p. 7 do boletim INMET de 2021](https://portal.inmet.gov.br/uploads/notastecnicas/BoletimSP_outono_prog_inv_2021.pdf#page=7) distingue 83726 (São Carlos), 83851 (Sorocaba) e A713/86907 (Sorocaba/Iperó). O boletim 21b é complementar à ref. 21. A janela de seis horas do CIIAGRO 112 e a curva IDF do SGB para o posto Mairinque têm finalidades distintas. Permanece a lac-11 para série local com metadados, cobertura temporal e falhas.
- **Fauna**. [Becker et al. (2010), p. 1 do PDF](https://www.amphibiatree.org/sites/amphibiatree.org/files/BeckerETAL2010.pdf#page=1) justificam conferir o tipo de ambiente reprodutivo e a ligação com a mata. As refs. 143 e 144 identificam o mesmo trabalho de 2007. Para ele e o de 2009 (146) há apenas registros e resumos do Europe PMC neste catálogo. Não derivar deles uma largura ou uma contagem de espécies locais.

#### Painel Verde

Rodar `ferramentas/conferir_painel_verde.py` e `ferramentas/teste_painel_verde.py --acervo`. Sem a opção, o teste cobre filtros, interseções, duplicação e consistência da tabela pública sem depender das cópias locais. A [tabela de resultados](../publico/dados/entorno/painel-verde.json) conserva quatro faixas externas, os quatro quadrantes do anel adicional e a parcela ligada. A [SEMIL](https://mapas.semil.sp.gov.br/server/rest/services/SIGAM/Painel_Verde/MapServer) define os temas e alerta sobre a posição na sede. O [serviço de autorizações](https://mapas.semil.sp.gov.br/server/rest/services/SIGAM/Painel_Verde_Autorizacao/MapServer) distingue a área de supressão da localização aproximada.

A ref. 39 guarda as URLs de cinco temas por oito anos a partir de 2019. Ano de 2026 parcial. Usar Ano_Referencia. Datas diárias vieram malformadas. Validar CRS, ano, retângulo, identificadores por resposta e quantidade recebida. A janela em EPSG:4326 inclui 407 feições, das quais seis têm Ref_Geo igual a 1. Entre as demais, uma autorização tem posição aproximada. Restam 400 para o recorte, inclusive áreas fora de 3 km. Conservação e manejo não retornou feições. A seleção não resolve imprecisões residuais. Não interpretar ausência como inexistência de pressão.

Cruzar em EPSG:31983 com o mesmo polígono do CNUC e as geometrias não simplificadas de comparar_matas.py. Interseção de área positiva, união geométrica dentro de cada tema e depois entre temas, sem usar o campo AreaHA. Contagens são de feições, que podem atravessar faixas. O corte de 1 m² é apenas controle de sensibilidade da contagem. Na mata comum, 1.064,5 m² de interseção de autuações e reparações não podem ser somados duas vezes. A união alcança 3.303 m², dos quais 470,8 m² na parcela ligada. As casas decimais servem para reproduzir o cálculo. Não indicam acurácia de campo. Cruzamento administrativo não determina saldo de cobertura, APP, infração, compensação cumprida, rota funcional ou benefício comprovado. Não expor localizações individuais no portal.

Em uma nova consulta a ordem das feições e o identificador transitório do GeoServer variaram. A opção `conferir_painel_verde.py --consultar` confere as 40 respostas em memória e compara a simulação com o JSON publicado, sem escrever. A assinatura de conteúdo ordena os objetos JSON e a lista de feições, omitindo só o campo id externo de cada feição. Preserva duplicatas, propriedades, coordenadas, CRS e totais. O SHA-256 dos bytes permanece como controle das cópias originais. Mudança de conteúdo interrompe a comparação e exige análise de nova edição.

## Câmara Municipal de São Roque em 12 e 13/12/2026

A [Câmara](https://www.camarasaoroque.sp.gov.br/) indica o endereço sugerido como acesso a processos internos. A pesquisa usou a [consulta pública Cittatec](https://legislativo.camarasaoroque.sp.gov.br/portal-legislativo/proposicoes/consulta?cliente=cmsaoroque), o [acervo Siave](http://efw.camarasaoroque.sp.gov.br:8081/Sino.Siave/) e o Diário Oficial. O filtro anual de 1982 no Cittatec retornou 230 decretos e decretos legislativos, sem a lei procurada. A busca textual em 72 PDFs de atas da Câmara de 2026, com 314 páginas, não recuperou uma ata de audiência do plano. Essa consulta não cobre atas do Executivo, do Conselho Gestor nem digitalizações sem texto pesquisável.

O [catálogo da Câmara](../territorio/fontes-camara.json) contém origens, edições, identificadores e SHA-256 de 43 PDFs, 759 páginas. Dez originais novos no manifesto, seis iguais a cópias já versionadas e 27 cópias locais de apoio. Evitar a republicação em bloco de autos com contatos pessoais. Com o Python da .venv, executar `ferramentas/fontes_za.py --catalogo camara`. Para as fontes pesquisáveis, acrescentar `--ref 269122 --buscar Etapa`. Para recuperar ausentes, usar `--obter`. Para origens HTTP, revisar a URL do catálogo e usar também `--http-catalogado`. A assinatura limita a recuperação à edição conhecida. Os links do Cittatec com o atributo `acesso` levam ao visualizador da opção Texto Original e exigem baixar ali a cópia. Revalidar localmente. A verificação binária não equivale a leitura crítica integral.

### Leis, participação e financiamento

- As digitalizações da [Lei 1.300/1982, p. 1](../fontes_externas/legislacao/lei-1300-1982-estacao-ecologica.pdf#page=1), [Lei 2.499/1999, pp. 1–2](../fontes_externas/legislacao/lei-2499-1999-parque.pdf#page=1) e [Lei 5.053/2019, pp. 1–4](../fontes_externas/legislacao/lei-5053-2019-conselho-gestor.pdf#page=1) permitem consultar os atos separados do expediente 204719. A cópia 76596 tem uma página. O mapa mencionado pelo art. 2º ainda precisa ser obtido.
- **Lac-05 fechada.** [LC 82/2015, pp. 1–3](../fontes_externas/legislacao/lc-82-2015-regularizacao-aeis.pdf#page=1) sobre regularização em AEIS. [Lei 4.988/2019, p. 1](../fontes_externas/legislacao/lei-4988-2019-credito-suplementar.pdf) e [Decreto 9.059/2019, p. 1](../fontes_externas/legislacao/decreto-9059-2019-credito-suplementar.pdf) sobre o mesmo crédito suplementar.
- **Lac-10 fechada para o texto.** [Índice da LC 103/2020](lc-103-2020.md). Cittatec 157246 e Siave 139874 têm os mesmos pixels na imagem principal de cada uma das 50 páginas. Conferir a lei no fac-símile. O autógrafo tem outra paginação. Buscar na Prefeitura o mapa que acompanhou a promulgação e o processo de aprovação. O art. 11 remete a ele.
- A [ata de 05/09/2018, fl. 56, PDF p. 2](http://efw.camarasaoroque.sp.gov.br:8081/Sino.Siave/arquivo?Id=155513#page=2) registra a questão dos eventos hídricos junto à Secretaria de Agricultura e Abastecimento. A resposta sobre o perímetro da subzona é evidência do debate. Faltam a planta apresentada, a localização confirmada e dados de fluxo. Conferir também o Manancial da Boa Vista, relatório técnico [[p.37]] e [[p.38]]. O [Decreto 10.498/2025, Diário 682, pp. 21–22](https://ecrie.com.br/Sistema/Conteudos/DiarioOficial/edicoes/306/187-1650b978a12776bc9506c6404e35bf68447e.pdf#page=21), Cittatec 177269, prevê permissão de uso até 31/12/2025. Para alegar prorrogação em 2026 obter o instrumento bilateral. Não presumir identidade entre as áreas.
- A [Lei 5.505/2022, art. 2º, II, p. 2](http://efw.camarasaoroque.sp.gov.br:8081/Sino.Siave/arquivo?Id=221268#page=2) especifica R$ 70.460 do convênio FEHIDRO 2018-SMT-COB-245. Os R$ 362.203,21 abrangem várias destinações. Isso não comprova execução de despesa. Na [resposta ao Requerimento 116/2023, p. 1](http://efw.camarasaoroque.sp.gov.br:8081/Sino.Siave/arquivo?Id=269122#page=1), a Divisão do Meio Ambiente relatou em 26/09/2023 que o contrato 166/2019 estava na etapa 3 e havia exigências técnicas. Evitar atribuir a essas exigências um conteúdo específico sem o parecer.
- [Ofício Presidente 511/2026](https://legislativo.camarasaoroque.sp.gov.br/citta/portal-legislativo/proposicoes/texto-original/184302?cliente=cmsaoroque) trata do orçamento. Procurar separadamente o processo administrativo 511/2026 do manejo. O [Requerimento 141/2026](https://legislativo.camarasaoroque.sp.gov.br/citta/portal-legislativo/proposicoes/texto-original/186199?cliente=cmsaoroque) pede informações sobre a revisão rejeitada. Não demonstra influência sobre o desenho da zona.

### Reconstrução da subzona e conflito entre as cartas

O [processo do PLC 1/2019](http://efw.camarasaoroque.sp.gov.br:8081/Sino.Siave/Documentos/Documento/116171) contém o relatório e 19 mapas recuperados. A [carta 126213](../fontes_externas/pda-2019/Mapa_Anexo_8.3.1-1_Zoneamento_2019.pdf) coincide byte a byte com a do repositório. Em `ferramentas/comparar_matas.py`, `subzona_pda.py` confere a edição, a grade e os anéis. Quatro preenchimentos RGB (76, 230, 0) correspondem às subzonas da classe. Um único polígono tem interseção de área com a unidade do CNUC. SIRGAS 2000 UTM 23S, seis marcas por eixo, maior resíduo 2,02 m e maior diferença nos cantos 3,17 m. São controles internos. Um trecho de retorno de 84,77 m no caminho original vira linha sem área em `make_valid`. A diferença de área para o anel e a diferença simétrica para `buffer(0)` devem ser inferiores a 0,001 m². Preservar o PDF original.

No [relatório, pp. 120–122](../fontes_externas/pda-2019/pda-2019-texto-integral.pdf#page=120), a subzona local mede 264,13 ha. No PDF ajustado, 264,26 ha. No vetor reconstruído do portal, 264,27 ha. Interseção de 261,78 ha, 2,48 ha exclusivos da carta e 2,50 ha exclusivos do vetor. Interseção sobre união de 98,13%. São representações relacionadas. Não validam de forma independente o zoneamento inteiro. A avaliação conjunta está abaixo, com desfecho parcial na lac-04.

A parcela da carta além de 500 m tem 51,15 ha no NO, ante 51,63 ha no vetor. A parte ligada na faixa de 500 a 1.000 m corresponde a 36,28 ha dos 37,43 ha ligados do quadrante, já incluídos nos 101,31 ha do conjunto. Conferir [resultados e recuos](../publico/dados/entorno/faixas.json). A medição da drenagem abrange a porção da subzona além de 500 m. Nesta edição os 1,19 km estão integralmente entre 500 m e 1 km. A simulação aberta do mapa mostra a drenagem até 1 km. Não inferir direção nem vazão.

A galeria inclui a carta hidrográfica 126196 e as cartas de fragilidade potencial 126211 e emergente 126212. No [arquivo 126211](../fontes_externas/pda-2019/camara-7-3-1-1-fragilidade-potencial.pdf) as linhas Média e Forte estão invertidas em relação ao relatório, p. 112. Em `conferir_fragilidade_pda.py`, a edição da Câmara usa a própria grade e uma máscara sobre a legenda interna, fora da superfície municipal. A 288 dpi, as cinco cores representam aproximadamente 10,45%, 19,08%, 54,76%, 15,69% e 0,01% dos pixels classificados. A discrepância da classe Fraca persiste. A classificação por trecho requer os códigos da camada de origem e chave da legenda.

## Imagens de 2026 para a vistoria do noroeste

Em 13/12/2026 foram incorporados três recortes de pixels nativos de duas datas. A [documentação do teste](passagens-noroeste.md) e o [catálogo das cenas](../territorio/cenas-noroeste.json) identificam produtos, transformações, licenças e limites. A consulta remota de controle reproduziu todas as amostras de CBERS e Sentinel dos recortes locais. A categoria automática de vegetação do Sentinel não demonstra mata nativa ou passagem de uma espécie. As novas fontes orientam a vistoria da lac-15.

## Faces IBGE e leitura da paisagem em 2026-12-13

Os cinco originais municipais em `ibge-faces/` foram extraídos sem edição do [ZIP estadual do IBGE](https://geoftp.ibge.gov.br/recortes_para_fins_estatisticos/malha_de_setores_censitarios/censo_2022/base_de_faces_de_logradouros_versao_2022_censo_demografico/shp/SP_faces_de_logradouros_2022_shp.zip). Preservar em modo binário. O [protocolo de análise](alcance-matas.md) separa proximidade de vias, continuidade de vegetação e zoneamento de 2006. A [LC 9/1998 consolidada](https://legislacaodigital.com.br/SaoRoque-SP/LeisComplementares/9-1998?Export=Pdf) e a [Lei estadual 18.379/2025](https://www.al.sp.gov.br/repositorio/legislacao/lei/2025/lei-18379-23.12.2025.html) entram por URL em normas.yaml. A consulta ao texto consolidado do CONPREHA foi possível via índice web. O servidor bloqueou a transferência direta com HTTP 403. Não há cópia local dessa lei no manifesto.

## Patrimônio e paisagem em 2026-12-13

A pasta `fontes_externas/patrimonio/` conserva a lista T do IPHAN de maio de 2026, três páginas de diários estaduais relativas ao processo da Brasital e duas cópias da Carta VIII de 2006. A cópia Emenda 09 é idêntica à referência 86, antes somente no apoio bibliográfico. O [método cartográfico e documental](patrimonio-e-mata.md) indica os registros, hashes, diferenças de edição e limites do CNEFE. O cadastro municipal completo de endereços do IBGE não é republicado. Somente os quatro equipamentos usados no teste entram na reprodução.

## APTA e julgamento do STF em 2026-12-13

O [boletim de 2025](../fontes_externas/referenciais/apta-sao-roque-vinhedos-2025.pdf#page=9) documenta o CAVE na APTA. O ano impresso na capa difere do ano que consta no nome do arquivo remoto. Ver [método, comparação entre mapas e controles](patrimonio-e-mata.md).

O servidor do STF recusou a coleta direta nesta sessão. Foram preservados os inteiros teores publicados pela CNI, [ADPF 747/DF, p. 46](../fontes_externas/legislacao/stf-adpf-747-merito-2021.pdf#page=46) e [ADPF 749/DF, pp. 50–51](../fontes_externas/legislacao/stf-adpf-749-merito-2021.pdf#page=50). As sequências de páginas e os extratos de ata foram conferidos. A [publicação do STF](https://portal.stf.jus.br/noticias/verNoticiaDetalhe.asp?idConteudo=478437&tip=UN) distingue o julgamento integral do parcial. A conclusão se baseia nos dispositivos dos acórdãos. A verificação não incluiu validação criptográfica das assinaturas. As três URLs e as somas SHA-256 constam do [manifesto](../fontes_externas/MANIFESTO.json).

## Conferência das reconstruções em 2026-12-13

Executar `ferramentas/conferir_reconstrucoes.py` no ambiente do projeto para obter [as medidas](../publico/dados/entorno/reconstrucoes.json). A opção `--testar` reproduz o resultado sem sobrescrever. Os quatro arquivos de entrada são conferidos por SHA-256. O cálculo lê as linhas das pinturas com preenchimento par-ímpar e exclui os símbolos das legendas. Os polígonos de cada cor são reunidos antes de comparar áreas em SIRGAS 2000 UTM 23S. Usa-se a grade impressa do PDA. Para a RBCV assume-se grade linear pelas marcas de 47° e 46° O e de 23°, 24° e 25° S. Esses pressupostos não certificam datum nem precisão do levantamento.

A interseção dividida pela união nas nove classes do PDA varia de 97,09% a 99,33%. Diferenças simétricas não devem ser somadas entre classes, pois uma troca de classe pode aparecer em ambas. A carta do projeto de 2019 não certifica o anexo promulgado. A área da carta de zoneamento não substitui o quadro da carta de fragilidade.

Na RBCV, os núcleos coincidem em 74,24% pelo mesmo critério. Para a linha externa, a 1 cm por 13 km, testou-se uma tolerância gráfica de 500 m (cerca de 0,38 mm no papel), independente da proposta de ZA. Mediram-se 1.167,30 km do desenho da carta fora dessa vizinhança do vetor e 1.252,04 km no sentido inverso. Essas divergências incluem efeitos de ajuste e generalização. Não permitem concluir qual traçado está correto no terreno. O vetor só traz núcleos e linhas. Não se imputaram as demais classes da legenda. A camada é contexto regional e foi excluída da medição por ponto.

## Boa Vista, APTA e Alagados do Carmo em 2026-12-13

O [catálogo](../territorio/fontes-aguas.json) preserva os hashes dos três DOCX de pesquisa e agrupa 312 entradas (115, 107 e 90) em 269 endereços e uma referência sem URL usada em dois índices. Dos endereços, 116 tiveram cópia nova e 45 já tinham cópia. Outros 69 ficaram só no índice, 38 falharam por HTTP, TLS ou tempo de resposta e um foi excluído por se referir à Serra da Canastra. Há ainda 39 arquivos complementares, inclusive consultas oficiais e o expediente 204719 já arquivado. Contar os 200 arquivos não equivale a validar cada alegação dos textos de partida.

Usar `fontes_za.py --catalogo aguas` para conferir os hashes e a contagem de páginas. `--obter` tenta recuperar cópias ausentes, sem sobrescrever uma edição arquivada. Consultas dinâmicas podem mudar. Os originais em `aguas/` entram no manifesto com `07_fontes_externas.py --manifesto --versionados` depois de adicionados ao Git. Páginas de consulta ficam como bytes inertes. As cópias em `apoio-za/` ficam locais conforme D21, inclusive o DO 785 e o expediente que contêm dados de terceiros. Ver [Lei Orgânica e fontes sobre a APTA](patrimonio-e-mata.md).

### Reprodução

Executar `aguas.py` no ambiente do projeto para gerar [dados](../publico/dados/entorno/aguas.json) e [figura](../publico/dados/entorno/aguas.svg). A opção `--testar` refaz os cálculos sem salvar. Os arquivos necessários ao cálculo independem do acervo auxiliar ignorado pelo Git. Usar `05_gis.py --vetores` para a camada de consulta.

- Distância mínima entre polígonos em EPSG 31983. A consulta por OBJECTID 1910132 ao SIGAM da SEMIL é a referência da APA. A interface WFS devolveu uma feição apesar de anunciar zero. O controle teve a mesma distância e 36,45 m² de diferença simétrica entre as geometrias. O terceiro controle isolou POLIGONO_APA do vetor anterior, com 4.791,50 m. O território municipal mede 30.701,55 ha nesta base. Não usar como denominador dos dados tabulados de outra carta.
- Os dois recortes estaduais cobrem o município sem sobreposição ou vazio maior que 1 m² em cada base. A diferença simétrica na unidade 06 é de 3.423,04 ha. A imagem das delimitações de mananciais tem 1.600 × 1.900 pixels em cada consulta. O retângulo dos pixels visíveis da primeira não toca a cidade e a segunda é transparente. Esse teste de imagem não resolve vigência, escala ou completude de um ato. Os cruzamentos da Estrada do Carmo são interseções geométricas de linhas de duas bases, sem sentido de fluxo.
- CIIAGRO 112. Os parâmetros POST e as respostas das 28 consultas estão no catálogo. De 323 meses até novembro de 2026, 218 têm valor mensal utilizável, 48 não têm linha e 57 têm todos os campos zerados sem dias. A consulta diária de 2004 em diante cobre 170 meses, 157 deles completos. As somas dos dias presentes conferem com os totais publicados dentro de 0,01 mm nos 170 meses. Concordância entre séries derivadas do mesmo posto não preenche dias ausentes. A resposta de dezembro de 2026 foi excluída pelo corte. As máximas são as observadas.

## Licenciamento 2025–2026, Morro do Saboó e imagens ao nível do solo em 2026-12-13 (D25)

O [catálogo D25](../territorio/fontes-d25.json) preserva os hashes dos três DOCX de pesquisa (`Proteção Jurídica_ Mata da Câmara.docx`, `Proteção do Morro do Saboó.docx` e `Street View na Conservação Urbana.docx`) e organiza as referências extraídas sem copiar os textos Word para o projeto. As fontes primárias verificadas sem dados pessoais privados ficam versionadas em `fontes_externas/d25/` (10 arquivos no manifesto: Lei 15.190/2025, Resolução CETESB 017/2026/P, voto na AP 618/STF, Leis Estaduais 17.348/2021 e 17.892/2024, estudo florístico do IFSP sobre São Roque e Área III Guaçu-Saboó, LDA 9.610/1998, LGPD 13.709/2018, políticas do Google Street View e sondagem ao vivo da API Panoramax em 2026-12-13). Quatro arquivos auxiliares com dados de terceiros ou grande porte ficam locais em `fontes_externas/apoio-za/d25/` (fora do Git, conforme D21).

Usar `fontes_za.py --catalogo d25` para validar assinaturas e páginas, e `entorno_d25.py` (`--testar`) para reproduzir [d25.json](../publico/dados/entorno/d25.json) e [saboo.svg](../publico/dados/entorno/saboo.svg). Ver [estudo técnico D25](d25-juridico-saboo-streetview.md).

## Cartas vigentes do PMD 2006 em 2026-12-14

O titular do projeto trouxe uma série arquivística de 13 itens (`cartas_vigente_2006/`,
hashes no [manifesto](../fontes_externas/MANIFESTO.json)): 11 pranchas PDF e 2
KMZ, datados de 2006 e atribuídos à consultoria Ambiente Urbano para a Prefeitura.
As folhas se apresentam como produto do processo de revisão do Plano Diretor de
1998, que resultou nas LCs 39/40/41. **A presença nessa série, a data no carimbo
e a publicação posterior sob “MAPAS VIGENTES” não autenticam por si só que cada
prancha seja o anexo cartográfico promulgado de uma dessas leis**; a edição e as
emendas aprovadas precisam de cotejo com exemplar oficial autenticado ou resposta
formal da Câmara/Prefeitura. Até lá, as folhas são cópias oficiais/de conferência
de valor contextual, não certidão de limites cadastrais. Os derivados norte-up
apresentados abaixo facilitam a leitura, mas não alteram essa qualificação.
A Carta XI se intitula "Revisão do Plano Diretor de São Roque de 1998" (escala
1:10.000, base IGC 1979 + vistoria de campo 1998). O texto das pranchas tem
codificação de fonte CAD parcialmente ilegível na camada de texto; a leitura
fiel exige a PNG/PDF, não o texto extraído.

| Carta | Conteúdo declarado na prancha |
|---|---|
| I | Convenções e legenda das macrozonas (área de ocupação controlada, severas restrições) |
| II | Macrozona Ambiental — Sede |
| III | Macrozonas — mosaico geral com grade UTM |
| IV | Macrozonas de Consolidação Urbana — Perímetro São Roque: Zonas Urbanas (versão modificada; 1:10.000) |
| V | Macrozonas de Consolidação Urbana — Perímetro Mailasqui: Zonas Urbanas (1:5.000) |
| VI | Macrozonas de Consolidação Urbana — Perímetro São João Novo: Zonas Urbanas (Emenda 30; 1:5.000) |
| VII | Macrozonas de Consolidação Urbana — Perímetro Canguera: Zonas Urbanas (revisão; 1:10.000) |
| VIII | AEIAs — Áreas de Especial Interesse Ambiental (AIEA 1 Alto da Serra, AEIA 2…) |
| IX | Sistema viário — vias arteriais (existente, duplicada, proposta) |
| X | Sistema viário — Mailasqui |
| XI | Sistema viário — Canguera (2006; revisão do Plano Diretor de 1998) |

**Ressalva de edição jurídica.** A Prefeitura atualmente reúne a série sob “MAPAS VIGENTES” e identifica VIII como “Emenda 09”, IX como “Emenda 12” e VI como “Emenda 30”, além de publicar separadamente as LCs 39/2006 e 40/2006 como vigentes. Essa página estabelece publicação e identificação municipal atual, mas não declara que cada PDF da coleção seja o anexo cartográfico autenticado/promulgado da lei de 2006. Os hashes confirmam identidade entre a cópia baixada e a arquivada, não o vínculo normativo. Até cotejo dos anexos autenticados ou resposta formal da Câmara/Prefeitura, tratamos as pranchas como **cópias oficiais de conferência do conjunto municipal “Mapas Vigentes”**, não como substituto do texto legal ou da edição promulgada. Fontes: [página municipal de consulta](https://www.saoroque.sp.gov.br/servicos/consulta-publica-revisao-plano-diretor) e [Carta VIII, Emenda 09, servida pela Prefeitura](https://www.saoroque.sp.gov.br/arquivos/carta_viii_%28p_aei%29_emenda_09_21102031.pdf).

Conferências feitas: `cartaVIII.pdf` é byte-idêntica à cópia já arquivada em
`patrimonio/carta-viii-2006-lakehouse.pdf` (SHA-256); a edição de Emenda 09
baixada do site da Prefeitura (`patrimonio/carta-viii-2006-emenda-09.pdf`)
permanece registro distinto. Os dois KMZ da pasta têm conteúdo KML idêntico aos
originais rastreados em `geodados/kmz/` (`PMD2006 - Zoneamento.kmz` ≡
`zoneamento-pmd2006-vigente.kmz`, geometria e nomes dos 14 polígonos iguais —
diferem só pela regravação no Google Earth Pro 7.3.7.1327; setores CD2022
≡ `setores-censitarios-ibge-cd2022.kmz`, 188 placemarks). Não exigem conversão
nova; os GeoJSON derivados permanecem válidos.

Confronto espacial (EPSG:31983, polígono federal CNUC 5060.35.3845 = 120,05 ha):
o parque está **integralmente contido** na feição ZUE — Desenvolvimento
Turístico do zoneamento do PMD 2006, nas duas representações do acervo (camada
curada `zoneamento-pmd2006-vigente.geojson`, 31 feições, e conversão do KMZ,
30 feições; interseção 120,05/120,05 ha, `contains` verdadeiro). Isso
quantifica o que o estudo da zona de amortecimento já registrava pela lei
(o art. 91 da LC 40/2006 inclui a Mata da Câmara entre os destinos do ZUE de
interesse turístico): o zoneamento municipal vigente **não** designa a área do
parque como preservação — a proteção decorre do ato de criação (Lei 2.499/1999),
do regime SNUC e do regime do bioma. O confronto não certifica divisas
cadastrais.

Regra de leitura reforçada: afirmações de zoneamento citam o conjunto vigente
(PMD 2006/LC 40/2006 + estas cartas), nunca os mapas da revisão rejeitada — as
pranchas 8 e 9 do Anexo III e o `zoneamentos-pl-2026-rejeitado.geojson`
(removido do portal em 09/12/2026) permanecem como registro do processo
rejeitado.

### Carta I orientada ao norte (derivado de leitura) em 2026-12-14

![Carta I norte-up — macrozoneamento ambiental de São Roque, cópia cartográfica de conferência de 2006. A renderização não substitui a fonte.](../publico/dados/cartas/carta-I-macrozoneamento-ambiental-norte-up.png)

[Prancha integral original, PDF](../fontes_externas/cartas_vigente_2006/carta%20I.pdf#page=1).

A folha da Carta I (`fontes_externas/cartas_vigente_2006/carta I.pdf, p.1`;
2384×1684 pt, `/Rotate 0`) tem o **bloco do mapa desenhado girado 90° horário
dentro da folha**, com carimbo e legenda horizontais. Prova por três vias
independentes:

1. Grade UTM impressa: os eastings `E = 274.000…298.000` crescem para baixo da
   folha e os northings `N = 7.384.000…7.410.000` crescem para a direita — o
   norte aponta para a direita da folha. Regressão rótulo↔linha vermelha:
   17,638 m/pt nos dois eixos (resíduo ≤ 2,2 m) — escala 1:50.000, como no
   carimbo.
2. Rótulos de divisa caem nos quadrantes reais quando a folha é girada 90°
   anti-horário: Ibiúna a S/SO, Mairinque a O, Araçariguama a N, Itu a NO,
   Itapevi a L/NE, Vargem Grande Paulista a SE — o conjunto confere com a
   caracterização oficial da Prefeitura (limítrofes: Mairinque, Itu,
   Araçariguama, Itapevi, Vargem Grande Paulista, Cotia e Ibiúna).
3. O contorno municipal oficial (SIRGAS 2000, EPSG:31983,
   `fontes_externas/geodados/geojson/territorio-municipal.geojson`, bounds
   E 274.627–296.740 / N 7.382.542–7.409.302) sobreposto à folha girada coincide
   com o desenho da prancha em todo o perímetro; o polígono federal do parque
   (CNUC 5060.35.3845) cai exatamente na gleba desenhada.

Derivado de leitura, regenerável, **não substitui o original** (fontes intocadas):
`documentos_processados/mapas/carta-I-macrozoneamento-ambiental-norte-up.pdf` —
bloco do mapa girado 90° anti-horário (norte para cima, leste à direita) +
carimbo/legenda mantidos horizontais + seta "N.M." recolocada girada no mesmo
lugar (ela fora desenhada junto com o bloco do mapa e ficaria apontando para a
direita após o corte). Geração por pymupdf `show_pdf_page` (vetor e texto
preservados: 448 palavras do original + 1 do rótulo recolocado), metadata
declara a derivação. Conferências: `carta-I-macrozoneamento-ambiental-norte-up-conferencia-territorio.png`
(contorno oficial + parque sobre a prancha girada) e
`carta-I-macrozoneamento-ambiental-norte-up-leitura-parque.png` (cartão da
gleba com a legenda).

Leitura territorial que o giro escondia: no macrozoneamento ambiental de
2005/2006 (Carta I), a gleba da Mata da Câmara está classificada na classe
**"Área com Severas Restrições a Ocupação"** — a mais restritiva da prancha —
na borda leste da mancha "Área Urbana" (sede). Coerente com a UC criada em 1999
(Lei 2.499/1999) e útil na defesa contra propostas de expansão urbana sobre a
gleba; o contraste com o ZUE — Desenvolvimento Turístico da LC 40 (que não
designa a gleba como preservação) permanece o registrado na seção acima. A
leitura de classe é visual (camada de texto CAD parcialmente ilegível) e o
cartão de leitura é o registro.

### Carta III orientada ao norte (derivado de leitura) em 2026-12-14

![Carta III norte-up — macrozonas de uso e ocupação, cópia cartográfica de conferência de 2006. A renderização não substitui a fonte.](../publico/dados/cartas/carta-III-macrozonas-uso-ocupacao-norte-up.png)

[Prancha integral original, PDF](../fontes_externas/cartas_vigente_2006/Carta%20III%20%28P_Macrozonas%29.dwg%20alterado-Layout1.pdf#page=1).

A orientação norte-up facilita a leitura, mas não resolve as dúvidas de versão promulgada descritas acima. Mesmo tratamento aplicado à Carta III — "MACROZONAS DE USO E OCUPAÇÃO —
PERÍMETROS URBANOS E RURAL" (`fontes_externas/cartas_vigente_2006/Carta III
(P_Macrozonas).dwg alterado-Layout1.pdf`, p.1; 2976×1786 pt, `/Rotate 0`;
carimbo: projeto Plano Diretor 2005/Revisão de 1998, data 2006, escala
1:50.000, desenhista Wolfenberg, base IBGE 1973 + vistoria de campo 1998 +
fotos aéreas 1994/2001/2005). A folha também tem o **bloco do mapa girado 90°
horário**, com legenda e carimbo horizontais na coluna direita. Prova:

1. Grade UTM impressa: eastings `E = 274.000…298.000` (13 rótulos, coluna em
   x≈2092) crescem para baixo da folha e northings `N = 7.384.000…7.410.000`
   (14 rótulos, desenhados girados junto com o mapa) crescem para a direita.
   Linhas vermelhas a cada 114 pt = 2.000 m → 17,545 m/pt nos dois eixos
   (≈ 1:49.700 impresso, 1:50.000 nominal). Os rótulos E, horizontais na folha,
   ficam verticais no derivado (leitura de baixo para cima no topo) e os
   rótulos N ficam horizontais à direita — mesmo aspecto aceito na Carta I.
2. Rótulos de divisa nos quadrantes reais após giro 90° anti-horário: Itu a NO,
   Araçariguama a N/NE, Mairinque a O, Itapevi a L, Vargem Grande Paulista a SE
   (único na camada de texto: "VARGEM" em E≈292.200/N≈7.389.200) e Ibiúna a S —
   o mesmo conjunto e disposição validados na Carta I.
3. Contorno municipal oficial (EPSG:31983, `territorio-municipal.geojson`,
   bounds E 274.627–296.740 / N 7.382.542–7.409.302) sobreposto ao derivado
   coincide com o desenho da prancha em todo o perímetro; o polígono federal do
   parque (CNUC 5060.35.3845) cai exatamente na gleba desenhada.

Derivado de leitura, regenerável, **não substitui o original** (fontes
intocadas): `documentos_processados/mapas/carta-III-macrozonas-uso-ocupacao-norte-up.pdf`
(2562×2200 pt) — bloco do mapa (corte em x=2200, que inclui a linha de moldura
compartilhada com a caixa de legenda em x=2196,6) girado 90° anti-horário +
carimbo/legenda horizontais alinhados ao topo + borda esquerda da caixa de
legenda redesenhada (a linha compartilhada virou o topo da moldura do mapa) +
seta "N.M." recolocada girada no mesmo lugar: na folha ela é uma rosa de eixo
horizontal (apex em x 2612,8; pontas decorativas y 1268,6–1324,4; rótulo "N.M."
como geometria CAD em x 2614–2620) apontando para o norte da grade impressa, e
no derivado aponta para cima. Geração por pymupdf `show_pdf_page` (vetor e
texto preservados: 269 palavras do original, sem perdas), metadata declara a
derivação. Conferências: `carta-III-macrozonas-uso-ocupacao-norte-up-conferencia-territorio.png`
e `carta-III-macrozonas-uso-ocupacao-norte-up-leitura-parque.png`.

Leitura territorial (uso e ocupação, distinta do macrozoneamento ambiental da
Carta I): a gleba da Mata da Câmara está **integralmente na Zona de
Urbanização Específica — Desenvolvimento Turístico** (amostragem de cor em 9
pontos da gleba contra as amostras da legenda: 9/9; confirmada visualmente), na
faixa de ZUE-DT que acompanha o eixo SP-270/ferrovia a nordeste da mancha
vermelha da Macrozona de Consolidação Urbana (Perímetro São Roque). Pela nota
da própria prancha ("Fazem parte do Perímetro Urbano a Macrozona de
Urbanização Específica e a Macrozona de Consolidação Urbana"), a gleba é
perímetro urbano por ZUE, fora dos quatro perímetros de consolidação (São
Roque, Mailasqui, São João Novo, Canguera). As duas pranchas de 2006, lidas
juntas, dão o quadro completo: **uso turístico-urbano designado (Carta III,
ZUE-DT) + severa restrição ambiental à ocupação (Carta I)** — nenhuma das duas
designa a área como preservação, que decorre do ato de criação (Lei 2.499/1999)
e dos regimes SNUC/bioma. O achado é coerente com o confronto vetorial da seção
acima (120,05 ha contidos na feição ZUE-DT) e não certifica divisas
cadastrais.

### Carta VIII orientada ao norte (derivado de leitura) em 2026-12-14

![Carta VIII norte-up — áreas de especial interesse, derivado visual da prancha integral do acervo municipal. Não corresponde à cópia Emenda 09.](../publico/dados/cartas/carta-VIII-aeias-interesse-ambiental-norte-up.png)

[Prancha integral original, PDF](../fontes_externas/cartas_vigente_2006/cartaVIII.pdf#page=1) · [Carta VIII Emenda 09 servida pela Prefeitura](https://www.saoroque.sp.gov.br/arquivos/carta_viii_%28p_aei%29_emenda_09_21102031.pdf).

Mesmo tratamento aplicado à Carta VIII — "ÁREAS DE ESPECIAL INTERESSE"
(`fontes_externas/cartas_vigente_2006/cartaVIII.pdf`, p.1; 2383,9×1683,8 pt,
`/Rotate 0`; carimbo: projeto Plano Diretor 2005/Revisão de 1998, data 2006,
escala 1:50.000, desenhista Wolfenberg, base "BGE 1973" e "VISTORIA DE CAMO
1996" (sic — provavelmente IBGE/campo, como impresso) + fotos aéreas
1994/2001/2005). A folha tem o mesmo **bloco do mapa girado 90° horário** das
Cartas I e III, com legenda e carimbo horizontais na coluna direita — e o texto
CAD está legível (712 palavras). Prova:

1. Grade UTM impressa: eastings `E = 274.000…298.000` (13 rótulos, coluna em
   x≈1791) crescem para baixo da folha e northings `N = 7.384.000…7.412.000`
   (15 rótulos, linha em y≈1594) crescem para a direita. Linhas vermelhas a
   cada 113,4 pt = 2.000 m → 17,64 m/pt nos dois eixos (isotrópica; ≈
   1:49.700 impresso, 1:50.000 nominal). Os rótulos E ficam verticais no topo
   do derivado e os N horizontais à direita — mesmo aspecto aceito nas Cartas
   I e III.
2. Rótulos de divisa nos quadrantes reais após giro 90° anti-horário: Itu a NO,
   Araçariguama a NE, Itapevi a L, Vargem Grande Paulista a SE, Mairinque a
   O/SO e Ibiúna a S — o mesmo conjunto e disposição validados nas Cartas I e
   III.
3. Contorno municipal oficial (EPSG:31983, `territorio-municipal.geojson`,
   bounds E 274.627–296.740 / N 7.382.542–7.409.302) sobreposto ao derivado
   coincide com o desenho da prancha em todo o perímetro; o polígono federal do
   parque (CNUC 5060.35.3845) cai exatamente na gleba desenhada.

Derivado de leitura, regenerável, **não substitui o original** (fontes
intocadas):
`documentos_processados/mapas/carta-VIII-aeias-interesse-ambiental-norte-up.pdf`
(2163,7×1904 pt) — bloco do mapa (corte em x=1904, que inclui a linha de
moldura compartilhada com a caixa de legenda em x=1900,2) girado 90°
anti-horário + carimbo/legenda horizontais alinhados ao topo + borda esquerda
da caixa de legenda redesenhada + seta "N.M." recolocada girada no mesmo lugar:
na folha é uma rosa de eixo horizontal (apex em x 2316,4; pontas decorativas y
1216,6–1272,4) com rótulo "N.M." **como texto** — no derivado, a cópia original
branqueada permanece extraível sob o retângulo (713 palavras no derivado contra
712 no original; nenhuma outra diferença). Geração por pymupdf `show_pdf_page`
(vetor e texto preservados), metadata declara a derivação. Conferências:
`carta-VIII-aeias-interesse-ambiental-norte-up-conferencia-territorio.png` e
`carta-VIII-aeias-interesse-ambiental-norte-up-leitura-parque.png`.

Leitura territorial (AEIAs, AEIUs e AEISs — a camada ambiental da LC 39/2006): a
legenda traz 11 AEIAs, 5 AEIUs e 3 AEISs com três swatches de classe
(verde-menta 125/255/190 = AEIA; laranja 255/190/0 = AEIU;
laranja-avermelhado 255/62/0 = AEIS). A gleba da Mata da Câmara está **pintada
na classe AEIA e rotulada "AEIA 4 – Mata da Câmara" na própria prancha**
(rótulo centrado em E≈283.900/N≈7.396.300, dentro do polígono CNUC; cor da
gleba = swatch AEIA sobre branco, α≈0,23, com hachura). O polígono AEIA 4
desenhado **excede o contorno do parque** a oeste/sudoeste/sul: a designação de
2006 envolve glebas vizinhas na mesma classe de interesse ambiental. No entorno
imediato: AEIA 5 – Morro do Cruzeiro a SO, AEIA 6 – Morro do Monjolinho a NO,
AEIA 2 – Morro do Saboó ao N, AEIA 3 – Fazenda São Joaquim a NE e AEIA 7 –
Bairro do Carmo a SE; a matriz urbana a SO concentra as AEIUs (Centro de São
Roque, Parque dos Ipês 1 e 2, Horta Municipal) e AEIS. A nota da legenda da
AEIA 9 ("Várzeas dos rios e córregos", faixas de 30 m ao longo de cada margem)
reproduz o [art. 78 da
LC 39/2006](../fontes_externas/legislacao/lc-39-2006-plano-diretor-vigente.pdf#page=16).

Convergência com o regime vigente: a LC 39/2006 identifica a AEIA 4 – Mata da
Câmara ([art. 69,
IV](../fontes_externas/legislacao/lc-39-2006-plano-diretor-vigente.pdf#page=14))
e o [art.
73](../fontes_externas/legislacao/lc-39-2006-plano-diretor-vigente.pdf#page=15)
permite que a AEIA 4 receba as áreas verdes de parcelamentos na ZUI e nas ZUE
de Interesse Turístico e de Desenvolvimento Econômico; o art. 91 da
[LC 40/2006](../fontes_externas/legislacao/lc-40-2006-uso-ocupacao-solo-vigente.pdf#page=26)
destina ao menos 10% de áreas verdes públicas fora da gleba, na AIEA da Mata da
Câmara ou nas AEIAs do Morro do Cruzeiro e do Monjolinho — exatamente as três
manchas verde-menta que a prancha desenha ao redor da matriz urbana. O mapa
confirma por cartografia o que o confronto normativo já registrava (ver
[análise do zoneamento do
entorno](../eixos/analises/juridico-territorial/zoneamento-do-entorno-apos-rejeicao-dos-pls-2026.md)):
a designação AEIA não protege por si — a defesa do território decorre do ato de
criação (Lei 2.499/1999), dos regimes SNUC/bioma e da destinação efetiva
prevista nos dispositivos citados —, mas o PDM 2006 designou a gleba como AEIA 4
e a prancha preserva esse desenho. A análise pública passou a usar
`publico/dados/entorno/carta-viii-pmd2006-norte-up.png`, renderização derivada da
prancha integral `cartaVIII.pdf` (e não da cópia “Emenda 09”). O derivado está
identificado na leitura, preserva o original como fonte e não deve ser usado para
delimitação cadastral; as duas cópias de confronto continuam ligadas em separado.

A cópia publicada da Carta VIII foi gerada pela mesma rotina rastreável, em
`publico/dados/cartas/carta-VIII-aeias-interesse-ambiental-norte-up.png`, que também
publica as Cartas I, III e IV. A imagem do estudo e o artefato comum permanecem
byte-idênticos; os dois caminhos são mantidos por compatibilidade.

### Carta IV orientada ao norte (derivado de leitura) em 2026-12-14

![Carta IV norte-up — zonas urbanas do Perímetro São Roque, cópia cartográfica de conferência de 2006. A prancha não cobre a gleba inteira e não certifica divisas.](../publico/dados/cartas/carta-IV-zonas-urbanas-perimetro-sede-norte-up.png)

[Prancha integral original, PDF](../fontes_externas/cartas_vigente_2006/Carta%20IV%20%28P_Macrozonas%20Sede%29%20mod-Layout1.pdf#page=1).

A carta da Prefeitura listada sob “MAPAS VIGENTES” é indicada como versão modificada; o derivado de leitura abaixo vem da prancha original `Carta IV ... mod-Layout1.pdf`, por isso as imagens são cópias de conferência distintas. A orientação norte-up melhora a leitura, mas não resolve a dúvida de promulgação descrita na ressalva geral. Mesmo tratamento aplicado à Carta IV — "CARTA IV / PERÍMETRO SÃO ROQUE -
ZONAS URBANAS / MACROZONAS DE CONSOLIDAÇÃO URBANA"
(`fontes_externas/cartas_vigente_2006/Carta IV (P_Macrozonas Sede)
mod-Layout1.pdf`, p.1; 2594,0×1984,0 pt, `/Rotate 0`; carimbo idêntico ao da
VIII: Plano Diretor 2005/Revisão de 1998, data 2006, escala **1:10 000**,
fonte "IGC 1979 / VISTORIA DE CAMPO 1998 / FOTOS AÉREAS BASE 1994 2001 2005",
desenhista Wolfenberg, Ambiente Urbano Planejamento e Projetos Ltda., tel
3872-3951). A folha está desenhada com o **norte para a direita** (os rótulos
de easting descem pela margem esquerda e os de northing correm pela base da
esquerda para a direita) e o texto CAD é parcialmente ilegível (406 palavras),
como nas Cartas I e III — a leitura fiel exige a renderização.

1. Grade UTM impressa: eastings `E = 279.000…284.000` (5 rótulos na margem
   esquerda, regressão `orig_y = -78958,89 + 0,28384·E`, resíduos ≤ 2,5 pt) e
   northings `N = 7.392.000…7.399.000` (8 rótulos na base,
   `orig_x = 116,2 + (N - 7.392.000)·0,28352`) → 283,8 pt/km nos dois eixos
   (≈ 1:10.000 impresso, 1:10.000 nominal). Moldura compartilhada do mapa com
   a caixa de legenda em x = 2111,8 (y 1,2–1958,7); a folha termina em
   E ≈ 285.000 (a leste da gleba, até E 285.841, fica fora do recorte).
2. Giro 90° anti-horário necessário e aplicado: derivado de leitura,
   regenerável, **não substitui o original** (fontes intocadas)
   `documentos_processados/mapas/carta-IV-zonas-urbanas-perimetro-sede-norte-up.pdf`
   (2463×2115 pt) — bloco do mapa (corte em x = 2115,0) girado com
   `show_pdf_page` rotate=90 (vetor e texto preservados) + carimbo/legenda
   horizontais alinhados ao topo + borda esquerda da caixa de legenda
   redesenhada em x = 1984 + seta "N.M." branqueada no bloco girado e
   recolocada no lugar com clip (2472,0,1512,0)–(2566,0,1577,0) (o rótulo
   geométrico da rosa, até x ≈ 2560 na folha, sai do bloco); metadata declara
   a derivação. Âncoras no derivado: `E=279.000` em (223,2007), `N=7.392.000`
   em (1890,1998), `N=7.399.000` em (1903,14), LEGENDA em (2002,93);
   escala gráfica 0–5.000 m e seta N.M. conferidas na renderização.
3. Legenda completa (9 classes): Zona Urbana Residencial de **Baixa**
   Densidade - ZUR-bd (amarelo 255/255/127); de Média Densidade - ZUR-md
   (salmão 255/159/127); de Alta Densidade - ZUR-ad (laranja 255/127/0); Zona
   Urbana Central - ZUC (vermelho 255/63/0); Zona Urbana Industrial - ZUI
   (rosa 255/127/223); Zona Urbana de Preservação Ambiental - ZUPA (verde
   127/255/127); Zona Urbana Corredor de Atividades - ZUCA (azul "000…");
   Corredor de Atividades Especiais - ZUCAe (verde "xxx…"); Corredor de
   Verticalização - ZUCV (cinza "******").
4. Conferências: contorno municipal oficial (EPSG:31983) sobre o derivado
   coincide com a "Divisa do Município" magenta desenhada pela prancha em
   todo o trecho visível; o polígono federal do parque (CNUC 5060.35.3845)
   cai na gleba entre as grades N 7.396.000–7.397.000.
   `carta-IV-zonas-urbanas-perimetro-sede-norte-up-conferencia-territorio.png`
   e `…-leitura-parque.png` (pasta ignorada pelo Git).

Leitura territorial: **a gleba da Mata da Câmara não recebe pintura de
nenhuma zona urbana** na folha do Perímetro São Roque (8/9 amostras brancas
no interior da gleba; um único voto ZUR-md na borda SE, a E≈285,0/N≈7.396,0,
sobre a moldura) — a ZUR-bd (amarelo) encosta no limite NO da gleba e a
mancha ZUPA (verde) situa-se a O/SO, na região Cruzeiro/Monjolinho,
coincidente com as AEIAs 5/6 da Carta VIII. O núcleo ZUC vermelho, a ZUI a O,
a ZUR-ad ao N e os anéis ZUR-md/ZUR-bd periféricos desenham a matriz urbana
da Sede; ZUCA/ZUCAe/ZUCV percorrem os eixos viários. As três séries
independentes da mesma revisão de 2006 convergem: Carta III → ZUE –
Desenvolvimento Turístico; Carta VIII → AEIA 4; Carta IV → **fora** das
zonas urbanas do perímetro de consolidação da Sede.

### Cartas V, VI e VII (norte-up) — perímetros distritais em 2026-12-14

As três pranchas distrais completam a série "Macrozonas de Consolidação
Urbana — Zonas Urbanas" e não exigem derivado (a exibição já mostra o norte
para cima), mas cada uma tem armadilha própria:

- **Carta V — Perímetro Mailasqui** (`Carta V (P_Macrozonas Mailasqui)
  -Layout1 (1).pdf`; 2976×1842 pt, rot 0; 270 palavras): carimbo "CARTA V /
  MACROZONAS DE CONSOLIDAÇÃO URBANA / PERÍMETRO MAILASQUI - ZONAS URBANAS",
  2006, **1:5.000** (grade própria: E 286/287/288 na base, x 684/1251/1813;
  N 7.392/7.393/7.394 na coluna x≈2078, y 286→1416, cresce para cima;
  565–570 pt/km nos dois eixos). Classes: ZUR-bd + ZUCA + ZUCAe.
  **Inconsistência da prancha: a legenda escreve "Zona Urbana Residencial de
  Média Densidade - ZUR-bd"** — a IV rotula ZUR-bd como *Baixa* Densidade e a
  VI usa ZUR-md para média. Janela territorial (grade): E≈284.800–289.500 /
  N≈7.390.500–7.394.500, a S/SE do parque — a mancha ZUR-bd fica a ≈1,4 km ao
  S da borda S da gleba (N 7.395.665), sem alcançá-la.
- **Carta VI — Perímetro São João Novo** (`Carta VI (P_Macrozonas
  SJoÆoNovo) Emenda 30-Layout1.pdf`; 3005×1644 pt, rot 0; 239 palavras):
  carimbo "CARTA VI / MACROZONAS DE CONSOLIDAÇÃO URBANA / PERÍMETRO SÃO JOÃO
  NOVO - ZONAS URBANAS", 2006, 1:5.000 (E 290–293 na base, x
  159/726/1293/1860; N 7.395/7.396 na coluna x≈2444, y 916→349; 567 pt/km).
  Classes: ZUR-md + ZUCA + ZUCAe (legenda correta); faixa urbana alongada
  E–W ao longo da ferrovia (hachura amarela) e da Estrada São João Novo.
  Janela: E≈289.300–293.600 / N≈7.394.000–7.396.600, a E/NE, junto à divisa
  com Itu.
- **Carta VII — Perímetro Canguera** (`Carta VII (P_Macrozonas Canguera)
  REV-Layout1.pdf`; 709×1001 pt, **`/Rotate 270`** — a exibição já é norte-up,
  seta N.M. vertical; texto CAD embaralhado): carimbo legível "CARTA VII /
  MACROZONAS DE CONSOLIDAÇÃO URBANA / PERÍMETRO CANGUERA", 2006, **1:10.000**,
  mesma fonte e serviço. **Sem grade UTM** — recorte de detalhe, sem
  georreferência possível; a localização fica pela topologia: rotula
  **ESTRADA DO VINHO** (com ZUCA ao longo), Estrada do Cambuí (ZUCAe),
  ferrovia hachurada a SO e "Bairro do Campo" a L. Repete a inconsistência
  "Média Densidade - ZUR-bd" da legenda.

Conferência territorial das janelas V/VI (sobreposição do contorno municipal
sobre os originais calibrados pelas próprias grades): as janelas caem em
área interna do município (nenhuma divisa desenhada nelas; os azuis das
pranchas são rios/açudes — convenção própria). Renders em
`documentos_processados/mapas/carta-V-mailasqui-zonas-urbanas-conferencia-territorio.png`
e `…/carta-VI-sao-joao-novo-zonas-urbanas-conferencia-territorio.png`.

### Panorama somado das cartas urbanas (IV–VII) em 2026-12-14

Somadas às Cartas I, III e VIII já tratadas, as quatro pranchas fecham a
cartografia urbana da revisão de 2006 e dão o panorama de defesa do
território:

- **Série completa**: IV (São Roque/Sede), V (Mailasqui), VI (São João Novo)
  e VII (Canguera) são os **quatro perímetros de consolidação urbana** do PDM
  2006 citados pela Carta III e pelas LCs 39/40 — mesma consultoria
  (Ambiente Urbano), mesmo desenhista (Wolfenberg), mesma fonte (IGC 1979 +
  vistoria de campo 1998 + fotos aéreas 1994/2001/2005), com escalas mistas
  (1:10.000 em IV/VII; 1:5.000 em V/VI) na mesma série.
- **O parque fora de todas**: a gleba não recebe zona urbana na folha da
  Sede (IV), não é alcançada pelas janelas de Mailasqui (≈1,4 km ao S) e São
  João Novo (a E de E≈289), e Canguera (VII) fica ao S, ao longo da Estrada
  do Vinho. Três séries independentes convergem: ZUE – Desenvolvimento
  Turístico (III), AEIA 4 (VIII), fora das zonas urbanas de consolidação
  (IV–VII) — o território do parque nunca foi zona urbana consolidada na
  cartografia vigente; a proteção segue do ato de criação (Lei 2.499/1999),
  do SNUC e do regime do bioma.
- **Pressão urbana medida**: ZUR-bd encostando no limite NO da gleba (IV);
  manchas ZUR-bd distritais a S (Mailasqui) e a E (São João Novo); corredores
  ZUCA/ZUCAe sobre a Estrada do Vinho (VII) — insumo direto para o
  cruzamento pendente entre as faces de logradouro do sudeste e o Perímetro
  do Vinho ([art. 89 da
  LC 40/2006](../fontes_externas/legislacao/lc-40-2006-uso-ocupacao-solo-vigente.pdf#page=26)).
- **Convergência ambiental a O/SO**: a mancha ZUPA da Carta IV (Zona Urbana
  de Preservação Ambiental dentro do perímetro da Sede) ocupa a região
  Cruzeiro/Monjolinho — as AEIAs 5/6 da Carta VIII e os destinos das áreas
  verdes do [art. 91 da
  LC 40/2006](../fontes_externas/legislacao/lc-40-2006-uso-ocupacao-solo-vigente.pdf#page=26)
  — o mesmo território amparado pela cartografia urbana e pela ambiental.
- **Inconsistências documentais da série** (insumo à defesa técnica): (a)
  legendas de V e VII escrevem "Média Densidade" para o código ZUR-bd, que IV
  e VI rotulam "Baixa Densidade" — a leitura de zona deve cruzar código +
  cor + desenho, jamais o código isolado; (b) escalas mistas na mesma série;
  (c) VII sem grade UTM e com `/Rotate 270`; (d) texto CAD parcialmente
  ilegível nas quatro (leitura fiel sempre pela renderização).

### Perímetro do Vinho × faces de logradouro do sudeste em 2026-12-14

Cruzamento pedido pelo estado (`proxima_acao`): as faces de logradouro do
sudeste, o Perímetro do Vinho do [art. 89 da
LC 40/2006](../fontes_externas/legislacao/lc-40-2006-uso-ocupacao-solo-vigente.pdf#page=26)
e os três fragmentos florestais conectados ao parque descritos na
[p. 155 do relatório](../documentos_processados/markdown/relatorio-tecnico.md)
(acesso pela Rua Emiliano di Cavalcanti). Método: faces de endereçamento
CNEFE 2022 inteiras projetadas para EPSG:31983, parque federal CNUC
5060.35.3845, vetor do zoneamento do PMD 2006 (KMZ oficial, 31 feições);
medidas de distância entre conjuntos, nunca por lote. Cálculos em
`tmp/perimetro_vinho.py`, `tmp/perimetro_vinho_b.py` e
`tmp/logradouros_memoriais.py` (não rastreados).

- **Geografia do art. 89**: a Estrada do Vinho (SPV 077) aparece no CNEFE com
  24 trechos, bounds E 279,1–283,2 / N 7.387,1–7.393,5 — a **2.333 m** do
  parque, a S/SO, na região Canguera (coerente com a Carta VII, que a rotula
  com ZUCA/ZUCAe, e com o memorial do Perímetro Canguera no Anexo I da LC 40).
  O corredor ZUCA do Vinho tem memorial próprio ("faixa de 60,00 de ambos os
  lados", 1.700 m) — a única geometria legal relativa ao Vinho no anexo.
- **O sudeste é Darcy Penteado, não Vinho**: a Estrada Darcy Penteado
  (perímetro 2 do art. 89, II — "Planalto Verde/Darcy Penteado") corre a
  **277 m** da borda E/SE da gleba (18 trechos, E 285,1–287,5 /
  N 7.394,2–7.397,3), com 2.636 m de faces na janela SE de 1.500 m. As demais
  faces SE por extensão: Rua sem denominação (7.361 m), **Carlos Ghirardello
  (4.372 m, a 0 m do parque — logradouro do memorial da AEIA 4)**, Artur Pedro
  Rodrigues, Paulo Arnaldo Pereira Leite, Estrada do Pinheirinho (363 m do
  parque), Estrada dos Mendes (577 m), Basílio Puntel, Cora Coralina etc.
  A Rua Emiliano di Cavalcanti (5 trechos) toca a gleba (d = 0 m) na face
  E/SE — a via de acesso dos três fragmentos conectados da p. 155.
- **No vetor oficial, tudo é uma família**: o polígono do KMZ da Prefeitura
  rotulado "ZUE - Desenvolvimento Turístico (Roteiro do Vinho)" (4.120,7 ha,
  bounds E 281,3–290,2 / N 7.389,7–7.400,5) contém **100% da gleba** e toda a
  janela SE (1.443 ha dentro dela); todas as faces SE listadas caem dentro ou
  a ≤15 m dele. Os outros quatro polígonos da mesma família ficam a ≥2,6 km
  (S e NO).
- **Lacunas documentais (insumo à defesa)**: (a) no corpo da LC 40 a família
  chama-se **ZUE - Interesse Turístico** (art. 66, III; arts. 88–93);
  "ZUE-Desenvolvimento Turístico" só aparece como título de memoriais do
  Anexo I (Saboó, Mombaça, Alpes do Guaçu, Planalto Verde–Mailasqui,
  Sorocamirim) e "Roteiro do Vinho" **não existe no texto da lei** — são
  rótulos do KMZ; (b) os três perímetros do art. 89 (Vinho, Planalto
  Verde/Darcy Penteado, Saboó) **não têm memorial descritivo no Anexo I** — a
  configuração remete à Carta III pelo art. 67, cuja camada de texto CAD é
  parcialmente ilegível; a delimitação exata de cada perímetro depende da
  edição promulgada da Carta III (pendência já aberta com a Câmara/Prefeitura).
- **Consequência para a defesa do território**: glebas do sudeste que
  parcelarem dentro da ZUE-Interesse Turístico (qualquer dos três perímetros)
  devem destinar áreas verdes públicas de **≥10% do valor venal fora da
  gleba**, preferencialmente nas AEIAs da Mata da Câmara, do Morro do Cruzeiro
  e do Morro do Monjolinho ([art. 91 da
  LC 40/2006](../fontes_externas/legislacao/lc-40-2006-uso-ocupacao-solo-vigente.pdf#page=26))
  — e a AEIA 4 tem memorial no Anexo I com logradouros que tocam o parque
  (Mário de Andrade, Carlos Ghirardello, Via Estrutural/Av. Aracaí, Vila
  Aguiar). O mesmo destino vale para a ZUE-Desenvolvimento Econômico da
  Castello Branco (art. 96). A contenção da gleba na feição ZUE do KMZ não
  designa o parque como preservação nem prova perímetro por imóvel; o que o
  cruzamento sustenta é o **fluxo compensatório do art. 91 em direção à
  AEIA 4** e a exigência de memóriais para os perímetros do art. 89.
