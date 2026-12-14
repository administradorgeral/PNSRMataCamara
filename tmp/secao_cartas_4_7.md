
### Carta IV orientada ao norte (derivado de leitura) em 2026-12-14

Mesmo tratamento aplicado à Carta IV — "CARTA IV / PERÍMETRO SÃO ROQUE -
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
