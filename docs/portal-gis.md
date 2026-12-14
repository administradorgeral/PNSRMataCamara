# Portal de estudos e mapas da Mata da Câmara

O morador pode começar por uma pergunta investigada ou abrir diretamente a consulta em camadas. A entrada mostra a investigação em destaque, seus próximos passos e a coleção de estudos. Os endereços são relativos à raiz de publicação do GitHub Pages.

## Publicação e navegação

| Destino | Fonte e comportamento |
|---|---|
| `index.html` e `estudos/<nome>.html` | As análises em `eixos/analises/` fornecem os achados, as relações, as lacunas e as conclusões. A ordem, os títulos de leitura e a seleção de camadas ficam em `eixos/portal.yaml`. A leitura funciona com JavaScript desativado. |
| `fontes/ver.html?doc=<slug>&p=<n>` | Citação no acervo. Os parâmetros opcionais `estudo` e `achado` permitem retornar ao item consultado. O documento preserva a paginação de origem. |
| `fontes/referencias/` | Cópias integrais dos PDFs externos citados nas análises. O gerador usa o manifesto do projeto e preserva os bytes originais. O fragmento `#page=N` indica a página ao leitor de PDF do aparelho. |
| `mapa.html?camada=<id>&estudo=<nome>` | O Leaflet abre a camada existente no catálogo de publicação. Para um vetor municipal, a vista inicial conserva o entorno do parque. A legenda leva aos estudos relacionados. A consulta livre aceita `?painel=camadas` e `?painel=perguntar`. |
| `dados/estudos.json` | Índice pequeno para os vínculos entre fonte, estudo e mapa. A cartografia e a leitura documental continuam disponíveis se a busca ou o índice editorial falharem. |
| `favicon.svg` | Ícone vetorial local do portal, declarado nos estudos e páginas gerados; evita a requisição implícita a `/favicon.ico` na raiz do domínio, que retorna 404 no GitHub Pages com caminho de projeto. |

O CIM usa capítulos com vistas configuradas em `scripts/gerar_mapas_3d_e_storymap.py`. Aqui cada capítulo aproveita um identificador de camada do PNMSR e acrescenta a volta à leitura. As pranchas da revisão rejeitada permanecem no leitor documental com a votação. O estudo social remete às fontes da escuta. A cartografia e a procedência das geometrias continuam sob responsabilidade de `05_gis.py`.

