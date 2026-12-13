# Comparação cartográfica da continuidade a noroeste

A ficha de vistoria pertence ao histórico do projeto. A análise de 2026-12-13 usa exclusivamente mapas e imagens arquivadas. Ver [alcance das matas](alcance-matas.md) para a cobertura integral da parcela NO, além das janelas A–E.

A [comparação pública](https://administradorgeral.github.io/PNSRMataCamara/estudos/zona-de-amortecimento-e-revisao-rejeitada.html#onde-conferir-as-passagens) avalia quanto a ligação no desenho depende do mapa e do recorte. O alvo é a parcela da subzona da carta 8.3.1-1 entre 500 e 1.000 m do parque do CNUC. A carta pertence ao processo do PLC 1/2019. Falta conferir a planta promulgada da LC 103/2020. Nenhum mapa da revisão rejeitada de 2026 entra no cálculo.

## Fontes

[Catálogo das cenas](../territorio/cenas-noroeste.json) com data UTC, produtos, endereços dos originais, licenças, SHA-256 dos GeoTIFFs recortados e das amostras em ordem banda, linha e coluna. Os três GeoTIFFs contêm os valores nativos da janela retangular UTM 23S em WGS 84 (EPSG:32723), de 282600 a 284400 m E e 7396200 a 7397600 m N. Os originais completos ficam nos servidores dos provedores. Os recortes estão no repositório em [observacao-no](../fontes_externas/observacao-no/).

- [INPE, CBERS-4A WPM L4](https://data.inpe.br/bdc/stac/v1/collections/CB4A-WPM-L4-DN-1/items/CBERS_4A_WPM_20260708_203_143_L4), órbita 203, ponto 143, 08/07/2026, banda pancromática 0 de [2 m](https://www.gov.br/inpe/pt-br/programas/cbers/sobre-o-cbers-1/cbers-04a/cameras-imageadoras). Recorte do projeto, CC BY 4.0. Contraste linear entre percentis 1 e 99 dos valores positivos só na prévia. Os três zeros estão fora dos quadrados A–E.
- [Sentinel-2C, produto L2A](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2C_23KKQ_20261101_0_L2A) de 01/11/2026. Contains modified Copernicus Sentinel data 2026. [Licença](https://cds.climate.copernicus.eu/licences/ec-sentinel). TCI de 10 m em cor natural e SCL de 20 m para triagem. Escolha pela disponibilidade de imagem sem nuvens assinaladas sobre os quadrados. Há pixels de cirrus em outra parte da janela. [Classificação de cena](https://sentiwiki.copernicus.eu/web/s2-processing). A classe 4 indica vegetação. Não discrimina mata nativa, cultivo, pasto, estratos ou presença de fauna.
- [Base histórica, hashes e conflitos](fontes-externas.md). A imagem associada ao vetor do PDA é de 2016. O Inventário é a edição de 2020. Pode haver diferenças de data, método, legenda e registro. Os vetores usam SIRGAS 2000 UTM 23S (EPSG:31983). A transformação numérica dos cantos difere menos de 1 cm entre grades nesta operação. Isso não estima a exatidão no solo. Não houve correção por pontos de campo. A resolução de um pixel não indica a exatidão de uma posição.

## Como interpretar

A [UICN, quadro 1, p. 4 impressa](https://portals.iucn.org/library/efiles/documents/PAG-030-En.pdf#page=20) distingue estrutura da paisagem e deslocamento funcional. O ensaio do projeto busca indícios de sensibilidade da estrutura. O relatório local descreve fragmentos no entorno, relatorio-tecnico [[p.154]] e [[p.155]], e alternativas debatidas, [[p.225]] e [[p.236]]. O [roteiro do ICMBio, pp. 104–105](../fontes_externas/referenciais/roteiro-metodologico-icmbio-2018-planos-de-manejo-ucs-federais.pdf#page=104) serve de referência metodológica. As dimensões dos testes são escolhas exploratórias do projeto. Nenhuma delas prescreve largura para fauna ou delimita a zona legal.

## Experimento reproduzível

1. Usar a .venv e as dependências de `requirements.txt`. A execução de 13/12 usou Rasterio 1.5.2, tifffile 2026.12.12 e ReportLab 5.1.3. Verificar as fontes com `ferramentas/07_fontes_externas.py --manifesto --versionados`. Acessar `territorio/cenas-noroeste.json` para os links e hashes dos recortes.
2. Rodar `ferramentas/cenas_noroeste.py`. A opção `--consultar` lê os valores nativos nos servidores e confere igualdade integral de tipo e conteúdo, sem substituir os GeoTIFFs. As respostas HTTP do TIFF do INPE precisam retornar 206 com o intervalo solicitado. O arquivo tem mais de 2 GB. A ferramenta recupera o diretório e as tiras necessárias e valida as amostras. No Sentinel, o leitor usa as janelas dos GeoTIFFs na nuvem. O cálculo não depende de internet.
3. Rodar `ferramentas/comparar_matas.py`. Isso também executa o ensaio em `passagens_noroeste.py` e grava [passagens.json](../publico/dados/entorno/passagens.json) e os caminhos de visualização. A janela de exibição corresponde a 900 por 700 pixels de 2 m. Apenas a exibição simplifica as linhas em 0,8 m. A opção de recuo de 10 m realça o conjunto ligado e o maior componente separado que cruza a porção estudada. As cores se estendem pelo desenho da mancha na janela. A medição de 31,85 ha só vale dentro da subzona entre 500 e 1.000 m. Outros componentes não são realçados.
4. Rodar `ferramentas/ficha_noroeste.py`, depois 04, 08, 09 e `ferramentas/teste_passagens.py`. O teste repete as medidas em diretório temporário e abre uma cópia do formulário apenas em memória. `teste_estudos.py` exercita controles, retorno, leitura sem scripts e download.

## O que faz uma janela mudar o resultado

A unidade é o componente de área, definido após unir os polígonos de floresta de cada base. Mantemos a mesma análise de continuidade até 1 km do parque. Uma ligação exige área de interseção positiva com o parque no mesmo componente. Contato isolado em um ponto não une polígonos para esse fim. O anel e a subzona restringem a superfície contada, sem obrigar todo o caminho a ficar nessa interseção.

O recuo move as bordas para dentro do desenho, incluindo a borda do recorte. Na interseção das duas bases, aos 8 m ainda restam 32,94 ha ligados. Aos 9 m o resultado cai para 0,26 ha. Aos 10 m, dos 32,07 ha restantes, 0,22 ha seguem ligados. O maior componente separado intersecta 31,85 ha da área de interesse. Há outro fragmento residual de 8,79 m². Repetir a retração de 10 m recortando inicialmente a 3 km, com medição sempre entre 500 m e 1 km, mantém os 0,22 ha ligados. Não se deduz daí uma largura crítica ou um grau de precisão do mapa.

Partir do desenho comum com recuo de 10 m. Em cada quadrado, testar a união desse desenho com cada uma das três alternativas locais. A primeira permite o polígono do Inventário estadual recuado 10 m, a segunda o municipal recuado 10 m e a terceira a interseção recuada apenas 5 m. Recortar a alternativa pelo quadrado **após** o recuo, sem incluir o interior do parque. O restante do território permanece idêntico. Localizar o mesmo componente separado por um ponto interno e verificar que ele continua inteiro e volta a interceptar o parque em área positiva. Um quadrado que não toca esse componente ou o conjunto ligado não é capaz de uni-los sozinho. Repetir a alteração apenas na parte até 500 m, na parte além de 500 m e no quadrado central de 100 m. Não se simula corte de mata, restauração nem circulação de espécies.

| Janela de 200 m | Canto sudoeste (E, N), em m | Parte que permite a ligação | Alternativas que funcionam isoladamente |
|---|---|---|---|
| A | 283800, 7397000 | Além de 500 m | Municipal ou interseção com recuo de 5 m |
| B | 283600, 7396800 | Além de 500 m | Estadual ou municipal |
| C | 283800, 7396600 | Até 500 m | Municipal |
| D | 283400, 7396400 | Até 500 m | Municipal |
| E | 283400, 7396200 | Até 500 m, fora do parque | Municipal |

O canto da primeira célula está em 282600 E e 7396200 N. Dos 63 quadrados completos, cinco conectam a mesma mancha em algum cenário. Apenas A e C mantêm efeito com o recorte central de 100 m. Em A e B, os 3,91 e 3,08 ha são parcelas geométricas dos quadrados além do limite simulado de 500 m. São áreas de busca, sem interpretação como vegetação ou como ganho de proteção.

Ao deslocar a grade em 100 m para leste e norte, 48 quadrados cabem inteiros na imagem. A porção coberta também muda. Quatro janelas permitem a ligação. Na externa, de 283700 a 283900 E e de 7396900 a 7397100 N, há efeito com cada mapa separadamente. Essa janela toca parte de A e de B. Considerar o conjunto na visita. Os resultados têm forte dependência da grade. Não usar as contagens como probabilidades. Não somar a área da mesma mancha conforme o número de alternativas.

## Vistoria e decisão pública

Pedir à equipe a alternativa da oficina por setor, a origem da planta, as imagens e os registros de campo. Avaliar a região entre A e B e os controles internos com esforço comparável, registrando horário, chuva e barreiras. Documentar indícios que contradigam o desenho. Registrar vegetação, margens, escoamento, efeitos sobre usos atuais e possíveis medidas, inclusive medidas já previstas no PDA. Não identificar moradores, acessos privados ou pontos sensíveis de fauna no registro aberto.

A [ficha](../publico/dados/entorno/ficha-noroeste.pdf) guarda o que for digitado quando o usuário salvar uma cópia em leitor compatível. O PDF não transmite respostas. A definição de regras depende de justificativa por setor, análise técnica, participação e ato competente. As referências legais estão no [estudo](../eixos/analises/juridico-territorial/zona-de-amortecimento-e-revisao-rejeitada.md).
