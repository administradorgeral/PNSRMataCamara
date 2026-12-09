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

## O que foi trazido (49 arquivos, ~64 MB, manifesto em `MANIFESTO.json`)

### 1. Legislação (`legislacao/`) — 18 PDFs
| Arquivo | O que é | Situação |
|---|---|---|
| `lc-39-2006-plano-diretor-vigente.pdf` (43 p.) | Plano Diretor de 2006 | **VIGENTE** (alterações citadas no cabeçalho: LC 82/2015, Lei 4.988/2019, Decreto 9.059/2019) |
| `lc-40-2006-uso-ocupacao-solo-vigente.pdf` (75 p.) | Uso, ocupação e parcelamento do solo | **VIGENTE** — é a lei citada 27× pelo acervo (anexo-i, índices do ZUE) |
| `pl-complementar-03-2026-altera-lc-39-rejeitado.pdf` (52 p.) | Mensagem + texto da proposta de revisão do PDM | **REJEITADO** |
| `pl-complementar-04-2026-altera-lc-40-rejeitado.pdf` (66 p.) | Mensagem + texto da proposta de revisão do uso do solo | **REJEITADO** |
| `emendas/pl-03-2026-emenda-01..09.pdf` e `pl-04-2026-emenda-01..05.pdf` | 14 emendas do processo (03–08/12/2026) | processo morto com a rejeição |
| `pl-complementar-03-2026-rejeitado-relatorio-de-votacao.pdf` (1 p.) | Relatório de Votação — Sessão Ordinária nº 42, 08/12/2026: **Rejeitado, 9 × 5**, nominal | fonte primária da rejeição |
| `pl-complementar-04-2026-rejeitado-relatorio-de-votacao.pdf` (1 p.) | Relatório de Votação — Sessão Ordinária nº 42, 08/12/2026: **Rejeitado, 9 × 5**, nominal | fonte primária da rejeição |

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
  `zoneamentos-pl-2026-rejeitado` (33 feições, convertido por
  `07_fontes_externas.py` direto do KMZ), `zoneamento-ambiental-pda2019`
  (9 subzonas — **reconstrução digital** do Anexo 8.3.1-1), `rbcv-cinturao-verde`
  (limite + zona-núcleo UNESCO), vegetação arbórea municipal (origem: PDA 2019
  Anexo 5.3.2.1-1), hidrografia, distritos, setores censitários, território
  municipal, minuta 2006.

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

## Lacunas que este material COBRE

1. **Texto integral da LC 40/2006** — a norma mais citada pelo acervo agora
   tem texto no repositório (antes: só os índices transcritos no anexo-i).
2. **LC 39/2006 (PDM)** — não era citada pelo acervo; agora registrada no
   caderno com `fonte_externa`.
3. **Zoneamento municipal vetorial** — o portal ganha as camadas "Zoneamento
   vigente (LC 40/2006)", "Zoneamento proposto (rejeitado)", "Zoneamento
   ambiental (PDA 2019)" e "RBCV" sobre as cartas do parque.
4. **Contexto social municipal** — atas e demandas da consulta pública do PDM.

## Lacunas que este material ABRE (lista de trabalho)

1. **PDA 2019, Anexo 8.3.1-1 oficial** — a camada vetorial é reconstrução;
   obter o anexo oficial para validar (o acervo só cita o PDA em [[p.12]]).
2. **APM Itupararanga** (Lei Estadual 9.866/1997) — o hub registra a camada
   como "aguardando inclusão"; **verificar se o PNMSR está dentro da APM** —
   se estiver, é a restrição jurídica mais forte de todas e hoje não está no
   acervo nem aqui.
3. ~~**Ata da votação de 08/12/2026**~~ **FECHADA em 09/12/2026** — os
   Relatórios de Votação (Sessão Ordinária nº 42, 9 × 5, nominal) foram
   arquivados em `legislacao/`; a rejeição é hoje fato documentado por fonte
   primária.
4. **Código Florestal e CONAMA** — seguem ausentes (lacuna já registrada em
   `eixos/analises/juridico-territorial/entorno-ocupacao-e-conservacao.md`).
5. **LC 82/2015, Lei 4.988/2019, Decreto 9.059/2019** — alterações da LC
   39/2006 citadas no cabeçalho do texto, não trazidas.
6. **Comparativo espacial vigente × proposto no entorno de 500 m** — as duas
   malas de zoneamento estão aqui; o delta espacial no entorno do parque é um
   julgamento a produzir (`06_ponto.py` já dá o dossiê por ponto).

## Regras de uso (D11/D12)

- Norma externa cita-se pelo **id do caderno** (`eixos/normas.yaml`), nunca
  com `[[p.N]]` de documento do acervo.
- Leis rejeitadas ficam com `tipo: projeto-de-lei` e situação explícita —
  **nunca são tratadas como norma vigente**.
- Qualquer arquivo novo em `fontes_externas/` exige regenerar
  `MANIFESTO.json` (`07_fontes_externas.py`) — nada entra sem hash.
