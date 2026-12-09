---
eixo: [fisico, juridico-territorial]
escopo: ponto -23.5315, -47.1100 ("demonstracao-corrego-oeste") — o que há aqui e o que se aplica
documentos: [anexo-3-3-5-1planialtimetrico-e-rede-de-drenagem, anexo-3-3-5-2area-de-preservacao-permanente, anexo-3-3-6-1mapa-altimetrico-do-parque-natural-municipal-de-sao-roque, anexo-3-3-6-2mapa-declividade-do-parque-natural-municipal-de-sao-roque, anexo-5-4-1-1-classificacao-de-uso-e-ocupacao-do-solo-no-interior-do-pnmsr, anexo-5-4-1-2-classificacao-de-uso-e-ocupacao-do-solo-vinculada-as-areas-de-preservacao-permanente-do-pnmsr, anexo-6-5-1-propriedades-vizinhas-ao-pnmsr]
elaborado_em: 2026-12-09
elaborado_por: Mistral Vibe — demonstração do fluxo dossiê (06_ponto.py) → julgamento
---

# O que há neste ponto e qual o seu contexto?

## Achados
- O ponto está **dentro do PNMSR**, no corredor oeste do parque, a ~60–80 m a
  leste do curso d'água principal do vale — evidência: recortes do dossiê
  (`recortes/Planialtimétrico_+_drenagem.png`, `recortes/Uso_do_solo__interior.png`)
  sobre anexo-3-3-5-1 e anexo-5-4-1-1 [[p.1]] (primária; leitura visual assistida).
- **APP**: o ponto cai dentro da faixa de APP do curso d'água — o vale neste
  trecho é quase integralmente APP (verde-claro contínuo) — anexo-3-3-5-2
  [[p.1]] (`recortes/APP.png`).
- **Cobertura**: floresta secundária em estágio avançado no centro do recorte,
  com faixa de APP arborizada ao longo do curso d'água — anexo-5-4-1-1 e
  anexo-5-4-1-2 [[p.1]] (`recortes/Uso_do_solo__interior.png`, `recortes/Uso_do_solo__APP.png`).
- **Nascente** demarcada ~250 m a sul do ponto, com lobo circular de APP
  próprio — anexo-3-3-5-1/2 [[p.1]] (ponto azul e lobo verde nos recortes).
- **Fundiário**: corredor estreito (~150–250 m) entre propriedades privadas
  nominais — Carlos Antonio Vilhena (oeste), Sergio Augusto Pires Esteves e
  Sueli Aparecida Ferrari (leste), Dejanira de Jesus Galhardo de Menezes (sul)
  — anexo-6-5-1 [[p.1]] (`recortes/Propriedades_vizinhas.png`).
- **Relevo**: cotas ~915–925 m no ponto; curvas de 920/930 m a oeste indicam
  subida para o divisores; declividade imediata em classe moderada, com classes
  mais fortes nas encostas a oeste — anexo-3-3-6-1/2 [[p.1]]
  (`recortes/Altimétrico.png`, `recortes/Declividade.png`).

## Conflitos entre eixos
- Nenhum conflito factual entre documentos. Tensão de gestão: uso do solo
  florestal consolidado e APP íntegra (eixo ambiental/físico) contra faixa de
  borda com vizinhança rural ativa a dezenas de metros (eixo jurídico-
  territorial, anexo-6-5-1/6-5-2) — corredor estreito torna a borda o elemento
  dominante para qualquer julgamento neste ponto.

## Lacunas do acervo
- **Zoneamento** (regime de manejo aplicável ao ponto): carta sem
  georreferência confiável (D9/D10) — exige reexportação do SIG na origem ou
  vinculação manual; até lá, o que "vale" neste ponto não é consultável por
  coordenada.
- Nomeação automática das classes por cor (uso do solo, declividade, solo)
  exige paleta curada `territorio/paletas.yaml` (não existe ainda); a leitura
  atual é visual, feita pela IA contra a legenda da carta.
- CSV de uso do solo dá áreas por classe no parque inteiro, não por ponto.

## Qualidade da evidência
- Cartas primárias exportadas de SIG (2021; SIRGAS 2000; escala 1:8.000),
  georreferenciadas pela grade impressa com resíduo ≤ 0,5 m (D10). Leitura
  visual de recortes pela IA: confiável para classes de cor contrastadas e
  para geometria de borda/curso d'água; não substitui dado vetorial.

## Conclusão
- O ponto é **floresta avançada dentro de APP de curso d'água**, em corredor
  de borda de alta sensibilidade fundiária, com nascente a ~250 m a sul.
  Qualquer julgamento de intervenção, fiscalização ou restauração neste ponto
  é dominado por: (1) a faixa de APP, (2) o limite com propriedades privadas a
  poucos metros, (3) a ausência de zoneamento consultável por coordenada.
  Confiança: média-alta — georreferência exata e cartas primárias; pendências
  de paleta curada e de zoneamento limitam a automação total da leitura.