A geometria municipal usa grupos GeoJSON, o fundo OSM usa mosaicos e as cartas usam imagens. A transparência, a ordem e a comparação respeitam os tipos do Leaflet. Os controles de navegação identificam a fonte ou o estudo de destino. [Leaflet 1.9.4](https://leafletjs.com/reference-1.9.4.html) · [W3C, propósito dos links](https://www.w3.org/WAI/WCAG22/Understanding/link-purpose-in-context.html)

Com o Python do projeto, `ferramentas/09_qa.py` regenera o pacote de busca e o portal de estudos. `ferramentas/portal_estudos.py` também pode ser executado sozinho depois da geração do catálogo de camadas. Os PNGs norte-up das Cartas I, III, IV e VIII são publicados por `ferramentas/derivados_cartas.py` a partir dos PDFs de leitura em `documentos_processados/mapas/`; o gerador exige a origem do manifesto, confere SHA-256 do PDF original, verifica metadado de derivação e orientação horizontal, e não modifica a fonte. A Carta VIII tem miniatura para leitura móvel (em `dados/entorno/`) e PNG integral em `dados/cartas/`, linkados no estudo. Os testes `ferramentas/teste_estudos.py` e `ferramentas/teste_leitor.py` aceitam `--largura`, `--canal` e `--base-url` para conferir ambiente local ou publicado.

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

As p.153, 155 e 156 do relatório também oferecem transcrição, imagem original e CSV das tabelas de uso do solo. As notas nas p.154–156 explicam a divergência entre os recortes. Depois de converter o relatório, `09_qa.py` publica as fontes e indexa blocos delimitados pelo marcador isolado de página. `conferir_area_entorno.py` reproduz as somas, a amostra de quatro classes e a medição integral das 140 tiras da carta 5.4.3-1. A opção `--figura` atualiza a ilustração em `publico/estudos/figuras/`. A área da região central e a comparação com uma faixa simulada de 500 m são medidas da impressão, expressas em hectares pela grade UTM. A figura pertence ao estudo e não integra as camadas de consulta por ponto.

A conferência cadastral e a leitura da legenda municipal estão em `docs/fontes-externas.md`. Os scripts `conferir_cnuc.py` e `conferir_fragilidade_pda.py` não geram camadas para consulta por imóvel. Para citar PDFs no estudo, usar o nome completo seguido da página ou intervalo (por exemplo, `Mapa Fragilidade Potencial.pdf, p.1`). `referencias_pdf.py` compartilha o padrão entre a validação e a publicação. O link preserva o intervalo e abre no início dele. O pacote de perguntas é substituído somente após a conferência de tamanho e a gravação completa em arquivo temporário.

- Cartas muito grandes (panorâmicas em alta zoom) podem ficar granuladas no
  limite do WebP 2048 px; o próximo passo de escala é piramide de *tiles* XYZ
  gerada pelo mesmo script (Leaflet consome sem mudança de arquitetura).
- SAD69→WGS84 formal (transformação de datum, ~dezenas de m) pode ser adicionada
  se a base OSM passar a ser usada para leitura posicional.
- Novas cartas: converter (`02_converter.py`) → regerar portal
  (`05_gis.py`) → camada entra automaticamente se tiver GPTS válido.

## Contexto municipal do PDA de 2019

A página inicial remete à seção “Mapas ambientais de São Roque” no estudo da zona de amortecimento. Há 21 folhas com miniatura e PDF integral. Seis aparecem também no seletor e na comparação do mapa. Os vínculos usam `mapa.html?camada=pda-vegetacao&comparar=pda-hidrografia&estudo=zona-de-amortecimento-e-revisao-rejeitada`. A seleção de tema sem comparação aceita somente o parâmetro `camada`. No painel, “PDA 2019 e legendas” leva às cartas e expande a legenda das que estão ativas. “Ver o município” usa o enquadramento da carta municipal e “Ver o parque” retorna ao entorno. O divisor calcula o corte em função da posição de cada imagem na tela, inclusive ao mover ou ampliar a vista. Com foco no divisor, as setas ajustam a posição.

O inventário editorial é `territorio/cartas-pda.yaml`. O gerador `05_gis.py` (opção `--cartas-pda` para atualizar só a galeria no catálogo existente) chama `cartas_pda.py` e grava `cartas_pda` em `dados/camadas.json`, separado das cartas do plano de manejo e dos vetores consultáveis. O editor estático monta os cartões onde o estudo contém o marcador `<!-- cartas-pda -->`. As imagens WebP são derivadas do PDF cuja assinatura completa consta do manifesto. Há uma prévia integral por folha, uma imagem do tema e um recorte da legenda nas seis cartas selecionadas. Os PDFs são copiados por `portal_estudos.py`. O leitor e o dossiê não recebem novas inferências de área por imóvel.

A grade UTM do quadro principal orienta o ajuste em SIRGAS 2000, fuso 23S. O script separa os rótulos da margem do mapa estadual de localização, testa escala e orientação, e compara os quatro cantos com o primeiro enquadramento GeoPDF. Exige dois ou mais valores distintos em cada eixo, erro interno de até 10 m nos rótulos e 15 m nos cantos, e escala a menos de 1% da nominal. São controles técnicos para esta edição, sem tolerância jurídica. Dois rótulos determinam uma reta e, isoladamente, não permitem estimar a acurácia. A reprojeção para o plano Web Mercator do Leaflet usa células de até 64 px na imagem de saída. A margem branca é conservada e o lado maior mede 2.048 px.

O ponto de referência (-23,529, -47,113) vem de `carregar_parque().representative_point()` em `conferir_cnuc.py`, transformado para latitude e longitude e arredondado a três casas. Conferido dentro do polígono federal de agosto de 2025 após arredondar. Não representa portaria, centro oficial, perímetro ou zona de amortecimento. O enquadramento da tela é uma escolha de visualização. Os critérios de leitura das cartas e as limitações de escala e data estão em `docs/fontes-externas.md`.

Regenerar com `05_gis.py`, `04_eixos.py`, `08_citacoes.py` e `09_qa.py`. O teste de estudos abre os seis temas e suas legendas, decodifica as 21 prévias, confere o corte após zoom e deslocamento e volta ao trecho de origem.

### Contribuição sobre a zona de amortecimento

O bloco de citação antes de `<!-- baixar-contribuicao -->` no estudo é a fonte da fala e do pedido em TXT. O modelo de endereçamento fica em `ferramentas/modelos-portal/contribuicao.txt`. O site oferece o download sem formulário ou envio. Ao revisar o estudo, conservar as âncoras de entrada e conferir a agenda das duas audiências. O teste de estudos compara o texto baixado com os parágrafos exibidos.

Links Markdown relativos de PDFs em `fontes_externas/` aceitam `#page=N`. O verificador abre o PDF e o gerador compara com o número de páginas do manifesto. O fragmento pertence ao endereço público e fica fora do caminho do arquivo. A busca do mapa reconhece a sigla isolada ZA como zona de amortecimento.

### Matas além dos 500 metros

Gerar o SVG, a tabela e a sobreposição em `publico/dados/entorno/` com `comparar_matas.py`. A primeira vista `mapa.html?matas=1` mostra a simulação isolada. Combinar com `&camada=pda-uso`, por exemplo. O controle continua acessível no painel de camadas e só busca o arquivo quando solicitado. Em falha, a simulação é desmarcada e uma nova tentativa é possível. A geometria simplificada não entra no dossiê por imóvel. As cores distinguem a vegetação coincidente com e sem contato geométrico dentro do recorte. A grade de quadrantes só aparece no esquema do estudo.

| Conjunto do portal | Uso no estudo |
|---|---|
| 10 cartas do parque | Apoio visual de relevo, solos, APP, vegetação, parcelas, propriedades e carta de 2021. Conferir cobertura espacial e georreferência antes de medir. |
| 21 folhas ambientais do PDA | Todas em PDF. Seis ajustadas pela grade e disponíveis para sobreposição. Vegetação, drenagem, sensibilidade hídrica, uso do solo, uso em APP e declividade orientam vistorias. A divergência da fragilidade continua aberta. |
| 4 vetores de contexto | Conferir usos e restrições separadamente. A reconstrução do PDA precisa de validação jurídica. Não extrair autorização de uso da simulação. |
| 9 pranchas do Anexo III e 2 documentos de zoneamento sem ajuste confiável | Consulta documental por página. Ficam fora das operações métricas. As pranchas da revisão rejeitada só documentam a comparação histórica. |

O marcador `<!-- biblioteca-za -->` cria a lista pública do grupo de campo com links aos editores e tamanhos informados. O endereço do PDF é o da fonte externa. Não há espelhamento público automático dos PDFs dessa lista. Em caso de mudança de edição, conferir a ficha, o hash e o número de páginas em `territorio/fontes-za.json`. Atualizar o estudo e regenerar os artefatos antes de publicar novas medidas.

### Consulta da subzona de biodiversidade de 2019

A simulação tem oito grupos. A linha rosa com traços e pontos mostra a subzona da carta 8.3.1-1. A expressão `mapa.html?matas=1&foco=noroeste&estudo=zona-de-amortecimento-e-revisao-rejeitada` abre a janela do trecho exterior e retorna à seção correspondente. A legenda permite alternar entre a vista do noroeste e a do conjunto. O retângulo de enquadramento `janela_exterior` fica nas propriedades da linha, com os valores oeste, sul, leste e norte em longitude e latitude. A janela é calculada com a geometria sem simplificação. A proposta da oficina permanece sem desenho e nenhuma camada de imóveis é derivada desse recorte.

O estudo apresenta as divergências entre o relatório e as duas cartas de fragilidade potencial. As duas versões ficam na galeria com procedência individual. Ver `docs/fontes-externas.md` e `territorio/fontes-camara.json`.

### Imagens do noroeste e ficha de campo

O marcador `<!-- passagens-no -->` inclui o comparador vetorial gerado pelo mesmo editorial dos estudos. A página inicial e a legenda da simulação levam à seção “Onde conferir as passagens”. O desenho de área, os recortes das cenas, as grades e o PDF são gerados pelas ferramentas em [passagens-noroeste.md](passagens-noroeste.md). Os controles alternam imagem e polígonos históricos. Sem JavaScript, a vista geral, os links das cenas, a explicação e o PDF continuam disponíveis. A sobreposição não participa do dossiê de imóveis. A IA do mapa continua recebendo somente os blocos do pacote D16.

## Ligações de mata e faces de logradouros

O endereço `mapa.html?matas=1&alcance=1500&vias=1&estudo=zona-de-amortecimento-e-revisao-rejeitada` abre a sobreposição das faces IBGE na legenda da simulação ampliada. Sem `vias=1` a camada pode ser ligada na legenda. A lista aproxima 13 grupos de faces e destaca em amarelo apenas os trechos a até 25 m da mata com caminho comum. A consulta por ponto não usa esses resultados. O modo anterior de 1 km conserva seus links. [Medidas e reprodução](alcance-matas.md). A ficha e o modelo de contribuição são documentos de arquivo. A verificação atual depende apenas de mapas.

## Patrimônio e mata

Em `mapa.html?matas=1&patrimonio=brasital&estudo=zona-de-amortecimento-e-revisao-rejeitada` a legenda permite mudar para `sitio` ou `apta`, comparar as duas bases e sua interseção, alternar três raios e enquadrar o conjunto. O retorno acompanha a seleção e leva a `#apta-regional-de-sao-roque` ou `#patrimonio-e-mata`. A visão da APTA inclui as faces da Avenida Três de Maio e o contorno da subzona de 2019. O módulo `patrimonio.js` reutiliza o mapa e o controle de matas. A área em verde escuro já está na vegetação representada em verde claro. O usuário pode desmarcar essa simulação e usar as cartas livremente. Nenhum ponto ou círculo constitui cadastro do bem ou resposta para imóvel. Ver [fontes e reprodução](patrimonio-e-mata.md).

Para atualizar somente as camadas vetoriais e a sua procedência, executar `05_gis.py --vetores` no ambiente do projeto. O mapa da Reserva da Biosfera permanece disponível como contexto regional. O dossiê não estima a distância ao limite da reserva. O PDA reconstruído permite leitura exploratória e não sustenta conclusões sobre usos permitidos por lote.

## Água, clima e vias da Estação Experimental

Na seção `#agua-e-clima`, a consulta à APA usa a geometria estadual SEMIL 1910132 e enquadra o ponto do parque com o vetor inteiro. A figura do estudo mostra o recorte municipal. A consulta à drenagem abre o GeoPDF do parque. As duas voltam à mesma seção. O botão de vias da APTA enquadra a janela de 500 m ao redor do endereço e o parque, mantendo a janela selecionada nas medições. A Estrada Mário de Andrade e a Rua Silveira Vieira usam estilos distintos da avenida e da subzona. O teste em `teste_estudos.py` verifica esses percursos. Ver [dados e reprodução](fontes-externas.md).
