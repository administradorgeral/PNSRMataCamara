# Portal GIS móvel — estudo e especificação

Versão: 1.0 — implementado em `publico/` (gerado por `ferramentas/05_gis.py`).

## Objetivo

Apresentar as cartas do Plano de Manejo de forma **mobile-first e ergonômica**,
hospedada no GitHub Pages (hospedagem estática, sem servidor), com GIS de
sobreposição: comparar mapas, reorganizar camadas, controlar transparência e
ver as legendas — tudo leve o bastante para qualquer celular.

## Arquitetura

```
publico/
  index.html / app.js / estilo.css   aplicação única, sem build, JS puro
  leaflet/                           Leaflet 1.9.4 vendido (sem CDN)
  mapas/*.webp                       cartas em WebP ≤2048px (leves)
  dados/camadas.json                 índice gerado: camadas, georef, legendas, metadados
  fontes/                            cópia dos markdown/CSV citados (site autossuficiente)
```

- **Sem build, sem framework**: 3 arquivos de aplicação (~11 KB) + Leaflet
  (147 KB). Carga inicial ≈ 200 KB + 1 imagem; o acervo inteiro de camadas tem
  **~3,7 MB** (com todas as fontes citadas incluídas).
- **Autossuficiência**: o portal não referencia nada fora da sua pasta —
  markdowns e CSVs citados são copiados para `fontes/` pelo gerador. Assim
  funciona igual em GitHub Pages, em pendrive ou em qualquer subpasta.
- **Preload zero**: cada carta só baixa quando o usuário liga a camada.

## Georreferência a partir dos metadados das cartas (o estudo central)

Os PDFs cartográficos são exportações de SIG (padrão **GeoPDF** da Adobe) e
carregam metadados geoespaciais embutidos que o conversor textual não expõe.
A descoberta foi feita varrendo os bytes brutos dos PDFs por marcadores
(`LGIDict`, `GPTS`, `GCS`, `EPSG`):

1. **`/Measure /Subtype/GEO` com `/GPTS` e `/LPTS`** — presente em 10 cartas
   (planialtimétrico, APP, altimétrico, declividade, pedológico, parcelas
   fitossociológicas, uso e ocupação ×3, propriedades vizinhas). `GPTS` traz os
   **cantos do quadro do mapa em latitude/longitude** (GCS SAD69); `LPTS` mapeia
   esses cantos à página. Basta extrair o array e usar o retângulo como bounds
   da camada — georreferência exata, sem interpolação.
2. **Dois arrays por PDF**: um do quadro do mapa (~0,03°) e outro da zona UTM
   inteira (~8°). O gerador escolhe o de menor abrangência (regra: < 2°).
3. **Metadados textuais das cartas** (escala, projeção, datum, fuso, responsável
   técnico, desenho) são parseados do texto das páginas e exibidos na legenda
   de cada camada — ex.: escala 1:5.000, UTM SIRGAS 2000 fuso 23S.

### Achado relevante: georreferência inconsistente nos ZONEAMENTOS

Os dois PDFs "ZONEAMENTO DO PNMSR" têm extensão GeoPDF, mas o `GPTS` embutido
abrang **~150 × 250 km** (lat −23,2..−24,8; lon −46,7..−49,0) — erro de
exportação no software de origem (frame errado no layout). O gerador rejeita e
registra o motivo; esses mapas aparecem no grupo "cartas sem georreferência
confiável". **Correção definitiva é na fonte**: reexportar o zoneamento do SIG
com o data frame correto e o portal passa a georreferenciá-lo automaticamente.
O ANEXO III (mapas escaneados) não tem extensão geoespacial nem grade textual —
mesmo tratamento, com as pranchas convertidas a WebP.

### Datum (caveat honesto)

As camadas usam os GCS declarados nos PDFs (SAD69/SIRGAS 2000). Sobreposição
**entre camadas é consistente** (mesmo referencial). A base OSM (opcional, fora
por padrão) usa WGS84/Mercator e pode apresentar deslocamento de dezenas de
metros em relação ao SAD69 — registrado na UI e no `camadas.json`.

## Funcionalidades do portal

- **Sobreposição geográfica real**: cada carta assenta nas coordenadas dos seus
  GPTS — camadas de origens diferentes se alinham sem ajuste manual.
- **Transparência** por camada (slider, 0–100%).
- **Reordenação de camadas** (↑/↓) com z-index aplicado na hora.
- **Compara A/B**: duas camadas lado a lado com divisor arrastável (pointer
  events — funciona em toque).
- **Legendas**: texto integral extraído da carta + tabelas (CSV) + metadados
  (escala/projeção/datum/responsáveis) + link para o markdown-fonte.
- **Nomes de camada curados**: rótulos curtos e específicos na exibição
  (`Altimétrico`, `Uso do solo · APP`, `Zoneamento do parque`, …), definidos
  por curadoria em `NOMES_CURADOS` no gerador, com fallback heurístico para
  cartas futuras; o título integral permanece como subtítulo e nos selects A/B.
- **Ergonomia**: alvos de toque ≥ 44 px, bottom-sheet com `safe-area-inset`
  (notch), sem hover-dependência, uma mão só. Fecho por três vias: botão ×,
  toque fora (scrim) e gesto de puxar a alça/cabeça para baixo (>90 px);
  a comparação A/B reaplica-se ao vivo ao trocar as camadas nos selects.
- **Honestidade**: grupo explícito "sem georreferência confiável" com o motivo.

## Publicação no GitHub Pages

1. Subir o repositório ao GitHub.
2. Settings → Pages → **Build and deployment → Source: GitHub Actions**.
3. O workflow `.github/workflows/pages.yml` publica a pasta `publico/` a cada
   push que a alterar (ou manualmente, em "Run workflow").
4. Alternativa sem Actions: copiar o conteúdo de `publico/` para a raiz de um
   branch `gh-pages` (o site é 100% estático e relativo).

## Limites conhecidos e evolução

- Cartas muito grandes (panorâmicas em alta zoom) podem ficar granuladas no
  limite do WebP 2048 px; o próximo passo de escala é piramide de *tiles* XYZ
  gerada pelo mesmo script (Leaflet consome sem mudança de arquitetura).
- SAD69→WGS84 formal (transformação de datum, ~dezenas de m) pode ser adicionada
  se a base OSM passar a ser usada para leitura posicional.
- Novas cartas: converter (`02_converter.py`) → regerar portal
  (`05_gis.py`) → camada entra automaticamente se tiver GPTS válido.
