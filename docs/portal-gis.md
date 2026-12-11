# Portal GIS móvel — estudo e especificação

Versão: 1.1 — implementado em `publico/` (gerado por `ferramentas/05_gis.py`).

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
  tamanho variável conforme o conjunto de mapas, vetores e fontes publicado.
- **Autossuficiência**: o portal não referencia nada fora da sua pasta —
  markdowns e CSVs citados são copiados para `fontes/` pelo gerador. Assim
  funciona igual em GitHub Pages, em pendrive ou em qualquer subpasta.
- **Preload zero**: cada carta só baixa quando o usuário liga a camada.

## Posição das cartas no mapa

O gerador lê os objetos de cada página do PDF, inclusive os comprimidos, pelo caminho
`/VP → /Measure → /GPTS`. As coordenadas são pares latitude/longitude. Entre os
quadros candidatos, o filtro descarta extensões de dois graus ou mais em qualquer
eixo. Passar nesse filtro só indica uma extensão plausível.

Em nove cartas, o portal posiciona a imagem pela grade UTM impressa, com ajuste aos
rótulos de leste e norte em SIRGAS 2000, fuso 23S (D10). O catálogo registra o
número de rótulos usados e o resíduo do ajuste. A carta de parcelas fitossociológicas
usa o quadro GPTS e aparece no catálogo com confiança baixa. A acurácia absoluta
no terreno exige controle independente. Ver `docs/consulta-ponto.md`.

Os dois zoneamentos avulsos declaram coordenadas que abrangem centenas de quilômetros.
O portal os mantém entre as cartas sem georreferência confiável. Para os polígonos
vetoriais, a consulta de ponto considera o contorno externo e desconta cada anel
interno. [GeoJSON, seção 3.1.6](https://www.rfc-editor.org/rfc/rfc7946.html#section-3.1.6)

## Citação de uma página do Anexo III

A rota `fontes/ver.html?doc=anexo-iii&p=N` identifica a edição e a página.
O painel de camadas oferece nove links. Nos demais documentos, cada marcador
isolado `[[p.N]]` cria um destino no corpo. As referências do sumário apontam para
esse destino. O leitor distingue uma página fora do intervalo de uma página do PDF
que só tem registro no acervo gráfico e carece de trecho marcado no leitor textual.

| Páginas do Anexo III | O que o leitor apresenta |
|---|---|
| 1 | Capa e identificação do documento |
| 3 | Quatro vistas aéreas com posição e ano impressos |
| 2 e 4 a 9 | Prancha ampliável, rótulos e símbolos da legenda. A p.9 tem duas legendas |
| Fora de 1 a 9 | Aviso com o número solicitado e links para as páginas existentes |

O catálogo de conversão associa cada PNG à página pelo nome `anexo-iii__pN`.
O arquivo `territorio/anexo-iii.yaml` registra o identificador da edição, a leitura
dos rótulos, os limites dos recortes e a posição dos símbolos. `05_gis.py` verifica a
edição e a sequência de páginas e publica o WebP integral e os recortes sem perdas.
O leitor mostra o símbolo original ao lado do rótulo e permite ampliar a prancha.
Na p.8, `[…]` indica o corte já visível na legenda impressa. Nas pp.8 e 9, o título
identifica a comparação com uma proposta de revisão de 2026.

Na capa e na página das vistas aéreas, o PDF não declara GPTS. Nas sete cartas,
as amplitudes dos quadros variam de 1,36° a 1,94° em latitude e de 2,07° a 2,95°
em longitude (valores arredondados para fora). O portal oferece essas pranchas
para consulta documental. A incidência sobre um imóvel depende do ato de delimitação
aplicável, de cartografia com procedência e de precisão conhecida.

Em 10/12/2026 o PDF do Anexo III disponível no portal municipal tinha o mesmo
SHA-256 do original local, registrado por inteiro no YAML. O leitor oferece o
link para essa edição. A Prefeitura identifica o material como parte da elaboração
do plano. O comunicado de 08/12 registra a convocação de audiências para 9 e 16/12.
[Materiais da Prefeitura](https://www.saoroque.sp.gov.br/noticias/planejamento-e-meio-ambiente/planodemanejo)
e [convocação das audiências](https://www.saoroque.sp.gov.br/noticias/planejamento-e-meio-ambiente/sao-roque-realiza-audiencias-publicas-para-discutir-plano-de-manejo-da-mata-da-camara).

### Como repetir a aceitação

Com o ambiente do projeto, instale o Playwright apenas para o teste de navegador:

```powershell
./.venv/Scripts/python.exe -m pip install playwright
./.venv/Scripts/python.exe -m playwright install chromium
./.venv/Scripts/python.exe ferramentas/teste_leitor.py --largura 320
./.venv/Scripts/python.exe ferramentas/teste_leitor.py --largura 390 --base-url https://administradorgeral.github.io/PNSRMataCamara/
```

O ensaio usa toque emulado. Abre as nove pranchas pelo mapa, segue uma citação do
“Pergunte ao mapa”, decodifica imagens, confere legendas, testa ampliação e as falhas
de página e imagem. Percorre os 28 documentos, o sumário e os 248 destinos do
relatório. `--capturas PASTA` grava as telas do anexo. Em aparelho físico, repetir
as mesmas entradas e verificar o gesto de arrastar a prancha ampliada e a leitura
dos símbolos. A largura de 320 pixels CSS segue o critério de refluxo do texto.
[W3C, WCAG 2.2, Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)

## Funcionalidades do portal

- A comparação de cartas usa o método registrado para cada camada em `dados/camadas.json`.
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

O Anexo III conserva a comparação histórica nas p.8 e 9, identificadas por `situacao: proposta-rejeitada` em `territorio/anexo-iii.yaml`. O leitor mostra a votação antes de ambas as imagens, inclusive na abertura por citação. A página 3 contém uma observação aérea de 2026 e conserva a data da imagem. O leitor acrescenta notas editoriais nas p.225, 235, 236 e 246 do relatório. A fonte convertida permanece verbatim. O teste `ferramentas/teste_leitor.py` verifica a presença e a posição dos avisos, os destinos e a classificação desses materiais na consulta.

As p.153, 155 e 156 do relatório também oferecem transcrição, imagem original e CSV das tabelas de uso do solo. As notas nas p.154–156 explicam a divergência entre os recortes. Depois de converter o relatório, `09_qa.py` publica as fontes e indexa blocos delimitados pelo marcador isolado de página. `conferir_area_entorno.py` reproduz as somas e a medição parcial da carta 5.4.3-1.

- Cartas muito grandes (panorâmicas em alta zoom) podem ficar granuladas no
  limite do WebP 2048 px; o próximo passo de escala é piramide de *tiles* XYZ
  gerada pelo mesmo script (Leaflet consome sem mudança de arquitetura).
- SAD69→WGS84 formal (transformação de datum, ~dezenas de m) pode ser adicionada
  se a base OSM passar a ser usada para leitura posicional.
- Novas cartas: converter (`02_converter.py`) → regerar portal
  (`05_gis.py`) → camada entra automaticamente se tiver GPTS válido.
