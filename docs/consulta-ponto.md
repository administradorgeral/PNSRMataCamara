# Contexto por ponto — estudo e especificação

Versão: 1.0 — implementado em `ferramentas/06_ponto.py`, com georreferência
corrigida em `ferramentas/05_gis.py`. Exemplo completo em
`territorio/pontos/demonstracao-corrego-oeste/` (dossiê + julgamento).

## A pergunta

> A IA já sabe o que há em cada parte do parque? Entende o território
> sobreposto? Consegue julgar e propor soluções embasadas? Dado um ponto,
> entende o contexto geral dele?

## O que a IA já tinha (antes deste estudo)

- **Leitura fiel de tudo**: 28 documentos convertidos sem erro, com citação
  `[[p.N]]` (ver `formato-de-conversao.md`). A IA sabe *o que os documentos
  dizem* sobre o parque inteiro.
- **Dimensões explícitas**: 5 eixos com 28/28 documentos vinculados e
  justificados (`eixos/`); conflitos entre eixos são o produto esperado.
  O mecanismo de julgamento existia (`_MODELO.md`), mas nenhum julgamento
  havia sido escrito ainda.
- **Espaço implícito**: as cartas tinham georreferência (portal), mas ela era
  **geométricamente errada** — ver achado abaixo. A IA não tinha caminho
  *ponto → contexto*; o espaço só existia como imagens soltas para humanos.

## Achado central: o GPTS embutido é um carimbo, não o extent real

A checagem de consistência revelou que o `/GPTS` destas exportações (ArcGIS/QGIS
→ GeoPDF) **não descreve o quadro do mapa**: cartas com conteúdos diferentes
(interior × propriedades vizinhas) tinham GPTS idênticos, e o quadro impresso
da grade UTM não batia com os cantos declarados. LPTS 0..1 confirma que o
carimbo cobre a página inteira. Consequência: o portal sobrepunha as camadas
com distorção real (compressão N–S de até ~40% na família de diagnóstico).

**A correção (D10)**: georreferenciar pelos **rótulos da grade UTM impressa**
na própria carta — o texto da página traz leste/norte exatos (ex.: `283692`,
`7397103`) com posição. Um ajuste por consenso (linha vencedora por pares,
tolerância 30 m) separa os rótulos do quadro dos rótulos de mapas-insert;
a reta residual ≤ 0,5 m vira transform pixel→UTM (SIRGAS 2000, zona 23S via
pyproj), e os cantos da imagem, extrapolados, viram os bounds do portal.

Validação: três cartas independentes (quadros e escalas diferentes) recortadas
no mesmo ponto mostram o mesmo terreno no mesmo lugar; o anel de 500 m do
mapa de entorno fecha com o mapa do interior (3373 m → 4264 m de largura).
Zoneamentos e o mapa de parcelas **não têm grade legível** — continuam sem
georref confiável, agora com `confianca` explícita no `camadas.json`.

## O dossiê do ponto (`06_ponto.py)

`06_ponto.py LAT LON [--janela m] [--rotulo nome]` produz, em
`territorio/pontos/<nome>/`:

1. `dossie.md` + `dossie.json` — coordenadas (geográfica e UTM 23S), tabela de
   camadas que contêm o ponto (com confiança), cor amostrada no centro de cada
   recorte, contexto documental por eixo e lacunas conhecidas.
2. `recortes/*.png` — janela quadrada (500 m por padrão) centrada no ponto,
   uma por camada, na escala real da carta (metros convertidos por pixel via
   o ajuste da grade).

A ferramenta produz **evidência, não julgamento**: a máquina localiza, recorta
e amostra; a IA lê os recortes contra as legendas, cruza com os documentos dos
eixos e escreve `julgamento.md` segundo `eixos/analises/_MODELO.md` (achados
com evidência, conflitos entre eixos, lacunas, qualidade, conclusão). A
demonstração completa responde à pergunta: sim — dado um ponto, o contexto
geral dele fica reconstrível e julgável, com citação por carta e lacunas
explícitas (ex.: zoneamento indisponível por coordenada).

## Fluxo completo

```
ponto (lat/lon ou UTM) → 06_ponto.py → dossiê (recortes + fatos + contexto)
   → IA lê recortes contra legendas + documentos dos eixos
   → julgamento.md (modelo _MODELO) → memória/registro.md
```

## Evolução (ordem de valor)

1. **Paleta cor→classe curada** (`territorio/paletas.yaml`, fonte editável à
   mão): permite nomear a classe no ponto automaticamente (uso do solo,
   declividade, pedologia, altimetria por faixa) com distância de cor e
   tolerância declaradas — a IA deixa de ler o recorte para as perguntas
   fechadas. Curadoria: amostrar a cor de cada classe na carta e nomear.
2. **Zoneamento georreferenciável**: reexportar do SIG na origem (solução
   raiz, D9) ou vinculação manual por pontos de controle (curadoria, nunca
   automática).
3. **Portal**: toque longo no mapa mostrando a coordenada do ponto (ponte
   para pedir o dossiê) e, se os dossiês forem publicados, link direto.
4. **Tiles XYZ** (já previsto em `portal-gis.md`) quando o zoom exigir.

## Limites honestos

- Leitura visual de raster não é vetor: bordas têm a precisão da carta
  (1:8.000) e da digitalização; para perímetros exatos, vetor na origem.
- A conversão SIRGAS 2000 ≈ WGS84 vale para navegação; para leitura
  posicional contra OSM, dezenas de metros de datum podem aparecer (já
  anotado no portal).
- O dossiê é tão bom quanto o acervo: onde o acervo não cobre (zoneamento,
  classes por cor sem paleta), a lacuna é declarada, nunca encoberta.
