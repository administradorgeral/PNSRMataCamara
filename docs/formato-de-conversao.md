# Formato de conversão — PDF → material fiel para IA

Versão: 1.0 — decisões registradas também em `memoria/decisoes.md`.

## Problema

PDF não é um formato de leitura: é um formato de *impressão*. A ordem visual
(por colunas, caixas, legendas) é reconstruída pelo leitor; tabelas viram
listas soltas de números; mapas são imagens sem texto pesquisável; páginas
digitalizadas não têm camada de texto. Qualquer IA que leia o PDF diretamente
comete erros de leitura silenciosos: troca a ordem de colunas, perde células,
inventa cabeçalhos. Por isso a conversão precisa ser **verbatim** (nada de
resumir ou "melhorar" o texto) e **rastreável** (toda informação conserva o
número da página de origem).

## Formato-alvo

Cada PDF de `documentos_iniciais/` vira um *pacote* em `documentos_processados/`:

```
documentos_processados/
  catalogo.json                índice mestre de todos os documentos
  triagem.json                 medições técnicas por PDF
  markdown/<slug>.md           conteúdo integral em Markdown (verbatim)
  tabelas/<slug>__p<n>__t<k>.csv  cada tabela detectada, verbatim
  mapas/<slug>__p<n>.png       renderização 200 dpi de páginas cartográficas
  placas/<slug>__p<n>.png      renderização de páginas-foto (digitalizadas)
```

### Estrutura de cada `.md`

1. **Frontmatter YAML** — metadados de proveniência: arquivo de origem,
   código do anexo, SHA-256 (12 dígitos), nº de páginas, tipo de extração
   (`texto-nativo` / `imagem-raster`), data e ferramenta+versão. Nada é
   alterado sem regerar o arquivo e atualizar o catálogo.
2. **Índice real** — gerado dos *bookmarks* do PDF quando existem (mais
   confiável que o sumário impresso, que contém paginação interna própria).
3. **Conteúdo verbatim com marcadores de página** — a cada virada de página,
   um marcador `[[p.N]]`. A IA cita a página exata sem consultar o PDF.
4. **Anotações em comentários HTML** (`<!-- ... -->`) — nunca texto inventado
   no corpo: referências a CSV de tabelas da página, avisos de página sem
   camada de texto, etc. Comentários somem na renderização e não poluem a
   leitura, mas continuam legíveis por IA no texto bruto.

### Regras de fidelidade (obrigatórias)

- Proibido resumir, corrigir ortografia, reordenar ou remover conteúdo.
- Texto é extraído da camada nativa; quando a página não tem camada de texto,
  o conteúdo é a imagem renderizada em PNG + anotação `<!-- sem_camada_texto -->`.
  OCR só entra com dicionário pt-BR (Tesseract `por`/`ptb`) e é marcado como
  `método: ocr` — OCR sem dicionário correto produz erro silencioso, pior que
  imagem honesta.
- Mapas: PNG em alta resolução + texto integral da legenda (é texto vetorial,
  extraível) em bloco de código, com aviso de que a ordem dos itens segue a
  ordem interna do PDF (grades cartográficas vêm antes da legenda).
- Tabelas: além do render Markdown no corpo, cada tabela vira CSV verbatim
  (linhas de cabeçalho múltiplas são preservadas como estão; a interpretação
  fica por conta da IA leitora, não do conversor).

Quando as células estão embutidas como imagem em uma página que também contém texto, a transcrição conferida pode ser registrada em `territorio/tabelas-raster/<slug>.yaml`. O conversor verifica o SHA-256 do PDF e da imagem, a página e a legenda antes de posicionar a tabela. Conserva os rótulos, as casas decimais impressas, as células vazias e os cabeçalhos em mais de uma linha. O CSV e a imagem original recebem o sufixo `__tr1` e o catálogo relaciona as imagens em `saidas.imagens_tabelas`. Essa cobertura é explícita por tabela. Em 11/12/2026 foram conferidas as tabelas 7.3-1, 7.3-2 e 7.4-1 do relatório. O leitor oferece os dois arquivos ao lado das células. Uma divergência do original é explicada nas análises e nas notas editoriais do portal.

## Classificação dos documentos

| Classe | Critério (triagem) | Tratamento |
|---|---|---|
| `nativo` | texto em ≥50% das páginas | markdown + CSV |
| `nativo_imagens` | texto + muitas imagens (pranchas, fotos c/ legenda) | markdown + CSV + PNG das páginas pobres em texto |
| `misto` | texto escasso, páginas-foto | markdown do que existe + PNG de todas as páginas |
| `mapa` / `digitalizado` | 1 página, imagem predominante ou sem texto | PNG 200 dpi + legenda extraída quando houver |

## Escolha de ferramentas (estudo)

- **PyMuPDF** (`pymupdf`): extração de texto nativo, *renderização* de páginas
  para PNG (não depende de poppler/ghostscript), leitura de bookmarks.
  Roda 100% offline. Escolhido como base.
- **pymupdf4llm**: converte o layout do PDF para Markdown (títulos por fonte,
  tabelas em Markdown, listas). Testado na amostra: corpo do texto fiel,
  acentuação e negrito preservados. Artefato conhecido: sumários impressos
  com pontilhados viram pseudo-tabelas — corrigido por pós-processamento.
- **pdfplumber**: extração de tabelas célula a célula (teste na amostra: 25×16
  células, unidades e sobrescritos preservados). Complementa o markdown.
- **OCR (opcional, não instalado)**: nenhum documento de texto está
  digitalizado; os únicos rasters são mapas e pranchas de fotos, onde OCR de
  dicionário errado seria pior que imagem. Se um dia for necessário:
  Tesseract + `por.traineddata` via `pytesseract`, marcando `método: ocr`.
- MCPs disponíveis no ambiente (file_system, process, vibe, web_search) não
  incluem leitura de PDF — a conversão local via .venv é o caminho correto e
  auditável.
